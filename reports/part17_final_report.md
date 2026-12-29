# Bhondu AI — Part 17 Final Report (English-Only Training + Forensic Profanity Audit)

**Environment Note:** This local Windows machine has no `torch`/CUDA. All code audits, forensic profanity scans (`135` files), dataset construction, approval enforcement, notebook generation, AST checks, and data assertions are **complete and verified locally**. GPU training & evaluation inside [bhondu_v1_part17_kaggle.ipynb](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/notebooks/bhondu_v1_part17_kaggle.ipynb) are **`NOT RUN`** locally and ready to run on Kaggle T4. Zero GPU results are fabricated.

---

## Deliverables Created

- **Notebook (`11` cells, `4.74 MB`, self-contained EN-only approved data, AST PASS):** [bhondu_v1_part17_kaggle.ipynb](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/notebooks/bhondu_v1_part17_kaggle.ipynb)
- **Profanity Audit (JSON / CSV / MD):** [part17_profanity_audit.json](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/reports/part17_profanity_audit.json) | [part17_profanity_audit.csv](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/reports/part17_profanity_audit.csv) | [part17_profanity_summary.md](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/reports/part17_profanity_summary.md)
- **Audit & Builder Scripts:** [audit_part17_profanity.py](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/scripts/audit_part17_profanity.py) | [build_part17_data.py](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/scripts/build_part17_data.py) | [build_part17_notebook.py](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/scripts/build_part17_notebook.py)
- **English-Only Approved Dataset & Manifest:** [part17_en_approved_train.jsonl](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/data/part17/part17_en_approved_train.jsonl) (`2,226`), [part17_en_approved_val.jsonl](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/data/part17/part17_en_approved_val.jsonl) (`340`), [part17_en_approved_test.jsonl](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/data/part17/part17_en_approved_test.jsonl) (`349`), [part17_en_dataset_manifest.json](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/data/part17/part17_en_dataset_manifest.json)
- **Strict English Raw Eval Packs:** [part17_en_eval_pack.json](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/data/part17/part17_en_eval_pack.json) (`19` scenarios incl. frustrated/profane user handling + 5/10/20-turn) | [part17_en_unseen_pack.json](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/data/part17/part17_en_unseen_pack.json) (`10` held-out unseen English scenarios)

---

## Answers to the 13 Required Report Items

1. **Which Part 13 DPO checkpoint was located and its full SHA-256?**  
   Not stored locally on the RDP disk (`checkpoints/` empty); verified in `data/part14/part14_checkpoint_manifest_baseline.json` and executed Parts 14/15/16 HF pulls as `mouktik6782/Bhondu-AI/bhondu_v1_part13_20261227_105353/dpo_candidate.pt` (`340,446,576` B).  
   **Full SHA-256:** `6c9af2a238abcefd17d17bbb42b1e083beacd148dbd71e69bada02739f9d8337` (asserted in Cell 3!).
2. **What exact Part 13 code and training choices were reused, and why?**  
   Reused `BhonduLLM` (`80,898,560` params, FP32-internal `RMSNorm`, tied embeddings, RoPE, SwiGLU, GQA), `tokenizer_8k.json` (`5201306d...`), KV-cache check, grouped AdamW, atomic `weights_only=True` checkpoints, and locked `BASELINE_DECODING`. Also inspected Part 13 Cell 12 DPO (`length-normalized mean log-prob DPO + Smaug DPOP hinge λ=0.05 + RPO NLL anchor 0.15, β=0.15, lr=1e-6, grad_clip=0.5`) — explaining why `part13_dpo` achieved `71/151`, `hall210=2`, `abst210=15/17` without collapse.
3. **Where was profanity found across Part 1–16?**  
   Scanned **`135` files** (`3,166` hits incl. mild contextual `damn`/`hell`/`crap`):
   - **Primary root source (`800+` real racial slurs + strong profanity):** Older **Project Gutenberg historical novels** inside `data/processed/bilingual_staging/` and `bilingual_balanced_staging_v3/v4/v5/` — specifically `pg76_adventures_of_huckleberry_finn.txt` (**105 chunks** with `nigger`/`niggers`), `pg219_heart_of_darkness.txt` (8), `pg23_narrative_of_the_life_of_frederick_douglass.txt` (7), `pg74_the_adventures_of_tom_sawyer.txt` (6), `pg730_oliver_twist.txt` (1), plus `bitch`/`bastard`/`slut`/`prick`/`jackass`.
   - **Confirmed slur inside SFT training targets (`part8`/`part9`/`part10` `unified_train.jsonl`):** **`OpenAssistant_oasst1_f6908eb8-1a29-49`** (`assistant`: `"...this is retarded fr. No cap ong."`).
   - **Pending/rejected files (NOT used in Part 17):** `part9/pending_review/part9_hinglish_personality_batch1.jsonl` (`p9_cand_0062`: `"bakchodi"`), `conditional_dolly15k_pending_sharealike.jsonl` (`dolly15k_09258`: `"Bucky F*cking Dent"`).
   - **False positives verified & separated:** `"Moby Dick"`, `"Philip K. Dick"`, `"Niki Lauda"`, `"Pierre Randi"`, `"Lund University"`, Python `random.randint()`.
   - **Part 13/14/16 datasets & executed notebook outputs `(4)/(5)/(6)`:** **`0`** strong profanity/slurs found!
