# Evaluation protocol

Use the exact benchmark manifest, tokenizer and decoding settings for every checkpoint. Checkpoint vocabulary must exactly match the tokenizer. Run each checkpoint on identical inputs with seed 42, CPU or a fixed declared device, temperature 0, top-k 0, top-p 1.0 and max_new_tokens 24. Keep model outputs separate from references. Never place evaluation inputs into training splits.
