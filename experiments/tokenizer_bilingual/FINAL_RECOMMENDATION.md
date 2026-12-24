# Bilingual tokenizer evaluation: evidence and next steps

## Scope

This report compares the existing active 501-token tokenizer with the 512, 768, 1024, and 1536 candidates. No model training was performed. The production tokenizer, checkpoints, `configs/base.yaml`, datasets, and manifests were read only.

The active tokenizer artifact stores `config.vocab_size = 8000`, which is its target, but has 241 learned merges and **501 active tokens** (256 byte IDs + 4 special IDs + 241 merges). The five tokenizers load successfully and share PAD=256, UNK=257, BOS=258, EOS=259. Candidate merge counts are 252, 508, 764, and 1276.

## Benchmark and provenance

The benchmark has 342 unique examples. It contains 50 original synthetic benchmark examples in each of four English categories (200 total), plus all 71 Phase 42 validation and 71 test records (142 total) mapped across the four Roman Hinglish/mixed categories. No training records are included. English benchmark text is marked `source_type=synthetic_benchmark` and `human_written=false`. Phase 42 examples retain record IDs, source split, synthetic origin, approval status, reviewer, decision date, and decision reason. They remain explicitly labeled synthetic-origin and not human-authored.

| Category | Examples |
|---|---:|
| Everyday English | 50 |
| Educational and explanatory English | 50 |
| Technical English | 50 |
| Indian-context English | 50 |
| Everyday Roman Hinglish | 28 |
| Educational Roman Hinglish | 30 |
| Technical Roman Hinglish | 36 |
| Natural English-Hinglish mixed conversation | 48 |

Hinglish counts reflect the available validation/test set, not a claim of 50 examples per category. Those records come from a small, synthetic-origin dataset. The category mapping is documented in the benchmark script and is an evaluation grouping, not a change to source labels or review decisions.

## Aggregate token efficiency

Tokens per whitespace-separated word (lower is more compact):

| Tokenizer | English (200) | Roman Hinglish (94) | Mixed (48) | Combined (342) |
|---|---:|---:|---:|---:|
| Existing 501 | 4.4000 | 5.0492 | 5.1364 | 4.7440 |
| Candidate 512 | 3.8962 | 3.6744 | 3.7133 | 3.7912 |
| Candidate 768 | 3.5128 | 3.3870 | 3.4197 | 3.4552 |
| Candidate 1024 | 3.3179 | 3.2240 | 3.2680 | 3.2785 |
| Candidate 1536 | 3.0949 | 3.0224 | 3.0561 | 3.0644 |

Candidates reduce token counts in every category as vocabulary size rises. Candidate 1536 has the lowest measured tokens-per-word in all eight categories. This is evidence of better compression on this benchmark, not evidence of semantic quality or conversational ability. Per-category character totals, token totals, characters per token, per-example mean/median/maximum, exact round-trip counts, unknown counts, and context fit at 128/256/512/1024 are in `detailed_results.json` and `category_comparison.csv`.

All five tokenizers round-tripped every benchmark example exactly and emitted zero UNK tokens. The punctuation, apostrophe, contractions, numeric, URL, abbreviation, newline, symbol, spelling-variation, code-switching, and Unicode probes also round-tripped exactly with zero UNK tokens.

## Generalization and risk

On approved Phase 42 records, train-to-held-out tokens-per-word gaps (validation minus train; test minus train) are:

| Tokenizer | Validation gap | Test gap |
|---|---:|---:|
| Existing 501 | -0.0080 | +0.0083 |
| Candidate 512 | +0.0033 | +0.0486 |
| Candidate 768 | +0.0476 | +0.0712 |
| Candidate 1024 | +0.0545 | +0.1094 |
| Candidate 1536 | +0.0844 | +0.1269 |

The increasing held-out compression gap is consistent with larger candidates having more training-corpus-specific merges. It does not by itself prove harmful overfitting. The 1536 candidate still compresses held-out Hinglish better in absolute terms than smaller candidates, but its advantage should be checked on a larger, independently collected and appropriately licensed corpus. Candidate vocabularies were trained on only 583 short Phase 42 training records, so merge generality is weakly evidenced. A formal merge-level frequency/coverage audit on an independent English corpus is still missing.

English benchmark results are out-of-training-distribution by construction, while the candidate tokenizers were trained only on Phase 42 Hinglish training data. The English examples are synthetic benchmark text, not a representative sample of natural English. This is insufficient to establish an acceptable English/Hinglish balance for a commercial tokenizer.

## Recommendation

- **Best compression supported by this benchmark:** 1536 tokens. It wins every measured category and group, so its improvement is not confined to one language grouping. This is a tokenizer-efficiency result only.
- **Is 1536 genuinely better or just benefiting from more merges?** Both explanations remain plausible. It has the best held-out compression too, but the train-to-test gap is the largest (+0.1269 tokens/word). The experiment has no independent training corpus, so it cannot distinguish broad reusable merges from merges specialized to the 583 training records.
- **English/Hinglish balance:** not established. Both families benefit from larger vocabularies here, but English examples are synthetic and Hinglish held-out coverage is small. Do not freeze a tokenizer from this evidence.
- **More English training corpus:** yes, before tokenizer freeze. Add a substantial, legally cleared and representative English corpus to tokenizer training, retain a held-out English split, then compare on fresh English and Roman Hinglish evaluation material.
- **Pretraining readiness:** the 725 approved records (583/71/71), all synthetic-origin, are far too little to support a claim of sufficient general-purpose model pretraining data. Tokenizer compression does not change that conclusion.
- **Still missing:** independent English and Hinglish samples; licensing/provenance review for added sources; broader spelling, dialect, domain, and long-context coverage; merge frequency/coverage and corpus-specificity analysis; uncertainty estimates across multiple corpus splits; and downstream model evidence after an independently justified tokenizer choice.

This report does not select or freeze a production tokenizer and does not claim model intelligence or conversational ability.
