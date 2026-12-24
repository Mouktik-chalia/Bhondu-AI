# Phase 37 — Commercial-Safe Dataset License Audit

**Date:** 2026-12-24  
**Scope:** Existing local datasets and candidate English / Roman Hinglish sources for future commercial training.  
**Core Rule:** A repository's MIT/Apache/ODC-By badge **never** automatically clears all underlying third-party text records.

## 1. Existing Local Sources

| Dataset | Repo / Origin | License / Rights Status | Commercial Use | Verdict |
| --- | --- | --- | :---: | --- |
| Project Gutenberg (23 cleaned books) | Official Project Gutenberg HTTPS | US public domain; India-specific author/edition rights pending | Unverified | **Human legal review required** |
| Phase 33 `accepted_records.jsonl` (999 rows) | First-party synthetic (`model_assisted_authoring_v3`) | First-party synthetic; no third-party text copied | Pending human QA | **Usable for non-commercial staging** |
| Phase 31+32 (`pilot_500`, `pilot_5000`) | First-party synthetic template scripts | First-party synthetic | N/A | **Quarantined (template collapse)** |

## 2. External Candidate Sources (NOT Downloaded — Pre-Download Report)

| Candidate | Language | Approx. Full Size | Repo License | Underlying Content Risk | Verdict |
| --- | --- | --- | --- | --- | --- |
| **Common Pile v0.1 (`project_gutenberg`)** | English | Multi-GB (subset-selectable) | CC0 / Public Domain curation | Must verify edition/translator & non-US copyright terms | **Candidate — needs source-level review** |
| **HuggingFaceFW/fineweb** | English | Terabytes (streamable sample) | ODC-By 1.0 | Underlying web pages remain copyrighted third-party text; AI training rights jurisdiction-dependent | **Needs legal review** |
| **HuggingFaceTB/cosmopedia (`openstax`, `stories`)** | English | Tens of GB (streamable) | Apache 2.0 | Synthetic text derived from seed sources (OpenStax CC-BY attribution, web seeds); Phase 23 kept legal clearance open | **Needs legal review** |
| **OpenAssistant OASST1** | English (multilingual) | ~160 MB | Apache 2.0 | Volunteer-written; check contributor terms & PII scrubbing | **Candidate — needs human legal review** |
| **Public Roman Hinglish datasets (social/scraped)** | Hinglish | Varies (tens–hundreds MB) | Often MIT/CC-BY or unclear | Frequently scraped from Twitter/WhatsApp/movies/news with copyright & PII risk | **Reject / quarantine unless rights verified** |

## 3. Enforced Technical Gate (`scripts/ingest_approved_datasets.py`)

No dataset can be ingested by `scripts/ingest_approved_datasets.py` unless ALL four fields are explicitly verified and set:
- `approval_status == "approved"`
- `commercial_use_permitted is True`
- `source_rights_verified is True`
- `ai_training_status in ("permitted", "not_restricted")`

Dry-run is the default; downloading requires `--execute`.
