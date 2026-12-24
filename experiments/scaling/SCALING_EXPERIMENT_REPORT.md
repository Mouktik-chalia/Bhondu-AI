# Scaling experiment report

The planner evaluates tiny, small, medium and larger configurations with vocabulary 501. Parameter, checkpoint and memory values are analytical estimates; CPU timings in `MODEL_SIZE_COMPARISON.json` are measured only when the bounded benchmark is run. CUDA is detected at runtime and was unavailable in this environment (`torch 2.16.0+cpu`), so no GPU measurements are claimed.

Context lengths 128, 256, 512 and 1024 are supported only when `context_length` and input sequence length are configured accordingly. Learned positional embeddings reject longer sequences. Memory grows approximately linearly with context for activations and quadratically for attention score work.