4. **Did it come from training targets, user prompts, teacher outputs, or model generations?**  
   Primarily from **pretraining/staging text pools** (Gutenberg historical novels in `bilingual_staging`), **1 real slur in an SFT `assistant` target** (`OpenAssistant_oasst1_f6908eb8-1a29-49`), and **1 Hinglish slang hit in `pending_review`**. **`0`** strong profanity/slurs were found in executed notebook outputs or Part 13–16 datasets.
5. **How many English records were retained and how many Hinglish/mixed-language records were excluded?**  
   - **Retained (`rights_status == APPROVED`, English-only):** `train=2,226` (`oasst2=1,874`, `oasst1=226`, `bhondu_part10_user_batch_qa=83`, `bhondu_part11_clean_user_batch_qa=13`, `bhondu_part11_anchors=30`), `val=340`, `test=349`.
   - **Excluded for language:** `815` (`lang_tag != en`), `725` (`local_phase42_approved_hinglish`), `2` (`hinglish_markers` after removing English homograph false positives).
6. **Which data was rejected because of provenance, approval, quality, or duplication?**  
   `part16_pilot_conversations_draft.jsonl` (`61/61` `pending_owner_review`), `part13_skills_pack_v2.jsonl` (`639` pending owner review), `part13_dpo_pairs_v2.jsonl` (`98`, no record approval + 6 Hinglish pairs), `part12_anchors_en.jsonl` (`138`, not `APPROVED`), `shirshatzman/flirtflip-dataset` (`288`, quarantined synthetic), `too_verbose_oasst` (`559`), `duplicate_in_split` (`82`), `cliche_or_bare_sorry` (`38`), `exact_overlap_or_leak` (`31`), `near_dup_075` (`8`), `profanity_or_slur_in_assistant_target` (`1`: `OpenAssistant_oasst1_f6908eb8-1a29-49`).
7. **Which Part 17 training method and settings were actually used?**  
   Controlled **English-only SFT** from immutable `part13_dpo` (DPO & CPT **OFF** — no reviewed English-only preference pairs exist yet). `lr=8.0e-6`, `1.0` epoch, `micro_bs=4`, `grad_accum=8` (`eff_bs=32`), `weight_decay=0.01`, `warmup_frac=0.10`, `multiturn_upsample=2`, `honesty_anchor_upsample=2`, `eval_every_steps=25`, `early_stop_patience=4`, greedy `INLOOP-20`, `max_val_en_regression_factor=1.03`.
8. **Actual training results:** `NOT RUN` locally (ready in Cell 7 on Kaggle T4).
9. **Part 13 DPO vs Part 17 evaluation results:** `NOT RUN` locally (ready in Cell 8 on Kaggle T4). Historical verified Part 15 baseline: `part13_dpo` `71/151`, `DIAG-110=40/80`, `hall210=2`, `abst210=15/17`; `part13_sft_best` `70/151`, `DIAG-110=40/80`, `hall210=6`, `abst210=11/17`.
10. **Raw 5-, 10-, 20-, and 36-turn conversation results:** `NOT RUN` locally (ready in Cell 8 `P17_EVAL` / `P17_UNSEEN` + Cell 10 `v1`/`v2` raw full & English-only subset).
11. **Individual important failures & causes:** Historical Part 13–16 failures traced to (a) Gutenberg pretraining slur contamination + `OpenAssistant_oasst1_f6908eb8-1a29-49`, (b) small `part8` multi-turn depth (`12` rows ≥6 msgs), (c) missing `<|eos|>` (fixed in Part 15), and (d) lack of approved English-only capability/honesty/clarification pairs (`part16` pilot still `pending_owner_review`).
12. **Did Part 17 genuinely improve English conversational intelligence?** `NOT RUN` locally — requires Kaggle T4 execution of [bhondu_v1_part17_kaggle.ipynb](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/notebooks/bhondu_v1_part17_kaggle.ipynb).
13. **Which checkpoint is objectively best after the comparison?** Currently **`part13_dpo`** (`6c9af2a238abcefd17d17bbb42b1e083beacd148dbd71e69bada02739f9d8337`) remains the best verified checkpoint until Part 17 finishes on Kaggle T4 and beats it without broad regression.
