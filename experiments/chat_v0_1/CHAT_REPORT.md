# Experimental Basic Chat Runtime v0.1

The terminal chat now loads the existing step-120 diagnostic checkpoint, maintains a bounded multi-turn prompt history, supports exit commands, and exposes temperature, top-k, top-p, repetition penalty and no-repeat n-gram controls. It warns users that the model is experimental and undertrained.

The existing generation investigation remains the ground truth for quality: outputs frequently collapse into whitespace/repeated-token loops. Decoding controls can bound some loops but cannot create language understanding. This runtime is usable for pipeline experimentation, not conversational deployment.

Launch:

`\.venv\Scripts\python.exe scripts/chat.py --checkpoint experiments/cpu_extended_diagnostic/checkpoints/checkpoint_step_120.pt --tokenizer data/tokenizer`
