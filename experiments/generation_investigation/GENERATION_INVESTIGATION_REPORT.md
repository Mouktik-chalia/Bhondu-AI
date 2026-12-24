# Generation investigation

The path is prompt → tokenizer.encode → model context window → logits → temperature/top-k/top-p filtering → sampling/argmax → token IDs → tokenizer.decode. EOS stops only when sampled; PAD is not automatically stopped.

The tokenizer round-trips English and Roman Hinglish and can decode repeated whitespace because byte-level token 32 represents a space. Existing checkpoint outputs show repeated token IDs, often space, with no invalid IDs or decode errors. This is consistent with severe undertraining/model collapse in a five/120-step diagnostic, not a tokenizer corruption bug.

The reported repetition ratio 24.0 is mathematically valid for 24 identical tokens but unbounded and easy to misread as a percentage. It is a metric artifact, not evidence of a generation implementation defect. Whitespace share, repeated bigrams and character-loop flags are included in `decoding_comparison.json`.

Confirmed: no EOS/PAD misuse was observed in these runs; greedy and sampling paths execute; checkpoint loading and tokenizer compatibility pass. Likely cause: insufficient training and tiny synthetic corpus. Unresolved: whether longer, properly sized training would remove collapse. No decoding behavior was changed.
