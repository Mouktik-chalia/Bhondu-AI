# Bhondu AI — Part 15 Final Engineering Report (Local Repairs Complete; GPU Execution Ready)

**Environment Note:** This local Windows machine runs Python 3.11.9 without `torch`/CUDA. All code audits, root-cause fixes, data audits, evaluator fixes, notebook generation, AST checks, and **31/31 local CPU regression tests** (`PASS=31 | FAIL=0`) are complete and verified. All GPU training/evaluation stages (`Cell 5`–`Cell 11`) are `NOT RUN` locally and ready to execute end-to-end on Kaggle T4 inside [bhondu_v1_part15_kaggle.ipynb](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/notebooks/bhondu_v1_part15_kaggle.ipynb). Zero GPU numbers are fabricated.

---

## Deliverables Created (Zero Part 4–14 Files Overwritten)

- **Preserved Existing Audit:** [part14_execution_audit_for_part15.md](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/reports/part14_execution_audit_for_part15.md)
- **Audit Integration Matrix:** [part15_audit_integration_matrix.md](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/reports/part15_audit_integration_matrix.md)
- **Repaired Engine (EOS parity + stale-filter fact preservation + guard isolation + full diagnostic trace):** [bhondu_memory_v15.py](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/scripts/bhondu_memory_v15.py)
- **Strict RAG Wrapper (`is_available=False` when 0 verified docs):** [bhondu_local_rag_v15.py](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/scripts/bhondu_local_rag_v15.py)
- **Strict Evaluator (rejects real Part 14 false passes; splits `neural_abstention_passes` vs `guard_blocked_abstentions`):** [part15_evaluation.py](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/scripts/part15_evaluation.py)
- **Notebook Builder:** [build_part15_notebook.py](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/scripts/build_part15_notebook.py)
- **Executable Kaggle Notebook (12 cells, AST-valid, ends at Stress Test + Live Chat):** [bhondu_v1_part15_kaggle.ipynb](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/notebooks/bhondu_v1_part15_kaggle.ipynb)
- **Local Validator & Results:** [validate_part15.py](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/scripts/validate_part15.py) → [part15_local_validation.json](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/reports/part15_local_validation.json) (**`PASS=31 | FAIL=0`**)

---

## Answers to the 22 Final Questions

1. **Where was the original Part 15 audit located?**  
   [part14_execution_audit_for_part15.md](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/reports/part14_execution_audit_for_part15.md) (preserved untouched). Also inspected `part14_root_cause_report.md`, `part14_dataset_quality_report.md`, `part14_final_report.md`, and executed `bhondu-ai_(4).ipynb`.
2. **What were its most important findings?**  
   Silent fallback to `part11_best`, stripping all behavioral data simultaneously, noisy step-40 `best_skills.pt` selection, incomplete `"I'm sorry"` cliché filter, `RAG loaded=0` (`92/92` pending), `abstention_guard` history contamination, regex false positives in stress tests, and multi-turn repetition collapse (`stale_repeats=15–21/36`).
3. **Which findings were confirmed, contradicted, or already fixed?**  
   All 13 Part 14 issues re-verified **`CONFIRMED`** (plus **new critical smoking-gun bug A1**: missing `<|eos|>` after prior assistant turns in inference `_encode_turn`!). QASC `answerKey` handling, KV-cache parity (`4.768e-06`), tokenizer round-trips (`6/6`), and strict OFF defaults (`CPT`, `DPO`, `pending_skills`, `unverified_teacher`) were **`ALREADY_FIXED`**. Zero findings were contradicted.
4. **How did you integrate it with this master plan?**  
   Created [part15_audit_integration_matrix.md](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/reports/part15_audit_integration_matrix.md) linking every finding to evidence, classification, required fix, code location, and regression test.
5. **What did Part 14's actual logs reveal?**  
   `part14_best_skills` (step 40) worsened both val losses (`en 2.4265→2.4505`, `hi 3.7227→3.7632`), scored `42/151` (`EVAL-210`) and `22/80` (`DIAG-110`), had `cliche=31` (`i'm sorry` 24×), and `early_stop` halted at `240/287`. Cell 12 rightly rejected Part 14 and ran Cell 14 on `part13_sft_best` (`6e20f428df4acaab`).
6. **What exactly caused the raw model's conversational failures?**  
   Confirmed code defects + capacity/data limits: (a) **Missing `<|eos|>`** between prior assistant turns and next user turn during inference, (b) **`_filter_stale_history` deleting user intro turn `st_03`** when its reply duplicated `st_01`, (c) **`abstention_guard` polluting `self.history`** on subsequent math/travel turns, (d) multi-turn training shortage (`0` Hinglish and only `12` EN rows with ≥6 msgs), and (e) 80.9M capacity/SFT-only trivia ceiling.
7. **What exactly caused the Part 14 training regression?**  
   Silent fallback from `part9_best` → `part11_best`, stripping all behavioral data without replacement, noisy stochastic `INLOOP-20` selecting step 40 over step 240, and incomplete `"I'm sorry"` cliché filtering (`41/3,300` rows in `data/part8/unified_train.jsonl`).
8. **Did the controlled overfit test pass?**  
   `NOT RUN` locally (no `torch`/GPU). Implemented in `bhondu_v1_part15_kaggle.ipynb` **Cell 6** as a hard gate that runs **before** full SFT.
