# Phase 38 — Approval and Quarantine Policy

**Date:** 2026-12-24  
**Enforced by:** `scripts/validate_approval_status.py`

## 1. Canonical Statuses

| Status | Meaning | Eligible for Commercial Training? |
| --- | --- | :---: |
| `PENDING_HUMAN_REVIEW` | Awaiting human quality/authenticity review | **NO** |
| `PENDING_LEGAL_REVIEW` | Awaiting copyright/edition/source legal review | **NO** |
| `APPROVED_FOR_COMMERCIAL_TRAINING` | Explicitly approved with complete audit fields | **YES** (only when validation passes) |
| `REJECTED` | Explicitly rejected by a reviewer | **NO** |

## 2. Mandatory Audit Fields for Approval

A record claiming `APPROVED_FOR_COMMERCIAL_TRAINING` is **blocked** unless ALL of the following are present and valid:
1. Non-empty `reviewer_id`
2. Valid ISO `decision_date` (`YYYY-MM-DD`)
3. Non-empty `decision_reason`
4. For Hinglish: `review_decision == "ACCEPT"`
5. For Gutenberg books: `indian_copyright_review == "APPROVED"`, `edition_specific_rights == "APPROVED"`, and `final_legal_decision == "APPROVED"`

## 3. Non-Negotiable Rules

- Approval can **never** occur through default values or automated quality scores.
- Original source datasets (`data/audits/hinglish/phase33/accepted_records.jsonl`, `data/raw/gutenberg/`, `data/processed/gutenberg/`) are never overwritten.
- Pending, rejected, or incomplete records are automatically quarantined by `filter_approved_for_ingestion()`.
