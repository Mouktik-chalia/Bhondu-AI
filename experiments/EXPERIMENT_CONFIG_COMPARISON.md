# Experimental configurations

All configurations are isolated from `configs/base.yaml` and are for future experiments only. Parameter estimates include tied token embeddings and positional embeddings.

| Config | Layers / width | Context | Batch × accumulation | Estimated params | FP32 parameter memory | Approx. training memory* |
|---|---:|---:|---:|---:|---:|---:|
| CPU debug | 2 / 64 | 64 | 2 × 1 | 0.11M | 0.4 MB | ~2 MB |
| Small GPU | 4 / 128 | 128 | 16 × 4 | 0.52M | 2.1 MB | ~20–40 MB |
| Medium GPU | 8 / 256 | 256 | 8 × 8 | 3.45M | 13.8 MB | ~150–300 MB |

*Training-memory ranges include gradients, AdamW states, activations, and framework overhead; measure on the target GPU before committing. These sizes are small relative to modern GPUs, but available GPU memory, precision support, and batch shape still need verification. Larger tokenizer vocabularies would increase embedding/head memory.

The current approved data cannot support meaningful production training at any of these sizes. Use CPU debug only to validate plumbing after the tokenizer/configuration mismatch is intentionally resolved.
