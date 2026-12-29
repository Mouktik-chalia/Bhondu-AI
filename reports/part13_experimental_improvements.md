# Bhondu AI Part 13 — Experimental & Future Improvements Classification

Per Part 13 research discipline, experimental ideas are **never** presented as proven solutions.

## 1. Worth Testing Experimentally NOW (Included as Safe Isolated Steps in Part 13)
| Improvement | Status in Part 13 | Why Experimental | Safety Guard |
| --- | --- | --- | --- |
| **Stage 0 FineWeb-Edu CPT (`sample-10BT`, `int_score>=3`, ~460K tokens)** | Enabled in Cell 9 (`RUN_STAGE0_FINEWEB_CPT = True`) | Small token slice (~0.6% of Chinchilla) may only modestly shift factual representations; classifier used Llama-3-70B-Instruct annotations (disclosed). | 20% chat replay + **automatic rollback** if `val_en` rises `> +0.15` nats. |
| **Length-Normalized DPO + Smaug DPOP + Iterative RPO NLL** | Enabled in Cell 12 (`RUN_DPO_EXPERIMENT = True`) | Only `98` preference pairs; preference tuning on tiny datasets can drift tone or overfit even with length-norm + DPOP + NLL. | Saved separately as `dpo_candidate.pt`; never overwrites `best.pt`; ranked head-to-head against SFT in Cells 13 & 15. |

## 2. Worth Doing in V2 (NOT Changed in Part 13 to Preserve Checkpoint Compatibility)
| Improvement | Why Deferred | Expected Impact |
| --- | --- | --- |
| **Balanced `16K` EN + Roman Hinglish Tokenizer** | Replaces `tokenizer_8k.json`, invalidating all `V4`–`Part 13` checkpoints. | Directly fixes the measured **`2.27–2.81 tok/w`** Roman Hinglish fertility penalty (`1/14` common words vs EN `9/14`). |
| **`1B+` Token Clean Pretraining Run (Chinchilla / SmolLM2-style)** | Exceeds single Kaggle notebook session budget; requires multi-session data pipeline. | Addresses the root factual knowledge limit (`Chinchilla 20×` = ~`1.6B` tokens minimum for `80.9M`; `SmolLM2-135M` used `2T`). |
| **Optional `databricks-dolly-15k` (`CC-BY-SA-3.0`, `13,967` local rows)** | Held conditional (`INCLUDE_DOLLY_CC_BY_SA = False`) pending owner sign-off on ShareAlike terms. | Largest clean human instruction unlock already on local disk. |
| **Optional `lin-says/everyday-english-conversations` (`CC-BY-4.0`)** | Held conditional (`FETCH_LIN_SAYS_CONDITIONAL = False`) pending line-by-line authorship verification. | Adds everyday ESL greetings/small talk once provenance is confirmed. |
| **App-Layer Hybrid RAG (`src/bhondu_ai/rag/`) + Live Tool Connectors** | Already implemented as a decoupled package! Kept **off** during base-model benchmarking so intelligence is measured honestly. | Solves encyclopedic factuality & live weather/stock prices cleanly without forcing weights to memorize mutable facts. |

## 3. Not Worth Complexity Right Now / Rejected
- **Another decoding-parameter sweep:** Diminishing returns; Part 12 baseline locked.
- **Increasing parameters beyond `80.9M`:** Adding parameters to a data-starved model worsens Chinchilla undertraining.
- **Self-rating / self-evaluation prompts:** Explicitly prohibited by Part 13 design.
- **Unverified / NC / synthetic datasets (`persona-chat`, `sciq`, `alpaca`, `no_robots`, `simple-everyday-conversations`):** Kept strictly excluded/quarantined.
