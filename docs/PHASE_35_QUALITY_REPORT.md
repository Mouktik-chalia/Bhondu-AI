# Phase 35 — Independent Quality Control Report

**Date:** 2026-12-24  
**Assembler:** `scripts/assemble_hinglish_batches.py`  
**Quality summary:** `data/audits/hinglish/phase35/quality_summary.json`

## 1. Status

Because no LLM provider API key or local Ollama endpoint is configured, `0` new Phase 35 batch records were generated:
- `accepted_records.jsonl`: `0` rows
- `rejected_records.jsonl`: `0` rows
- `pilot_10000_v5.jsonl`: `0` rows (`0` fake rows created)

## 2. Quality Gate Wired In

When batches exist, `scripts/assemble_hinglish_batches.py` automatically runs the upgraded Phase 34 scorer (`scripts/score_hinglish_quality.py`) enforcing:
- Exact, normalized, and 3-gram Jaccard (`>= 0.55`) near-duplicate detection
- Sentence skeleton, opening/ending, and n-gram repetition penalties
- Vocabulary, category, and response-length diversity metrics
- Roman-script compliance (rejects Devanagari) and PII filtering
- Multi-turn schema and basic turn-coherence checks
- Explicit synthetic provenance verification
