"""Autoregressive text generation for Bhondu AI's decoder-only Transformer.

Supports:
- Greedy decoding (``temperature == 0``)
- Temperature scaling
- Top-k filtering
- Top-p (nucleus) sampling
- EOS token stopping
- Context-length sliding-window protection
- Reproducible generation with an optional local seed
- Device-aware inference under ``model.eval()`` and ``torch.inference_mode()``
"""
# ruff: noqa

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol

import torch
import torch.nn as nn

from bhondu_ai.config import GenerationConfig
from bhondu_ai.training.trainer import resolve_device


class TokenizerProtocol(Protocol):
    """Minimal tokenizer interface satisfied by ``BPETokenizer``."""

    @property
    def eos_token_id(self) -> int: ...

    def encode(
        self,
        text: str,
        add_bos: bool = False,
        add_eos: bool = False,
    ) -> list[int]: ...

    def decode(
        self,
        token_ids: Sequence[int],
        skip_special_tokens: bool = False,
    ) -> str: ...


@dataclass
class GenerationResult:
    """Structured output returned by ``generate_text()``."""

    prompt: str
    generated_text: str
    full_text: str
    prompt_token_ids: list[int]
    generated_token_ids: list[int]
    token_ids: list[int]
    stopped_on_eos: bool
    num_generated_tokens: int
    device: str


def validate_generation_params(
    max_new_tokens: int,
    temperature: float,
    top_k: int,
    top_p: float,
) -> None:
    """Validate decoding hyperparameters and raise clear ``ValueError`` messages."""
    if isinstance(max_new_tokens, bool) or not isinstance(max_new_tokens, int):
        raise TypeError(f"max_new_tokens must be an int, got {type(max_new_tokens).__name__}.")
    if max_new_tokens < 0:
        raise ValueError(f"max_new_tokens must be non-negative, got {max_new_tokens}.")

    if isinstance(temperature, bool) or not isinstance(temperature, (int, float)):
        raise TypeError(f"temperature must be a float, got {type(temperature).__name__}.")
    if not math.isfinite(temperature) or temperature < 0.0:
        raise ValueError(f"temperature must be finite and >= 0.0, got {temperature}.")

    if isinstance(top_k, bool) or not isinstance(top_k, int):
        raise TypeError(f"top_k must be an int, got {type(top_k).__name__}.")
    if top_k < 0:
        raise ValueError(f"top_k must be non-negative, got {top_k}.")

    if isinstance(top_p, bool) or not isinstance(top_p, (int, float)):
        raise TypeError(f"top_p must be a float, got {type(top_p).__name__}.")
    if not math.isfinite(top_p) or not (0.0 < top_p <= 1.0):
        raise ValueError(f"top_p must be finite and in (0.0, 1.0], got {top_p}.")


def apply_top_k_filtering(logits: torch.Tensor, top_k: int) -> torch.Tensor:
    """Keep only the ``top_k`` highest logits per row, masking the rest to ``-inf``."""
    if top_k < 0:
        raise ValueError(f"top_k must be non-negative, got {top_k}.")
    if top_k == 0 or top_k >= logits.size(-1):
        return logits

    top_values, _ = torch.topk(logits, top_k, dim=-1)
    threshold = top_values[..., -1, None]
    return logits.masked_fill(logits < threshold, float("-inf"))


def apply_top_p_filtering(logits: torch.Tensor, top_p: float) -> torch.Tensor:
    """Filter logits using nucleus (top-p) sampling while always keeping >= 1 token."""
    if not math.isfinite(top_p) or not (0.0 < top_p <= 1.0):
        raise ValueError(f"top_p must be finite and in (0.0, 1.0], got {top_p}.")
    if top_p >= 1.0:
        return logits

    sorted_logits, sorted_indices = torch.sort(logits, descending=True, dim=-1)
    sorted_probs = torch.softmax(sorted_logits, dim=-1)
    cumulative_probs = torch.cumsum(sorted_probs, dim=-1)

    # Remove tokens once cumulative probability exceeds top_p, shifted right by one
    # so the first token pushing cumulative probability over top_p is kept.
    sorted_remove_mask = cumulative_probs > top_p
    sorted_remove_mask[..., 1:] = sorted_remove_mask[..., :-1].clone()
    sorted_remove_mask[..., 0] = False

    remove_mask = torch.zeros_like(logits, dtype=torch.bool)
    remove_mask.scatter_(dim=-1, index=sorted_indices, src=sorted_remove_mask)
    return logits.masked_fill(remove_mask, float("-inf"))


