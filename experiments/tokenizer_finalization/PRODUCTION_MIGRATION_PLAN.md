# Production tokenizer migration plan

1. Version the tokenizer as an immutable artifact containing tokenizer JSON, special-token map, training-corpus manifest/hash and benchmark report.
2. Train a fresh candidate only after the legal corpus gate and independent bilingual validation gate pass.
3. Validate exact special-token IDs, active vocabulary, encode/decode round trips, unknown behavior, whitespace/newline preservation and context-fit regression tests.
4. Retokenize every training/validation/test split with the new version; never mix token IDs from versions.
5. Create a new model configuration with the exact vocabulary size. Initialize a new checkpoint; do not silently resize or reuse an incompatible checkpoint. Any embedding resize must be a separately reviewed experiment with a documented initialization policy.
6. Record tokenizer ID and hash in every checkpoint and evaluation result. Require strict compatibility at load time.
7. Run baseline-versus-candidate loss and generation comparisons on identical held-out examples.
8. Roll back by selecting the prior tokenizer/checkpoint pair; retain old artifacts and manifests unchanged.
