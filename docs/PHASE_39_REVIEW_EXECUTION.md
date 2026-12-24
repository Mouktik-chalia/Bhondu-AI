# Phase 39 — Practical Human Review Execution Guide

**Date:** 2026-12-24  
**Scripts:**
- `scripts/review_hinglish_batch.py` — filtering, search, pagination, objective pre-checks, and resumable interactive review with append-only immutable logging.
- `scripts/create_gutenberg_evidence_packets.py` — generates one JSON + one Markdown legal evidence packet per Gutenberg book (all 23 created).
- `scripts/validate_phase39_reviews.py` — checks decision completeness, duplicate prevention, and computes approved word counts.

## 1. Current Review Status (Honest Snapshot)

- **Actual human decisions completed:** **`0`**
- **Hinglish review (`999` ledger rows):** `approved=0`, `rejected=0`, `needs_revision=0`, **`pending=999`**
- **Gutenberg legal review (`23` evidence packets):** `approved=0`, **`pending=23`**
- **Total approved word count:** **`0`**

## 2. How to Review Hinglish Records

Browse a page (read-only):
```powershell
python scripts/review_hinglish_batch.py --category casual_daily --page 1 --page-size 10
```

Search by keyword:
```powershell
python scripts/review_hinglish_batch.py --search "python" --page 1 --page-size 10
```

Interactive review (logs explicit human decisions to `data/reviews/phase39/hinglish_decisions_log.jsonl`):
```powershell
python scripts/review_hinglish_batch.py --category casual_daily --page 1 --page-size 10 --interactive --reviewer-id your_name
```

Validate decisions and export progress report:
```powershell
python scripts/validate_phase39_reviews.py
```

## 3. Gutenberg Legal Evidence Packets

All **23** per-book packets (JSON + Markdown) are stored under:
`data/reviews/phase39/gutenberg_evidence_packets/`

Each packet includes bibliographic metadata, author death year (where verified), translation/editor notes, source URL, raw SHA-256, existing cleaning audit summary, an India-specific Copyright Act 1957 checklist, missing evidence, and a blank human legal decision block. Every packet remains **`PENDING_LEGAL_REVIEW`**.
