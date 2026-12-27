# Part 7.1 — CleanComedy Practical Integration & Import Status Report

- **Generated:** `2026-12-26T15:00:20.874863+00:00` | **Training started:** `NO` | **725 existing approved preserved:** `YES`
- **CleanComedy filtered records re-examined:** `24,848`
- **Legally eligible for commercial ML training:** **`0`** *(arXiv:2412.09203 sources = `short-jokes-dataset`, `Pun of the Day`, Reddit; `croissant-cleancomedy.json` lacks per-record rights/source metadata)*
- **Actually imported into approved training data:** **`0`** *(verified by live dry-run of `part7_1_rights_import_pipeline.py`)*
- **Remaining pending (`PENDING_RIGHTS_REVIEW`):** `24,848` CleanComedy standalone + `90` first-party `synthetic_generated` Part 7 seeds
- **Rejected from raw `44,480` EN CSV:** `19,632`
- **Approved total after import:** **`725` / `9950`** (`9225` deficit; `15/15` categories short)

## Legitimate Practical Value Built (Zero Copyrighted Joke Copying)
1. **Aggregate Humour Taxonomy** (`cleancomedy_humour_taxonomy.json`): `53.5%` Q&A setup-punchline format (`9.62w` setup vs `5.14w` punchline), CleanComedy mean `16.57w` vs `phase42` `18.11w`, top anti-pattern bigram `'what do'` (`10.7%`), and complete 15-category gap analysis.
2. **60 Original Eval Prompts** (`part7_1_humour_eval_prompts_original.json`): **`0` exact & `0` 5-gram overlap** against all `44,480` CleanComedy rows, `725` `phase42_approved`, `90` Part 7 seeds, and `150` existing Part 7 eval prompts.
3. **Rights-Cleared Import Pipeline** (`scripts/part7_1_rights_import_pipeline.py`): source manifest gate, 19-field provenance, `direct_conversational_sft`-only check, human reviewer check, Devanagari/sensitive/URL guards, exact + near-dup dedup vs `725` `phase42_approved`, unit-tested.
4. **Offline 1-Click HTML Review App** (`tools/part7_review_app.html`): load `part7_dataset_manifest.json` → review/edit/approve → export Kaggle-ready `approved_part7_batch1.jsonl`.
5. **Alternative Public-Domain Candidate** (`alternative_commercially_usable_sources.json`): `yoonholee/humor-greats-public-domain` (`cc0-1.0`, pre-1929 Gutenberg — `1,525` Bierce/Wilde/Twain entries; auxiliary English wit only, NOT Hinglish banter; Reddit-based `shuttie/dadjokes` & `Fraser/short-jokes` rejected).

## Remaining Blockers
- CleanComedy upstream third-party sources lack commercial ML rights clearance (0/24,848 eligible).
- All 15 Part 7 categories remain short of target (725 / 9,950 APPROVED; 9,225 deficit; 10 categories at 0).
- 90 original first-party synthetic_generated Part 7 seeds await human review & approval (load part7_dataset_manifest.json in tools/part7_review_app.html).
- Kaggle local .pt parent verification pending (Cell 5 SHA-256 + Cell 7 multi-seed).
