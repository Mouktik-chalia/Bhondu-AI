"""Decoder-only Transformer language model built from scratch in PyTorch.

All weights are initialized randomly; no pretrained weights are used.
Designed for both local CPU verification and Google Colab GPU training.
"""

from __future__ import annotations

import math

import torch
import torch.nn as nn
import torch.nn.functional as F

from bhondu_ai.config import ModelConfig


class CausalSelfAttention(nn.Module):
    """Multi-head causal self-attention with an upper-triangular mask."""

    def __init__(self, config: ModelConfig) -> None:
        super().__init__()
        if config.d_model % config.n_heads != 0:
            raise ValueError(
                f"d_model ({config.d_model}) must be divisible by n_heads ({config.n_heads})."
            )

        self.n_heads: int = config.n_heads
        self.d_model: int = config.d_model
        self.head_dim: int = config.d_model // config.n_heads

        # Combined projection for queries, keys, and values.
        self.qkv_proj = nn.Linear(config.d_model, 3 * config.d_model, bias=config.bias)
        self.out_proj = nn.Linear(config.d_model, config.d_model, bias=config.bias)
        self.attn_dropout = nn.Dropout(config.dropout)
        self.resid_dropout = nn.Dropout(config.dropout)

        # Register a causal mask so position i can only attend to positions <= i.
        mask = torch.tril(torch.ones(config.context_length, config.context_length))
        self.register_buffer(
            "causal_mask",
            mask.view(1, 1, config.context_length, config.context_length),
            persistent=False,
        )

    def forward(self, x: torch.Tensor, attention_mask: torch.Tensor | None = None) -> torch.Tensor:
        batch_size, seq_len, embed_dim = x.shape

        qkv = self.qkv_proj(x)
        q, k, v = qkv.split(self.d_model, dim=2)

        q = q.view(batch_size, seq_len, self.n_heads, self.head_dim).transpose(1, 2)
        k = k.view(batch_size, seq_len, self.n_heads, self.head_dim).transpose(1, 2)
        v = v.view(batch_size, seq_len, self.n_heads, self.head_dim).transpose(1, 2)

        scale = 1.0 / math.sqrt(self.head_dim)
        scores = (q @ k.transpose(-2, -1)) * scale
        causal_slice = self.causal_mask[:, :, :seq_len, :seq_len]
        scores = scores.masked_fill(causal_slice == 0, float("-inf"))
        if attention_mask is not None:
            key_mask = attention_mask.to(dtype=torch.bool).view(batch_size, 1, 1, seq_len)
            scores = scores.masked_fill(~key_mask, float("-inf"))

        # Prevent NaN when an entire query row is masked out (all keys -inf).
        all_masked = ~torch.isfinite(scores).any(dim=-1, keepdim=True)
        safe_scores = torch.where(all_masked, torch.zeros_like(scores), scores)
        weights = F.softmax(safe_scores, dim=-1)
        weights = weights.masked_fill(all_masked, 0.0)
        weights = self.attn_dropout(weights)

        attn_out = weights @ v
        attn_out = attn_out.transpose(1, 2).contiguous().view(batch_size, seq_len, embed_dim)
        return self.resid_dropout(self.out_proj(attn_out))


class FeedForward(nn.Module):
    """Position-wise feed-forward network (MLP) with GELU activation."""

    def __init__(self, config: ModelConfig) -> None:
        super().__init__()
        hidden_dim = 4 * config.d_model
        self.fc1 = nn.Linear(config.d_model, hidden_dim, bias=config.bias)
        self.activation = nn.GELU()
        self.fc2 = nn.Linear(hidden_dim, config.d_model, bias=config.bias)
        self.dropout = nn.Dropout(config.dropout)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.fc1(x)
        x = self.activation(x)
        x = self.fc2(x)
        return self.dropout(x)


class DecoderBlock(nn.Module):
    """Pre-norm Transformer decoder block with residual connections."""

    def __init__(self, config: ModelConfig) -> None:
        super().__init__()
        self.norm1 = nn.LayerNorm(config.d_model, bias=config.bias)
        self.attn = CausalSelfAttention(config)
        self.norm2 = nn.LayerNorm(config.d_model, bias=config.bias)
        self.ffn = FeedForward(config)

    def forward(self, x: torch.Tensor, attention_mask: torch.Tensor | None = None) -> torch.Tensor:
        x = x + self.attn(self.norm1(x), attention_mask=attention_mask)
        x = x + self.ffn(self.norm2(x))
        return x


