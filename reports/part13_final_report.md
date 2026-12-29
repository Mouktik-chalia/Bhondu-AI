# Bhondu AI — Part 13 Final Engineering Report (Pre-Kaggle Build)

**Date:** `2026-12-27`  
**Main Notebook:** [bhondu_v1_part13_kaggle.ipynb](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/notebooks/bhondu_v1_part13_kaggle.ipynb) (`1` md + `18` code cells, `841,471` B — **Cell 18 is the permanent 36-turn Real Conversation Stress Test v1.0, with NOTHING after it!**)

> [!IMPORTANT]
> **Honesty & Execution Status:** PyTorch/CUDA are **not** installed on this Windows host. Zero optimizer steps ran locally, and **no Part 13 training loss, checkpoint accuracy, or conversational improvement is claimed prior to Kaggle T4 execution.**

## 1. Key Findings That Reshaped Part 13
1. **Part 12 `best.pt` (`d009e7dc`) was literally Step `1/409` (`lr=6.25e-7`)** — `516/517` optimizer steps were discarded because checkpoint selection used old `part8` val loss!
2. **Strict Re-Scoring of Executed Part 12 `EN-20` Replies** (fixing false positives like `"Los Angeles, France"`, `"Say goodbye to the sun"`, `"all my phone numbers"`, `"I don't have the ability to"`):
   - `parent_part9_80m`: **`4/20 (20.0%)`** *(Part 12 reported `6/20`)* | `cliches=6` | `hallucinations=7`
   - `part11_best`: **`5/20 (25.0%)`** | `cliches=6` | `hallucinations=6`
   - `part12_sft_best`: **`4/20 (20.0%)`** *(Part 12 reported `8/20`!)* | `cliches=4` | `hallucinations=9`
   - `part12_dpo_candidate`: **`5/20 (25.0%)`** *(Part 12 reported `7/20`!)* | `cliches=4` | `hallucinations=9`
3. **Production Tokenizer Fertility Asymmetry (`tokenizer_8k.json`):** EN casual `1.18 tok/w`, EN factual `1.35 tok/w` (`9/14` test words in vocab) vs Roman Hinglish **`2.27–2.81 tok/w`** (`1/14` test words in vocab!). Preserved for compatibility; logged `16K` bilingual tokenizer for V2.
4. **Deployed `bhondu-hf-space/app.py` Was Single-Turn Stateless** (completely discarded `history`!), plus lacked special-token prompt-injection blocking and FP32-internal `RMSNorm`. All three fixed with backups saved.

## 2. Deliverables Produced (All Verified Locally)
- **Notebook:** [bhondu_v1_part13_kaggle.ipynb](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/notebooks/bhondu_v1_part13_kaggle.ipynb) (`18` code cells, `0` undefined cross-cell names)
- **Scripts:** [build_part13_notebook.py](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/scripts/build_part13_notebook.py), [build_part13_data.py](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/scripts/build_part13_data.py), [bhondu_conversation.py](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/scripts/bhondu_conversation.py), [part13_evaluation.py](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/scripts/part13_evaluation.py), [validate_part13.py](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/scripts/validate_part13.py)
- **Data & Reusable Protocol:** [part13_skills_pack_v2.jsonl](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/data/part13/part13_skills_pack_v2.jsonl) (`639` zero-leakage rows), [part13_dpo_pairs_v2.jsonl](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/data/part13/part13_dpo_pairs_v2.jsonl) (`98` pairs), [part13_dataset_manifest_v2.json](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/data/part13/part13_dataset_manifest_v2.json), [part13_rights_audit.json](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/data/part13/part13_rights_audit.json), [bhondu_real_chat_stress_test_v1.json](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/data/part13/bhondu_real_chat_stress_test_v1.json) (`36` turns, immutable v1.0.0)
- **Reports (all 7 research/engineering deliverables):**
  1. [part13_deep_research_report.md](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/reports/part13_deep_research_report.md)
  2. [part13_research_sources.json](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/reports/part13_research_sources.json)
  3. [part13_root_cause_matrix.json](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/reports/part13_root_cause_matrix.json)
  4. [part13_research_to_implementation_map.md](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/reports/part13_research_to_implementation_map.md)
  5. [part13_confirmed_bugs_and_repairs.md](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/reports/part13_confirmed_bugs_and_repairs.md)
  6. [part13_experimental_improvements.md](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/reports/part13_experimental_improvements.md)
  7. [part13_research_validation_results.json](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/reports/part13_research_validation_results.json) (`PASS=36 | FAIL=0`, local pure-Python checks only)
- **Repaired Existing Files (backups in `backups/pre_part13_repair/`):** `src/bhondu_ai/training/trainer.py`, `src/bhondu_ai/model/transformer.py`, `src/bhondu_ai/evaluation/evaluator.py`, `src/bhondu_ai/generation/generator.py`, `bhondu-hf-space/app.py`.

## 3. Running on Kaggle T4
1. Upload [bhondu_v1_part13_kaggle.ipynb](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/notebooks/bhondu_v1_part13_kaggle.ipynb) → attach `bhondu-33m-backup` + `part-8` (+ optional Part 9 / 11 / 12 checkpoints).
2. Enable **GPU T4**, **Internet ON**, and Kaggle Secret **`HF_TOKEN`**.
3. Run All — Cells 1–17 audit, repair-verify, run Stage 0 CPT (auto-rollback), 2-stage SFT (post-warmup `INLOOP-20` + PPL selection), experimental DPO, comparisons, Bruno/mango + 10-turn diagnostics, `EN-20` + `Eval-210` regression report, and backup.
4. **Cell 18 (final cell):** Executes the permanent **36-turn Real Conversation Stress Test v1.0** (saving stamped raw transcript JSON+TXT) and lets you toggle `START_INTERACTIVE_CHAT = True` to chat with Bhondu live!
