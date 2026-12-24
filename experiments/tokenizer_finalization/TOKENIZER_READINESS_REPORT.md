# Tokenizer readiness report

## Decision

Keep the production 501-token tokenizer unchanged. For an isolated future experiment, use the 1,024-token candidate as the preferred controlled candidate and 768 as the backup. Candidate 1,536 has the best measured compression, but it was learned from only 583 Phase42 training records and has the largest held-out gap; it is not defensible as a production choice yet. Vocabulary 8,000 is not currently justified by the available corpus or independent-English evidence.

## Artifact audit

The production tokenizer has 501 active tokens and 241 merges. Candidates have 512/252, 768/508, 1,024/764 and 1,536/1,276 active tokens/merges. All use special IDs pad=256, unk=257, bos=258 and eos=259. Existing benchmark records report exact round trips and zero unknown tokens for all 342 items and all candidates. The byte-level implementation preserves whitespace, punctuation, newlines and mixed-language text.

## Benchmark evidence

On the 342-item benchmark (200 English, 94 Roman Hinglish, 48 mixed), combined tokens/word were: 501=4.355, 512=3.455, 768=3.278, 1,024=3.279 and 1,536=3.064. Candidate 1,536 wins compression in every reported category. On Phase42 held-out splits, train-to-test gaps were 512=0.0486, 768=0.0712, 1,024=0.1094 and 1,536=0.1269 tokens/word. Context-fit at 128 tokens improves from 501 to 1,536, while every candidate reaches 100% at 256 tokens.

These are compression and round-trip results, not language-model quality. Candidates were trained on the small Phase42 Hinglish training split; English examples are synthetic benchmark text and are not an independent natural-English corpus. Larger vocabularies also cost embedding/output capacity and can overfit corpus-specific merges.

## Compatibility

The Transformer uses vocabulary-sized input embeddings and output projection with weight tying enabled by default. Configuration and checkpoint vocabulary sizes must match exactly. Existing diagnostic checkpoints are compatible with the 501-token tokenizer only. No tokenizer, checkpoint, base config or dataset was changed.

## Promotion gates

Before production promotion, retrain candidates on a substantially larger, legally cleared bilingual corpus; evaluate on an independent English/Hinglish holdout; report unknowns, normalization/whitespace round trips, context fit, merge coverage and downstream loss; then train a fresh model/checkpoint with the selected vocabulary. Do not resize an existing production checkpoint in place.
