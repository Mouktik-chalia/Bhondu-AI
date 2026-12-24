# Model improvements

Implemented, compatibility-preserving changes:

- Optional key padding masks in causal attention.
- Optional PAD exclusion from cross-entropy loss.
- Strict input tensor and attention-mask validation.
- Explicit model-dimension and dropout validation.
- Regression tests for causal isolation, finite gradients, padding, shape and context errors.

No tokenizer IDs, checkpoints, configs/base.yaml, Phase42 records or training runs were changed. Existing checkpoints load unchanged when the new optional arguments are omitted. No claim of improved intelligence is made; only numerical and masking reliability were tested.