def sample_next_token(
    logits: torch.Tensor,
    temperature: float = 1.0,
    top_k: int = 0,
    top_p: float = 1.0,
    generator: torch.Generator | None = None,
) -> torch.Tensor:
    """Select the next token ID of shape ``(batch_size, 1)`` from logits."""
    if logits.ndim != 2:
        raise ValueError(
            f"logits must have shape (batch_size, vocab_size), got {tuple(logits.shape)}."
        )
    if logits.size(-1) == 0:
        raise ValueError("logits vocab dimension must be non-empty.")

    validate_generation_params(
        max_new_tokens=0,
        temperature=temperature,
        top_k=top_k,
        top_p=top_p,
    )

    if temperature == 0.0:
        return torch.argmax(logits, dim=-1, keepdim=True)

    scaled_logits = logits / float(temperature)
    filtered = apply_top_k_filtering(scaled_logits, top_k=top_k)
    filtered = apply_top_p_filtering(filtered, top_p=top_p)

    probs = torch.softmax(filtered, dim=-1)
    return torch.multinomial(probs, num_samples=1, generator=generator)


def _apply_repetition_penalty(logits: torch.Tensor, ids: torch.Tensor, penalty: float) -> torch.Tensor:
    if penalty == 1.0: return logits
    result = logits.clone()
    for row, history in enumerate(ids.tolist()):
        for token in set(history):
            result[row, token] = result[row, token] / penalty if result[row, token] > 0 else result[row, token] * penalty
    return result


def _ban_repeated_ngrams(logits: torch.Tensor, ids: torch.Tensor, n: int) -> torch.Tensor:
    if n <= 0 or ids.size(1) < n - 1: return logits
    result = logits.clone()
    for row in range(ids.size(0)):
        history = ids[row].tolist(); prefix = tuple(history[-(n - 1):]); banned = {history[i + n - 1] for i in range(len(history) - n + 1) if tuple(history[i:i+n-1]) == prefix}
        if banned: result[row, list(banned)] = float("-inf")
    return result


def _infer_model_device(model: nn.Module) -> torch.device:
    for param in model.parameters():
        return param.device
    for buffer in model.buffers():
        return buffer.device
    return torch.device("cpu")


