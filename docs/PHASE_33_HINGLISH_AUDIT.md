# Phase 33 — Audit of Phase 31 & Phase 32 Roman Hinglish Data

**Date:** 2026-12-24  
**Scope:** `data/synthetic/hinglish/pilot_500.jsonl` + `data/synthetic/hinglish/pilot_5000.jsonl` (5,500 records total)  
**Status:** Audit complete — Phase 31/32 datasets preserved untouched for reference, NOT recommended for training.

> **Honesty Note:** All findings below come directly from inspecting actual records and re-scoring them with the repaired Phase 33 evaluator (`scripts/score_hinglish_quality.py`).

## 1. Why the Old 100/100 Score Was Misleading

The Phase 32 scorer only penalized exact duplicates, Devanagari characters, PII patterns, very short rows, and rows with zero Hinglish markers. It gave **zero penalty** for:
- Repeated assistant sentence templates and endings
- Low vocabulary diversity (`TTR = 0.00451`)
- Repeated multi-turn structures
- Repeated 6-word openings/endings and 5-word assistant endings
- Template-skeleton near-duplicates differing only in a single swapped topic noun

When re-scored apples-to-apples with the repaired Phase 33 scorer (`data/audits/hinglish/phase33/baseline_phase32_rescored/quality_summary.json`), the Phase 31+32 combined 5,500-row corpus scored:
- **Overall quality score:** `0.0 / 100` (previously `100.0 / 100`)
- **Near-duplicate rows (3-gram Jaccard >= 0.55):** `4,912 / 5,500` (`89.3%`)
- **Unique vocabulary words:** `1,147` across `254,573` content words (`TTR = 0.00451`)
- **Unique 3-gram ratio:** `0.09684` (`9.7%`)
- **Unique structural skeleton ratio:** `0.05691` (`5.7%`)
- **Repeated assistant endings:** `5,425 / 5,500` (single suffix repeated **525 times**)
- **Repeated 6-word record endings:** `5,424 / 5,500` (single suffix repeated **500 times**)
- **Repeated 6-word opening:** `"agar time sirf 15 minutes ho"` repeated **200 times**

## 2. Specific Failure Modes Found in Actual Records

### A. Nonsensical Slot-Filling / Topic-Template Mismatch
In `pilot_5000.jsonl`, random topic words were plugged into rigid productivity/advice templates:
- `User: Mujhe magnetism pe ek quick, useful suggestion chahiye.`  
  `Assistant: Easy checklist: pehle exact goal define kar (magnetism), ek realistic time slot block kar...`
- `User: Mera mindset gravity ko lekar thoda scattered hai, help kar.`  
  `Assistant: Seedha point: gravity mein rhythm banana zaroori hai...`

### B. Unrelated Stitched Sentences (`pilot_500.jsonl`)
In `pilot_500.jsonl`, separate standalone sentences were concatenated without discourse coherence:
- `"Kal jaldi uthna hai yaar. Room clean kar diya finally."`

### C. Severe Assistant Ending Repetition (Top 5 Repeated Suffixes)
| Repeated Suffix (5-word assistant ending) | Count |
| --- | ---: |
| `long term jeet ti hai` | 525 |
| `wahin khatam ho jaati hai` | 519 |
| `hai usse trim kar de` | 509 |
| `line mein seekh likh lena` | 505 |
| `apna progress note karta reh` | 505 |

### D. Repeated Structural Skeletons (Top 5)
| Assistant Skeleton | Count |
| --- | ---: |
| `<W> <W> <W> <W> <W> <W> kar <W> <W> ek` | 376 |
| `<W> ke liye <W> <W> ka <W> <W> <W> on` | 374 |
| `<W> <W> <W> <W> mein <W> <W> <W> hai roz` | 372 |
| `ek <W> <W> le <W> <W> <W> <W> <W> <W>` | 370 |
| `<W> <W> <W> hai ki <W> <W> mein <W> <W>` | 368 |

## 3. Audit Conclusion

Phase 31/32 synthetic datasets are **structurally unfit** for language-model training due to extreme template collapse (`89.3%` near-duplicates, `0.00451` TTR) and incoherent topic-slot mismatches. Both files are kept untouched on disk for audit history, and Phase 33 replaces them in staging with `pilot_1000_v3.jsonl`.
