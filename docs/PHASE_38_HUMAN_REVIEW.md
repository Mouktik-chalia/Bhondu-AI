# Phase 38 — Human Data Review Workflow

**Date:** 2026-12-24  
**Scripts:**
- `scripts/create_human_review.py` — generates editable JSONL + CSV review ledgers without modifying source datasets.
- `scripts/validate_approval_status.py` — enforces strict approval gates and blocks incomplete/pending/rejected records.
- `scripts/export_review_report.py` — generates auditable review progress and approved word counts.

## 1. Review Ledgers Generated (`data/reviews/phase38/`)

| Ledger | Records | Default Status | Files |
| --- | ---: | --- | --- |
| Hinglish human review | **999** | `PENDING_HUMAN_REVIEW` (`NEEDS_REVIEW`) | `hinglish_review_ledger.jsonl`, `.csv` |
| Gutenberg legal review | **23 books** | `PENDING_LEGAL_REVIEW` | `gutenberg_legal_review_ledger.jsonl`, `.csv` |
| Progress report | — | `total_approved_word_count = 0` | `review_progress_report.json` |

## 2. How to Review Locally

1. Open `data/reviews/phase38/hinglish_review_ledger.csv` (or `.jsonl`) in Excel / VS Code / any editor.
2. For each row you review, fill in:
   - `review_decision`: `ACCEPT`, `REJECT`, `NEEDS_EDIT`, or `NEEDS_REVIEW`
   - `approval_status`: `APPROVED_FOR_COMMERCIAL_TRAINING` (only if accepted) or `REJECTED`
   - Quality fields: `naturalness_score`, `grammatical_quality_score`, `conversational_usefulness_score`, `repetition_flag`, `language_authenticity_score`
   - Audit fields (**required** for approval): `reviewer_id`, `decision_date` (`YYYY-MM-DD`), `decision_reason`
3. For Gutenberg books, open `data/reviews/phase38/gutenberg_legal_review_ledger.csv` and record:
   - `indian_copyright_review`, `edition_specific_rights`, `final_legal_decision` (all `APPROVED` for approval)
   - `reviewer_id`, `decision_date` (`YYYY-MM-DD`), `decision_reason`
4. Validate and regenerate the report:
```powershell
python scripts/validate_approval_status.py
python scripts/export_review_report.py
```
