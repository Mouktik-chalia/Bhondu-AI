# Usage

`generate_tokens(..., temperature=0, top_k=0, top_p=1)` is greedy. Optional controls are `repetition_penalty>=1`, `no_repeat_ngram_size`, `min_new_tokens`, and `stop_token_sequences=[[token_a, token_b]]`. `generate_text` exposes the same options. EOS remains enabled by default through the tokenizer; set `stop_on_eos=False` to disable it.