def generate_tokens(
    model: nn.Module,
    prompt_ids: Sequence[int] | torch.Tensor,
    max_new_tokens: int = 128,
    temperature: float = 0.8,
    top_k: int = 40,
    top_p: float = 0.95,
    eos_token_id: int | None = None,
    seed: int | None = None,
    device: str | torch.device | None = None,
    context_length: int | None = None,
    valid_vocab_size: int | None = None,
    repetition_penalty: float = 1.0,
    no_repeat_ngram_size: int = 0,
    min_new_tokens: int = 0,
    stop_token_sequences: Sequence[Sequence[int]] | None = None,
) -> tuple[torch.Tensor, bool]:
    """Autoregressively generate tokens from ``prompt_ids``.

    Returns ``(output_ids, stopped_on_eos)`` where ``output_ids`` has shape
    ``(batch_size, prompt_len + num_generated_tokens)``.
    """
    validate_generation_params(
        max_new_tokens=max_new_tokens,
        temperature=temperature,
        top_k=top_k,
        top_p=top_p,
    )
    if repetition_penalty < 1.0 or not math.isfinite(repetition_penalty): raise ValueError("repetition_penalty must be finite and >= 1")
    if no_repeat_ngram_size < 0 or min_new_tokens < 0 or min_new_tokens > max_new_tokens: raise ValueError("invalid repetition or token limits")

    if device is None:
        target_device = _infer_model_device(model)
    elif isinstance(device, str):
        target_device = resolve_device(device)
    else:
        target_device = device

    model_cfg = getattr(model, "config", None)
    max_ctx: int | None = (
        context_length
        if context_length is not None
        else getattr(model_cfg, "context_length", None)
    )
    vocab_size: int | None = getattr(model_cfg, "vocab_size", None)

    if isinstance(prompt_ids, torch.Tensor):
        if prompt_ids.dtype.is_floating_point or prompt_ids.dtype == torch.bool:
            raise ValueError(f"prompt_ids must have an integer dtype, got {prompt_ids.dtype}.")
        if prompt_ids.ndim == 1:
            input_ids = prompt_ids.unsqueeze(0)
        elif prompt_ids.ndim == 2:
            input_ids = prompt_ids
        else:
            raise ValueError(
                f"prompt_ids must be 1D or 2D, got shape {tuple(prompt_ids.shape)}."
            )
        input_ids = input_ids.to(device=target_device, dtype=torch.long)
    else:
        if len(prompt_ids) == 0:
            raise ValueError("prompt_ids cannot be empty.")
        for idx, tok in enumerate(prompt_ids):
            if isinstance(tok, bool) or not isinstance(tok, int):
                raise ValueError(
                    f"Invalid token ID at index {idx} in prompt_ids: {tok!r} (expected int)."
                )
        input_ids = torch.tensor([list(prompt_ids)], dtype=torch.long, device=target_device)

    if input_ids.size(0) == 0 or input_ids.size(1) == 0:
        raise ValueError("prompt_ids cannot be empty.")

    if vocab_size is not None:
        min_id = int(input_ids.min().item())
        max_id = int(input_ids.max().item())
        if min_id < 0 or max_id >= vocab_size:
            raise ValueError(
                f"prompt_ids contains out-of-range token IDs "
                f"(min={min_id}, max={max_id}, expected [0, {vocab_size - 1}])."
            )

    if max_ctx is not None and max_ctx < 1:
        raise ValueError(f"context_length must be >= 1, got {max_ctx}.")

    if valid_vocab_size is not None:
        if valid_vocab_size < 1:
            raise ValueError(f"valid_vocab_size must be >= 1, got {valid_vocab_size}.")
        if vocab_size is not None and valid_vocab_size > vocab_size:
            raise ValueError(
                f"valid_vocab_size ({valid_vocab_size}) exceeds model vocab_size ({vocab_size})."
            )

    rng: torch.Generator | None = None
    if seed is not None:
        rng = torch.Generator(device=target_device)
        rng.manual_seed(seed)

    model.to(target_device)
    was_training = model.training
    model.eval()
    stopped_on_eos = False

    prompt_len = input_ids.size(1)
    try:
        with torch.inference_mode():
            for _ in range(max_new_tokens):
                cond_ids = (
                    input_ids[:, -max_ctx:]
                    if max_ctx is not None and input_ids.size(1) > max_ctx
                    else input_ids
                )
                outputs = model(cond_ids)
                logits = outputs[0] if isinstance(outputs, tuple) else outputs
                next_logits = logits[:, -1, :]
                # Penalize ONLY generated tokens so user prompt words/facts are never suppressed.
                generated_ids = input_ids[:, prompt_len:]
                if generated_ids.size(1) > 0:
                    next_logits = _apply_repetition_penalty(next_logits, generated_ids, repetition_penalty)
                    next_logits = _ban_repeated_ngrams(next_logits, generated_ids, no_repeat_ngram_size)
                if valid_vocab_size is not None and valid_vocab_size < next_logits.size(-1):
                    next_logits = next_logits.clone()
                    next_logits[:, valid_vocab_size:] = float("-inf")

                next_token = sample_next_token(
                    next_logits,
                    temperature=temperature,
                    top_k=top_k,
                    top_p=top_p,
                    generator=rng,
                )
                input_ids = torch.cat([input_ids, next_token], dim=1)

                generated_count = input_ids.size(1) - prompt_len
                stopped_sequence = any(len(seq) and input_ids.size(1) >= len(seq) and input_ids[0, -len(seq):].tolist() == list(seq) for seq in (stop_token_sequences or []))
                if generated_count >= min_new_tokens and eos_token_id is not None and bool(torch.all(next_token == eos_token_id).item()):
                    stopped_on_eos = True
                    break
                if generated_count >= min_new_tokens and stopped_sequence:
                    stopped_on_eos = True
                    break
    finally:
        if was_training:
            model.train()

    return input_ids, stopped_on_eos


