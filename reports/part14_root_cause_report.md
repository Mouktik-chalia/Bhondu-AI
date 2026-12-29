# Bhondu AI — Part 14 Root-Cause Investigation Report

**Verified Source:** Executed Part 13 Kaggle notebook `bhondu-ai_(3).ipynb` (`RUN_ID=bhondu_v1_part13_20261227_105353`, Tesla T4 CC 7.5, `torch 2.11.0+cu130`, `FP16`, `HF_TOKEN` loaded, 13 files backed up to private `mouktik6782/Bhondu-AI`).

## 1. Confirmed Part 13 Baseline (Reproduced Verbatim)

| Checkpoint | EN-20 (P13 spec) | EN-20 (P14 strict re-score) | INLOOP-20 | Eval-210 (P13) | 36-Turn v1 | EN / HI Test PPL |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `part9_best` (`1445d195`) | 3/20 (15.0%) | *(GPU pending)* | 0/20 | 28/151 (18.5%) | — | 11.53 / 50.35 |
| `part11_best` (`4af45392`) | 6/20 (30.0%) | *(GPU pending)* | 4/20 | 38/151 (25.2%) | — | 11.66 / 42.24 |
| `part12_sft_best` (`d009e7dc`) | 4/20 (20.0%) | *(GPU pending)* | 0/20 | 24/151 (15.9%) | — | 11.53 / 50.33 |
| `part12_dpo` (`d6f345a3`) | 3/20 (15.0%) | *(GPU pending)* | 2/20 | — | — | 11.54 / 50.08 |
| `part13_sft_best` (`6e20f428`) | 10/20 (50.0%) | *(GPU pending)* | 7/20 (35.0%) | 64/151 (42.4%) | — | 11.89 / 48.36 |
| `part13_dpo` (`6c9af2a2`) | **11/20 (55.0%)** | **5/20 (25.0%)** | 5/20 (25.0%) | 68/151 (45.0%) | **5/36 (13.9%)** | 11.92 / 48.05 |

## 2. Root-Cause Matrix

| ID | Root Cause | Direct Forensic Evidence | Part 14 Fix | Layer |
| --- | --- | --- | --- | --- |
| RC1 | **332-token tail window drop** | `block_size(512) - max_new_tokens(180) = 332`; by `st_10` (`ptok=311, drop=2`), `st_03` (`Kabir/Jaipur/Kiwi/iced lemon tea`) vanished; by `st_36`, `drop=54`. | `StructuredSessionMemory` (user-only provenance, correction-aware, entity-separated) | Application (`memory`, benchmarked separately!) |
| RC2 | **Induction-head stale-turn poisoning** | Happened even at `drop=0`! `Bruno/Mango` T03 repeated `"Your dog's name is Bruno."`; `36-turn v1` had **`stale_repeats=18`** (`"Ca"` 3× at `drop=0`, `"Kabir's name in Jaipur."` 7×, `"Mumbai's phone number is Google."` 6×, `"Baata hai."` 4×, `"Good luck!"` 3×). | `ConversationEngineV14._filter_stale_history()` skips repeated short assistant turns in model prompt context + 2× human multi-turn upsampling | Application + Training Data |
| RC3 | **CPT regression & 25% replay bug** | FineWeb-Edu CPT (150 steps) worsened **both** `val_en` (`2.4194→2.4265`) and `val_hi` (`3.9164→3.9453`), yet accepted due to loose `+0.15` EN-only slack. Hardcoded `g == ga_c - 1` ran 25% replay instead of 20%. | `RUN_CPT_ABLATION=False` default; stochastic exact `replay_frac` + rollback unless `post_en < pre_en AND post_hi <= pre_hi`. | Training |
| RC4 | **SFT overfitting & spam repetition** | `stage1` train loss `2.269→1.598` while `val_en` rose `2.419→2.448`; `stage2` train loss `1.607→1.087` while `val_en` rose `2.448→2.460`. `skills_pack_v2` had **25× `"Got it."` + 25× `"Okay, added those."`** × `3` reps × `3` epochs = **225 identical 2-word updates**. `teacher_sft` (`223→217`) lacked fact checking & drop log. | Approved-only defaults (`INCLUDE_PENDING_SKILLS_PACK=False`, `INCLUDE_UNVERIFIED_TEACHER_SFT=False`), `LOW_ENTROPY_SPAM_RE`, gentle LR `1.5e-5` / `1.2` epochs, per-row `DROP_LOG`. | Training Data |
| RC5 | **Short-reply DPO degradation** | `98`-pair DPO (`avg chosen = 9.7w`, `wins 48→76/98`) raised `val_en` (`2.447→2.451`), cut `INLOOP-20` (`7→5/20`), and triggered `36-turn` collapse (`5/36`). | `RUN_EXPERIMENTAL_DPO=False` default until verified preference pairs exist. | Alignment |
| RC6 | **Evaluator contradiction & false passes** | P13 printed `Hallucination Rate: 3/151 (2.0%)` (failures) vs `hallucination_rate: 16/30 (53.3%)` (passes). P13 EN-20 passed **6 defective DPO answers** (`"Peanut, Pistachio, Cotton"`, `"Sleeping outside..."`, `"live radio"`, `"live food"`, `"job interview is like a chatbot"`, `"don't know your current day"`). | `part14_evaluation.py` splits failure vs pass metrics, adds `COMMON_FRUITS` & strict false-positive checks, enforces critical release gates (`corrections=2/2`, `total>=27/36`). | Evaluation |

## 3. Research Evidence Used (Verified IDs from `reports/part13_research_sources.json`)

- **Multi-turn collapse:** Laban et al., *LLMs Get Lost In Multi-Turn Conversation* (`arXiv:2505.06120`) — premature wrong answers anchor later turns, matching RC2 directly.
- **Hallucination / abstention:** Kalai & Vempala (`arXiv:2311.14648`) and Zhang et al., *R-Tuning* (`arXiv:2311.09677`).
- **DPO collapse & length bias:** Pal et al., *DPOP* (`arXiv:2402.13228`), Meng et al., *SimPO* (`arXiv:2405.14734`), Tulu 3 (`arXiv:2411.15124`).
- **Deterministic programmatic checks:** Zhou et al., *IFEval* (`arXiv:2311.07911`).
- **Small-model data dependence:** *SmolLM2* (`arXiv:2502.02737`), *Chinchilla* (`arXiv:2203.15556`) — explains why ~80.9M Bhondu cannot memorize arbitrary trivia from ~0.7M SFT tokens alone, justifying an explicit **separately-measured** local FTS5 reference KB (`memory_rag` mode).
- **Clean components confirmed:** `BhonduLLM` KV-cache (`6.676e-06` max logit diff), FP32-internal `RMSNorm`, `allow_special_tokens=False` injection guard, `6/6` exact tokenizer round-trips, `weights_only=True` serialization.
