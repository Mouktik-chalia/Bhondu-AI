# Phase 43 — Scalable Commercially-Safe Acquisition Pipeline Design

**Date:** 2026-12-24  
**Modules:**
- `scripts/phase43_source_registry.py` (source registry, legal gates, quarantine screening, corpus targets)
- `scripts/ingest_approved_datasets.py` (HTTPS-only resumable downloader with SHA-256 verification and dry-run default)

## 1. Enforced Safety & Legal Gates

1. **Downloads disabled by default:** `check_acquisition_gate()` blocks every source unless **both** global `downloads_enabled=True` **and** per-source `download_enabled=True` are explicitly set.
2. **Classification gate:** Only sources classified as `APPROVED` (never `CONDITIONAL`, `NEEDS_LEGAL_REVIEW`, or `REJECTED`) may enter active ingestion.
3. **Non-commercial block:** Any source with `non_commercial_restriction=True` is automatically quarantined.
4. **HTTPS-only + SHA-256 + immutable storage:** Inherited from `ingest_approved_datasets.py` (`data/raw/approved/<dataset_id>/provenance.json`).
5. **No fake approvals:** Automated quality metrics never confer legal clearance or human-authored provenance.

## 2. Pipeline Stages (When Sources Are Legally Cleared)

```text
Source Registry & Legal Review (source_legal_audit.json)
        │
        ▼ (per-source APPROVED + explicit download_enabled=True)
Resumable HTTPS Download + SHA-256 Verification (ingest_approved_datasets.py)
        │
        ▼
Immutable Raw Storage + Provenance JSON (data/raw/approved/<id>/)
        │
        ▼
Quality & Quarantine Screening (Devanagari exclusion, PII check, empty check)
        │
        ▼
Exact / Normalized Deduplication + Origin Tagging (human_authored / licensed_third_party / synthetic)
        │
        ▼
Deterministic Stratified Split (train / val / test, zero leakage)
```

## 3. Quarantine Policy

Records failing any check (`empty_text`, `devanagari_script_excluded`, `pii_pattern_detected`, missing license metadata, or non-`APPROVED` source classification) are routed to quarantine with explicit reasons and never mixed into approved training splits.