9. **Were prompt construction, history, masking, and target alignment correct?**  
   **NO in Part 14** — `_encode_turn` omitted `<|eos|>` after prior assistant turns (fixed in `bhondu_memory_v15.py` and verified by `eos_after_prior_assistant_flag` + `eos_id_present_in_prompt_ids` + Cell 4 exact prefix assert!). Training-side masking (`PAD=-100`, assistant-only + EOS) and KV-cache (`4.768e-06`) were clean.
10. **What data-quality issues were repaired?**  
    - Reconciled **`583 → 576`** Hinglish: exact `7` rows (`hg_v3_multi_turn_052, 066, 074, 077, 083, 087, 089`) dropped only because 1-word backchannel **`"Haan."`** matched `val`/`test` in `user_set` → fixed with `substantive_user_set()` (`>=2` words).
    - Verified exact **3 near-duplicate pairs (`Jaccard >= 0.75`)** across splits and blocked them in Cell 7.
    - Expanded `BAD_ASST_RE` to catch bare `"I'm sorry"` apology loops (`41/3,300` rows in `part8` train).
    - Added unit test verifying QASC `answerKey` alignment.
11. **What is the actual effective English/Roman Hinglish training distribution?**  
    Part 14 raw supervised tokens: `en_human=365,332 (55.2%)`, `en_multiturn=265,573 (40.1%)`, `hi_retention=23,236 (3.5%)`, `en_rag_grounded=7,868 (1.2%)`. Exact Part 15 **effective post-upsample** token distribution is computed and logged in Cell 7 (`NOT RUN` locally because live HF `aya`/`qasc`/`csqa` fetch runs on Kaggle).
12. **Was Part 13 SFT a better starting checkpoint than Part 11?**  
    On Part 14's strict baselines: **YES** (`part13_sft_best` `EN-20=8/20`, `INLOOP=7/20`, `EVAL-210=64/151`, `DIAG-110=41/80`, `cliche=0` vs `part11_best` `EN-20=6/20`, `INLOOP=4/20`, `abst=0/3`). Controlled Part 15 Branch B (`part13_sft_best`) vs Branch C (`part11_best`) training comparison is `NOT RUN` locally (ready in Cell 8).
13. **Did Part 15 SFT improve the model?**  
    `NOT RUN` locally (ready in Cell 8 on Kaggle T4).
14. **Did the model improve on the strict EVAL-210 comparison?**  
    `NOT RUN` locally (ready in Cell 9 on Kaggle T4).
15. **What are its factual QA, abstention, and instruction-following results?**  
    `NOT RUN` locally (ready in Cell 9 & Cell 11).
16. **What is its raw 36-turn score?**  
    `NOT RUN` locally. Historical Part 14 baseline (`part13_sft_best`, pre-fix): `v1=4/36`, `v2=9/36`, `v3=5/36`.
17. **What are the memory-assisted results?**  
    `NOT RUN` locally. Historical Part 14 baseline (`part13_sft_best`, pre-fix, inflated by `abstention_guard` & regex FPs): `v1=14/36`, `v2=15/36`, `v3=11/36`.
18. **Was RAG actually available and useful?**  
    **NO** — `92/92` KB docs are `pending_human_fact_check` with `reviewer=None`. `LocalFactRetrieverV15.is_available` is **`False`**, so Cell 11 explicitly skips mislabeling `memory` as `memory_rag`.
19. **Did the selected model meet the release gate?**  
    `NOT RUN` locally (Part 14 baseline: **`FAILED`**).
20. **Which bugs remain?**  
    - Human review still pending on all `92` KB docs (RAG unavailable) and `59`/`30` `PENDING_HUMAN_REVIEW` scenarios in `EVAL-210`/`DIAG-110`.
    - Need first-party multi-turn (`>=6` msg) Roman Hinglish dialogues (currently `0` in `part8`).
    - GPU verification of the `<|eos|>` parity fix, Phase 2 overfit proof, and Branch B vs Branch C controlled SFT.
21. **What are the exact notebook, checkpoint, manifest, and transcript paths?**  
    - Notebook: `C:\Users\Mouktik\Desktop\LLM\bhondu-ai\notebooks\bhondu_v1_part15_kaggle.ipynb`
    - Integration Matrix: `C:\Users\Mouktik\Desktop\LLM\bhondu-ai\reports\part15_audit_integration_matrix.md`
    - Local Validation: `C:\Users\Mouktik\Desktop\LLM\bhondu-ai\reports\part15_local_validation.json`
    - Baseline Manifests: `data/part14/part14_checkpoint_manifest_baseline.json`, `data/part14/part14_dataset_manifest.json`
    - Part 15 Kaggle checkpoints/transcripts: created at runtime under `/kaggle/working/bhondu-v1-part15/` and backed up to private HF `mouktik6782/Bhondu-AI/<RUN_ID>/`.
22. **What are the exact checkpoint and tokenizer SHA-256 hashes?**  
    - Tokenizer (`tokenizer_8k.json`): `5201306d0eb08075c17a795e69082ce9c2c60eed49315b4b817b63ca59b282c0`
    - `part13_sft_best` prefix: `6e20f428df4acaab`
    - `part11_best` prefix: `4af45392cd97`
    - `part13_dpo`: `6c9af2a238abcefd17d17bbb42b1e083beacd148dbd71e69bada02739f9d8337`
    - `part9_best` prefix: `1445d19530ef6620`
    - Part 15 trained checkpoints: `NOT RUN` locally (computed atomically in Cell 8 & Cell 10 on Kaggle).
