# Model architecture audit

The model is a conventional pre-norm decoder: token plus learned positional embeddings, repeated causal self-attention/MLP residual blocks, final LayerNorm and a vocabulary projection. The causal lower-triangular mask was correct. Residual initialization scales attention/MLP output projections by `1/sqrt(2*n_layers)`. Weight tying is correctly implemented.

The main reliability gap was that the model had no way to mask PAD keys. The forward path now accepts an optional `attention_mask`; PAD keys are excluded from attention and `pad_token_id` can be ignored in loss. Existing callers remain compatible because both arguments are optional. Input rank/dtype, mask shape/device and context length are validated.

This remains a small learned-position, dense-attention architecture. It has no KV cache, rotary positions, packed-sequence support or production-scale optimization. Those are limitations, not proven bugs.