class BhonduTransformerLM(nn.Module):
    """Autoregressive decoder-only Transformer language model for Bhondu AI."""

    def __init__(self, config: ModelConfig) -> None:
        super().__init__()
        self.config: ModelConfig = config

        self.token_embedding = nn.Embedding(config.vocab_size, config.d_model)
        self.position_embedding = nn.Embedding(config.context_length, config.d_model)
        self.embed_dropout = nn.Dropout(config.dropout)

        self.blocks = nn.ModuleList([DecoderBlock(config) for _ in range(config.n_layers)])
        self.final_norm = nn.LayerNorm(config.d_model, bias=config.bias)
        self.lm_head = nn.Linear(config.d_model, config.vocab_size, bias=False)

        if config.use_weight_tying:
            self.lm_head.weight = self.token_embedding.weight

        self.apply(self._init_weights)
        # Scale residual output projections for stable deep initialization.
        residual_std = 0.02 / math.sqrt(2 * config.n_layers)
        for name, param in self.named_parameters():
            if name.endswith("out_proj.weight") or name.endswith("fc2.weight"):
                nn.init.normal_(param, mean=0.0, std=residual_std)

    def _init_weights(self, module: nn.Module) -> None:
        if isinstance(module, nn.Linear):
            nn.init.normal_(module.weight, mean=0.0, std=0.02)
            if module.bias is not None:
                nn.init.zeros_(module.bias)
        elif isinstance(module, nn.Embedding):
            nn.init.normal_(module.weight, mean=0.0, std=0.02)

    def count_parameters(self, non_embedding: bool = False) -> int:
        """Return total trainable parameter count.

        If ``non_embedding=True``, subtracts positional embeddings (and token
        embeddings when they are not tied with the output head).
        """
        total = sum(p.numel() for p in self.parameters())
        if non_embedding:
            total -= self.position_embedding.weight.numel()
            if not self.config.use_weight_tying:
                total -= self.token_embedding.weight.numel()
        return total

    def forward(
        self,
        input_ids: torch.Tensor,
        targets: torch.Tensor | None = None,
        attention_mask: torch.Tensor | None = None,
        pad_token_id: int | None = None,
    ) -> tuple[torch.Tensor, torch.Tensor | None]:
        """Run a forward pass.

        Args:
            input_ids: Integer tensor of shape ``(batch_size, seq_len)``.
            targets: Optional integer tensor of shape ``(batch_size, seq_len)``
                for next-token cross-entropy loss.

        Returns:
            ``(logits, loss)`` where ``logits`` has shape
            ``(batch_size, seq_len, vocab_size)`` and ``loss`` is a scalar
            tensor when ``targets`` is provided, otherwise ``None``.
        """
        batch_size, seq_len = input_ids.shape
        if input_ids.ndim != 2 or input_ids.dtype != torch.long:
            raise ValueError("input_ids must be a rank-2 torch.long tensor.")
        if attention_mask is not None and (
            attention_mask.shape != input_ids.shape or attention_mask.device != input_ids.device
        ):
            raise ValueError("attention_mask must match input_ids shape and device.")
        if seq_len > self.config.context_length:
            raise ValueError(
                f"Sequence length ({seq_len}) exceeds model context_length "
                f"({self.config.context_length})."
            )

        positions = torch.arange(0, seq_len, dtype=torch.long, device=input_ids.device)
        x = self.token_embedding(input_ids) + self.position_embedding(positions)
        x = self.embed_dropout(x)

        for block in self.blocks:
            x = block(x, attention_mask=attention_mask)

        x = self.final_norm(x)
        logits = self.lm_head(x)

        loss: torch.Tensor | None = None
        if targets is not None:
            if targets.shape != input_ids.shape:
                raise ValueError(
                    f"targets shape {tuple(targets.shape)} must match "
                    f"input_ids shape {tuple(input_ids.shape)}."
                )
            ignore_index = pad_token_id if pad_token_id is not None else -100
            loss = F.cross_entropy(
                logits.reshape(batch_size * seq_len, self.config.vocab_size),
                targets.reshape(batch_size * seq_len),
                ignore_index=ignore_index,
            )

        return logits, loss
