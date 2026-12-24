# Training usage

Use `scripts/train.py` with an explicit configuration and `--execute`. `device: auto` selects CUDA when available and CPU otherwise. On CUDA, requested BF16 falls back to FP16 when unsupported; FP16 uses GradScaler. Checkpoint directories should be isolated per experiment. Resume with `--resume`; validation is read-only and never updates gradients.
