"""Core PyTorch training engine for Bhondu AI's decoder-only Transformer.

Features:
- Causal next-token prediction with cross-entropy loss
- AdamW optimizer with decoupled weight-decay parameter grouping
- Warmup + cosine / linear / constant learning rate scheduler
- Gradient accumulation and gradient clipping
- Mixed precision: FP16 (with GradScaler), BF16 (when supported), or FP32
- Automatic device detection (CUDA / CPU)
- Training & validation loss tracking, tokens-per-second reporting
- Step & epoch tracking and reproducible random seeds
- Atomic periodic checkpointing and full-state resume via ``checkpoint.py``
- Graceful ``KeyboardInterrupt`` handling with emergency checkpoint save
"""

from __future__ import annotations

import random
import time
from contextlib import nullcontext
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import torch
import torch.nn as nn
from torch.utils.data import DataLoader

from bhondu_ai.config import ProjectConfig
from bhondu_ai.training.checkpoint import load_checkpoint, save_checkpoint
from bhondu_ai.training.scheduler import build_lr_scheduler


def seed_everything(seed: int) -> None:
    """Set Python and PyTorch random seeds for reproducible runs."""
    random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def resolve_device(requested: str = "auto") -> torch.device:
    """Resolve ``"auto"``, ``"cpu"``, ``"cuda"``, or ``"mps"`` to a ``torch.device``."""
    if requested == "auto":
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")
    device = torch.device(requested)
    if device.type == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA device was requested, but no CUDA GPU is available.")
    return device


def resolve_precision(requested: str, device: torch.device) -> tuple[str, torch.dtype | None]:
    """Select active precision mode and autocast dtype for ``device``.

    Returns ``(active_precision, amp_dtype)`` where ``amp_dtype`` is ``None``
    for FP32 execution.
    """
    if device.type != "cuda" or requested == "fp32":
        return "fp32", None
    if requested == "bf16":
        if torch.cuda.is_bf16_supported():
            return "bf16", torch.bfloat16
        return "fp16", torch.float16
    if requested == "fp16":
        return "fp16", torch.float16
    raise ValueError(f"Unsupported precision mode: {requested!r}")


def build_optimizer(model: nn.Module, config: ProjectConfig) -> torch.optim.AdamW:
    """Build AdamW with weight decay applied only to 2D+ weight tensors."""
    decay_params: list[nn.Parameter] = []
    no_decay_params: list[nn.Parameter] = []

    for name, param in model.named_parameters():
        if not param.requires_grad:
            continue
        if param.ndim >= 2 and "embedding" not in name and "tok_emb" not in name:
            decay_params.append(param)
        else:
            no_decay_params.append(param)

    param_groups = [
        {"params": decay_params, "weight_decay": config.training.weight_decay},
        {"params": no_decay_params, "weight_decay": 0.0},
    ]
    return torch.optim.AdamW(
        param_groups,
        lr=config.training.learning_rate,
        betas=(config.training.beta1, config.training.beta2),
    )


@dataclass
class TrainingResult:
    """Summary metrics returned after a ``Trainer.train()`` run."""

    final_step: int
    final_epoch: int
    last_train_loss: float | None
    last_val_loss: float | None
    tokens_per_sec: float
    total_tokens_seen: int
    elapsed_sec: float
    device: str
    precision: str
    interrupted: bool = False
    checkpoints_saved: list[str] = field(default_factory=list)
    history: list[dict[str, float | int | None]] = field(default_factory=list)
    peak_cuda_memory_mb: float | None = None


