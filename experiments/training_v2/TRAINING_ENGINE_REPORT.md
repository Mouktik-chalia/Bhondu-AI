# Training engine v2

The existing trainer already supported CPU/CUDA selection, BF16 fallback to FP16, FP16 GradScaler, gradient accumulation, clipping, atomic checkpoints, scheduler/optimizer/RNG restoration and validation under `no_grad`. Improvements add token counts, perplexity, gradient norms, optional peak CUDA memory, best-validation checkpointing and checkpoint vocabulary compatibility checks. Existing checkpoint paths and formats remain compatible.

CUDA was not available in this environment, so GPU execution was not claimed or benchmarked. No production training was started.
