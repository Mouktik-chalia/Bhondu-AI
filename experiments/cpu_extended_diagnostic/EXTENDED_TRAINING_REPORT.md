# Extended CPU training diagnostic

The isolated 501-token CPU debug model ran for **120 steps** on the Phase 42 training split. Validation used the separate Phase 42 validation split and never entered gradient updates. Train/validation record overlap was zero; both splits remain synthetic-origin, human-reviewed, and not human-authored.

Loss changed from `6.243325` train / `5.568455` validation at the first logged evaluation to `4.707335` train / `4.581287` validation at the end. The final train-validation gap was `-0.126047`. Perplexity and runtime are in `metrics.json`.

Checkpoint step 60 was loaded in a fresh model and Trainer, including optimizer, scheduler, and RNG metadata. Resumed training progressed to step 120. Generation from both checkpoints is recorded exactly in `generation_comparison.json`; repetition and character-loop flags are included. These outputs do not demonstrate conversational ability.

Runtime was `0.77` seconds at approximately `29851.6` source tokens/second. No production training or artifact replacement occurred.