class Trainer:
    """Stateful training engine for ``BhonduTransformerLM``."""

    def __init__(
        self,
        model: nn.Module,
        config: ProjectConfig,
        device: str | None = None,
        checkpoint_dir: str | Path | None = None,
        pad_token_id: int | None = None,
    ) -> None:
        config.validate()
        seed_everything(config.seed)

        self.config: ProjectConfig = config
        self.device: torch.device = resolve_device(device or config.device)
        self.precision, self.amp_dtype = resolve_precision(
            config.training.precision,
            self.device,
        )
        self.pad_token_id = pad_token_id

        self.model: nn.Module = model.to(self.device)
        self.optimizer: torch.optim.AdamW = build_optimizer(self.model, config)
        self.scheduler = build_lr_scheduler(self.optimizer, config.training)
        self.scaler = torch.amp.GradScaler(
            "cuda",
            enabled=(self.device.type == "cuda" and self.precision == "fp16"),
        )

        self.checkpoint_dir: Path | None = (
            Path(checkpoint_dir) if checkpoint_dir is not None else None
        )
        self.global_step: int = 0
        self.epoch: int = 0
        self.total_tokens_seen: int = 0
        self.best_val_loss: float | None = None

    def _autocast_context(self) -> Any:
        if self.amp_dtype is not None:
            return torch.amp.autocast(device_type=self.device.type, dtype=self.amp_dtype)
        return nullcontext()

    def train_step(
        self,
        micro_batches: list[tuple[torch.Tensor, torch.Tensor]],
    ) -> tuple[float, int, float]:
        """Run one optimizer step over ``micro_batches`` using gradient accumulation.

        Returns ``(mean_loss, tokens_processed, current_lr)``.
        """
        if not micro_batches:
            raise ValueError("micro_batches must contain at least one batch.")

        self.model.train()
        self.optimizer.zero_grad(set_to_none=True)

        accum_steps = len(micro_batches)
        total_loss_sum = 0.0
        total_tokens_for_loss = 0
        tokens_processed = 0
        ignore_index = self.pad_token_id if self.pad_token_id is not None else -100

        for input_ids, targets in micro_batches:
            input_ids = input_ids.to(self.device, non_blocking=(self.device.type == "cuda"))
            targets = targets.to(self.device, non_blocking=(self.device.type == "cuda"))
            tokens_processed += int(input_ids.numel())

            with self._autocast_context():
                _, loss = self.model(
                    input_ids,
                    targets=targets,
                    pad_token_id=self.pad_token_id,
                )
            if loss is None:
                raise RuntimeError("Model returned loss=None when targets were provided.")

            scaled_loss = loss / float(accum_steps)
            if self.scaler.is_enabled():
                self.scaler.scale(scaled_loss).backward()
            else:
                scaled_loss.backward()

            batch_tokens = int((targets != ignore_index).sum().item())
            if batch_tokens > 0:
                total_loss_sum += float(loss.detach().cpu().item()) * batch_tokens
                total_tokens_for_loss += batch_tokens

            if not torch.isfinite(loss.detach()):
                raise FloatingPointError(
                    f"Non-finite training loss at step {self.global_step}: {loss.item()}"
                )

        if self.scaler.is_enabled():
            self.scaler.unscale_(self.optimizer)
        else:
            if any(
                param.grad is not None and not torch.isfinite(param.grad).all()
                for param in self.model.parameters()
            ):
                raise FloatingPointError(f"Non-finite gradient at step {self.global_step}")

        grad_norm = 0.0
        if self.config.training.grad_clip > 0.0:
            grad_norm = float(torch.nn.utils.clip_grad_norm_(
                self.model.parameters(),
                self.config.training.grad_clip,
            ).detach().cpu().item())

        current_lr = float(self.optimizer.param_groups[0]["lr"])
        step_skipped = False
        if self.scaler.is_enabled():
            old_scale = self.scaler.get_scale()
            self.scaler.step(self.optimizer)
            self.scaler.update()
            # Per PyTorch AMP docs: skip lr_scheduler.step() when GradScaler skipped optimizer.step().
            step_skipped = self.scaler.get_scale() < old_scale
        else:
            self.optimizer.step()

        if not step_skipped:
            self.scheduler.step()
        self.global_step += 1
        self.total_tokens_seen += tokens_processed

        mean_loss = total_loss_sum / float(max(1, total_tokens_for_loss))
        self._last_grad_norm = grad_norm
        return mean_loss, tokens_processed, current_lr

    @torch.no_grad()
    def evaluate(
        self,
        val_loader: DataLoader[tuple[torch.Tensor, torch.Tensor]],
        max_steps: int | None = None,
    ) -> float:
        """Compute average validation cross-entropy loss without tracking gradients."""
        if len(val_loader) == 0:
            raise ValueError("Validation DataLoader is empty.")

        self.model.eval()
        limit = max_steps if max_steps is not None else self.config.training.eval_steps
        total_loss_sum = 0.0
        total_tokens = 0
        batches_evaluated = 0

        for input_ids, targets in val_loader:
            if limit is not None and limit > 0 and batches_evaluated >= limit:
                break
            input_ids = input_ids.to(self.device, non_blocking=(self.device.type == "cuda"))
            targets = targets.to(self.device, non_blocking=(self.device.type == "cuda"))

            with self._autocast_context():
                _, loss = self.model(
                    input_ids,
                    targets=targets,
                    pad_token_id=self.pad_token_id,
                )
            if loss is None:
                raise RuntimeError("Model returned loss=None during validation.")

            if not torch.isfinite(loss.detach()):
                raise FloatingPointError(
                    f"Non-finite validation loss at step {self.global_step}: {loss.item()}"
                )
            batch_tokens = int((targets != (self.pad_token_id if self.pad_token_id is not None else -100)).sum().item())
            if batch_tokens > 0:
                total_loss_sum += float(loss.detach().cpu().item()) * batch_tokens
                total_tokens += batch_tokens
            batches_evaluated += 1

        if batches_evaluated == 0:
            raise ValueError("No validation batches were evaluated.")

        self.model.train()
        if total_tokens == 0:
            raise ValueError("Validation DataLoader yielded zero target tokens.")
        return total_loss_sum / float(total_tokens)

    def save(self, path: str | Path, extra_metadata: dict[str, Any] | None = None) -> Path:
        """Persist full training state using the shared ``checkpoint.py`` module."""
        metadata = {
            "total_tokens_seen": self.total_tokens_seen,
            "precision": self.precision,
            "device": str(self.device),
        }
        if extra_metadata:
            metadata.update(extra_metadata)

        return save_checkpoint(
            path=path,
            model=self.model,
            optimizer=self.optimizer,
            scheduler=self.scheduler,
            scaler=self.scaler,
            step=self.global_step,
            epoch=self.epoch,
            config=self.config,
            extra_metadata=metadata,
        )

    def resume(self, checkpoint_path: str | Path) -> dict[str, Any]:
        """Restore model, optimizer, scheduler, scaler, step, and epoch from a checkpoint."""
        meta = load_checkpoint(
            path=checkpoint_path,
            model=self.model,
            optimizer=self.optimizer,
            scheduler=self.scheduler,
            scaler=self.scaler,
            map_location=self.device,
        )
        self.global_step = meta["step"]
        self.epoch = meta["epoch"]
        extra = meta.get("extra_metadata", {})
        self.total_tokens_seen = int(extra.get("total_tokens_seen", 0))
        return meta

    def train(
        self,
        train_loader: DataLoader[tuple[torch.Tensor, torch.Tensor]],
        val_loader: DataLoader[tuple[torch.Tensor, torch.Tensor]] | None = None,
        max_steps: int | None = None,
        resume_from: str | Path | None = None,
        verbose: bool = False,
    ) -> TrainingResult:
        """Run the training loop up to ``max_steps`` optimizer updates."""
        if len(train_loader) == 0:
            raise ValueError("Training DataLoader is empty.")

        if resume_from is not None:
            self.resume(resume_from)

        target_steps = max_steps if max_steps is not None else self.config.training.max_steps
        accum_steps = self.config.training.grad_accum_steps
        eval_interval = self.config.training.eval_interval
        ckpt_interval = self.config.training.checkpoint_interval
        log_interval = self.config.training.log_interval

        last_train_loss: float | None = None
        last_val_loss: float | None = None
        checkpoints_saved: list[str] = []
        history: list[dict[str, float | int | None]] = []
        interrupted = False

        run_tokens = 0
        start_time = time.perf_counter()

        def next_micro_batch_iter() -> Any:
            while True:
                yield from train_loader
                self.epoch += 1

        batch_iter = next_micro_batch_iter()

        try:
            while self.global_step < target_steps:
                micro_batches = [next(batch_iter) for _ in range(accum_steps)]
                train_loss, step_tokens, current_lr = self.train_step(micro_batches)
                last_train_loss = train_loss
                run_tokens += step_tokens

                val_loss_this_step: float | None = None
                if (
                    val_loader is not None
                    and eval_interval > 0
                    and (self.global_step % eval_interval == 0 or self.global_step == target_steps)
                ):
                    val_loss_this_step = self.evaluate(val_loader)
                    last_val_loss = val_loss_this_step

                elapsed = max(time.perf_counter() - start_time, 1e-9)
                tok_per_sec = run_tokens / elapsed

                if log_interval > 0 and (
                    self.global_step % log_interval == 0
                    or self.global_step == 1
                    or self.global_step == target_steps
                ):
                    entry: dict[str, float | int | None] = {
                        "step": self.global_step,
                        "epoch": self.epoch,
                        "train_loss": train_loss,
                        "val_loss": val_loss_this_step,
                        "lr": current_lr,
                        "tokens_per_sec": tok_per_sec,
                        "perplexity": float(torch.exp(torch.tensor(train_loss)).item()),
                        "grad_norm": getattr(self, "_last_grad_norm", 0.0),
                        "tokens_seen": self.total_tokens_seen,
                    }
                    if val_loss_this_step is not None:
                        entry["val_perplexity"] = float(
                            torch.exp(torch.tensor(val_loss_this_step)).item()
                        )
                    history.append(entry)
                    if verbose:
                        val_str = (
                            f" | val_loss={val_loss_this_step:.4f}"
                            if val_loss_this_step is not None
                            else ""
                        )
                        print(
                            f"[step {self.global_step}/{target_steps} | epoch {self.epoch}] "
                            f"train_loss={train_loss:.4f}{val_str} | "
                            f"lr={current_lr:.2e} | tok/s={tok_per_sec:,.1f}"
                        )

                if (
                    self.checkpoint_dir is not None
                    and ckpt_interval > 0
                    and self.global_step % ckpt_interval == 0
                ):
                    ckpt_path = self.checkpoint_dir / f"checkpoint_step_{self.global_step}.pt"
                    self.save(ckpt_path, extra_metadata={"last_train_loss": last_train_loss})
                    checkpoints_saved.append(str(ckpt_path))
                if (
                    self.checkpoint_dir is not None
                    and val_loss_this_step is not None
                    and (self.best_val_loss is None or val_loss_this_step < self.best_val_loss)
                ):
                    self.best_val_loss = val_loss_this_step
                    best_path = self.checkpoint_dir / "checkpoint_best.pt"
                    self.save(
                        best_path,
                        extra_metadata={"best_validation": True, "val_loss": val_loss_this_step},
                    )
        except KeyboardInterrupt:
            interrupted = True
            if self.checkpoint_dir is not None:
                ckpt_path = (
                    self.checkpoint_dir / f"checkpoint_interrupted_step_{self.global_step}.pt"
                )
                self.save(ckpt_path, extra_metadata={"interrupted": True})
                checkpoints_saved.append(str(ckpt_path))

        elapsed_total = max(time.perf_counter() - start_time, 1e-9)
        return TrainingResult(
            final_step=self.global_step,
            final_epoch=self.epoch,
            last_train_loss=last_train_loss,
            last_val_loss=last_val_loss,
            tokens_per_sec=run_tokens / elapsed_total,
            total_tokens_seen=self.total_tokens_seen,
            elapsed_sec=elapsed_total,
            device=str(self.device),
            precision=self.precision,
            interrupted=interrupted,
            checkpoints_saved=checkpoints_saved,
            history=history,
            peak_cuda_memory_mb=(
                torch.cuda.max_memory_allocated(self.device) / 1048576
                if self.device.type == "cuda"
                else None
            ),
        )
