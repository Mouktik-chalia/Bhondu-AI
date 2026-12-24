# Phase 46 — OpenStax English Corpus Acquisition Pilot

**Date:** 2026-12-24  
**Script:** `scripts/phase46_openstax_pilot.py`  
**Candidates JSON:** `reports/phase46/openstax_candidates.json`  
**Approval Checklist CSV:** `reports/phase46/openstax_approval_checklist.csv`  
**Downloads Executed?** **NO** (research and dry-run only)

## 1. Selected Pilot Textbooks (`CC-BY-4.0`, all `PENDING_SOURCE_REVIEW`)

| Book ID | Title | Official URL | License | Stream | Volume Note |
| --- | --- | --- | --- | --- | --- |
| `openstax_intro_python` | Introduction to Python Programming | [OpenStax Page](https://openstax.org/details/books/introduction-python-programming) | `CC-BY-4.0` | `pretraining_text` | Unverified prior to download |
| `openstax_university_physics_v1` | University Physics Volume 1 | [OpenStax Page](https://openstax.org/details/books/university-physics-volume-1) | `CC-BY-4.0` | `pretraining_text` | Unverified prior to download |
| `openstax_psychology_2e` | Psychology 2e | [OpenStax Page](https://openstax.org/details/books/psychology-2e) | `CC-BY-4.0` | `pretraining_text` | Unverified prior to download |

Official license documentation: [https://openstax.org/license](https://openstax.org/license).

## 2. Third-Party Content Exclusions & Cleaning Design

- Raw downloads will be stored immutably with SHA-256 checksums (`raw_sha256` and `cleaned_sha256`).
- `extract_openstax_text()` strips `<script>`, `<style>`, `<figure>`, `<img>`, `<aside>` (sidebars), `<nav>`, `<header>`, and `<footer>` while preserving headings and paragraphs.
- Third-party photographs, figures, trademarked logos (OpenStax / Rice University), and separately credited excerpts are excluded unless independently cleared.
- OpenStax material is strictly labeled `origin_type="licensed_third_party"`, `authoring_type="human_authored"`, `dataset_stream="pretraining_text"` — kept completely separate from synthetic Hinglish SFT data.

## 3. Approval Gate & Future Command

Every book requires explicit `approval_status="APPROVED"`, `download_enabled=True`, `license_name="CC-BY-4.0"`, `edition_verified=True`, non-empty `attribution_text`, `third_party_exclusions`, `reviewer_id`, and ISO `approval_date`.

Dry-run check (safe, downloads nothing):
```powershell
.\.venv\Scripts\python.exe scripts\phase46_openstax_pilot.py --download-approved
```

Future explicit download command (only after per-book human approvals are recorded):
```powershell
.\.venv\Scripts\python.exe scripts\phase46_openstax_pilot.py --download-approved --execute
```
