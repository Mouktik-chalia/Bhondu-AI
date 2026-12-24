# CPU runtime smoke test

Completed 5 CPU steps with the active 501-token tokenizer and the isolated debug model (134,784 parameters). Training used only `data/processed/phase42_approved/train.jsonl`; validation used only `val.jsonl`. The records are synthetic-origin, human-reviewed, and not human-authored.

Training loss: `6.239927` → `6.123396`. Validation loss: `6.078962`. All recorded losses were finite. A checkpoint was saved and loaded into a fresh model; the saved step was `5`.

Three deterministic English/Roman Hinglish prompts generated non-empty decoded outputs with valid token IDs. These outputs are smoke-test artifacts only and do not demonstrate conversational ability. Exact outputs are in `generation_samples.json`.