def generate_text(
    model: nn.Module,
    tokenizer: TokenizerProtocol,
    prompt: str,
    config: GenerationConfig | None = None,
    max_new_tokens: int | None = None,
    temperature: float | None = None,
    top_k: int | None = None,
    top_p: float | None = None,
    eos_token_id: int | None = None,
    stop_on_eos: bool = True,
    seed: int | None = None,
    device: str | torch.device | None = None,
    add_bos: bool = False,
    skip_special_tokens: bool = False,
    repetition_penalty: float = 1.0,
    no_repeat_ngram_size: int = 0,
    min_new_tokens: int = 0,
    stop_token_sequences: Sequence[Sequence[int]] | None = None,
) -> GenerationResult:
    """Tokenize ``prompt``, generate new tokens, and decode the result."""
    if not isinstance(prompt, str):
        raise TypeError(f"prompt must be a str, got {type(prompt).__name__}.")

    gen_cfg = config or GenerationConfig()
    eff_max_new_tokens = gen_cfg.max_new_tokens if max_new_tokens is None else max_new_tokens
    eff_temperature = gen_cfg.temperature if temperature is None else temperature
    eff_top_k = gen_cfg.top_k if top_k is None else top_k
    eff_top_p = gen_cfg.top_p if top_p is None else top_p

    prompt_token_ids = tokenizer.encode(prompt, add_bos=add_bos)
    if not prompt_token_ids:
        raise ValueError("Prompt produced no tokens. Provide non-empty text or set add_bos=True.")

    eff_eos_id: int | None
    if not stop_on_eos:
        eff_eos_id = None
    elif eos_token_id is not None:
        eff_eos_id = eos_token_id
    else:
        eff_eos_id = tokenizer.eos_token_id

    vocab_fn = getattr(tokenizer, "get_vocab_size", None)
    valid_vocab_size = int(vocab_fn()) if callable(vocab_fn) else None

    output_ids, stopped_on_eos = generate_tokens(
        model=model,
        prompt_ids=prompt_token_ids,
        max_new_tokens=eff_max_new_tokens,
        temperature=eff_temperature,
        top_k=eff_top_k,
        top_p=eff_top_p,
        eos_token_id=eff_eos_id,
        seed=seed,
        device=device,
        valid_vocab_size=valid_vocab_size,
        repetition_penalty=repetition_penalty, no_repeat_ngram_size=no_repeat_ngram_size,
        min_new_tokens=min_new_tokens, stop_token_sequences=stop_token_sequences,
    )

    all_ids = output_ids[0].tolist()
    generated_ids = all_ids[len(prompt_token_ids) :]
    generated_text = tokenizer.decode(generated_ids, skip_special_tokens=skip_special_tokens)
    full_text = tokenizer.decode(all_ids, skip_special_tokens=skip_special_tokens)

    return GenerationResult(
        prompt=prompt,
        generated_text=generated_text,
        full_text=full_text,
        prompt_token_ids=prompt_token_ids,
        generated_token_ids=generated_ids,
        token_ids=all_ids,
        stopped_on_eos=stopped_on_eos,
        num_generated_tokens=len(generated_ids),
        device=str(output_ids.device),
    )
