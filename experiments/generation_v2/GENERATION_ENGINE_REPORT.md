# Generation engine v2

Added repetition penalty, no-repeat n-gram blocking, minimum generated-token limits and stop-token sequences while preserving greedy, temperature, top-k, top-p and EOS behavior. Invalid limits are rejected. The existing model path remains a full-context recomputation path; KV caching was not forced because the current Transformer forward API has no per-layer cache contract and a safe cache would require a broader compatibility change.

These controls change decoding behavior, not model knowledge or undertraining. No tokenizer, checkpoint or training data changed.
