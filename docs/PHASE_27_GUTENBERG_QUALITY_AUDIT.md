# Phase 27 — Project Gutenberg Raw Corpus Quality Audit

> **Audit Date:** `2026-12-24`
> **Project:** Bhondu AI (`C:\Users\Mouktik\Desktop\LLM\bhondu-ai`)
> **Mode:** Read-only raw audit — **no raw files modified, no headers/footers stripped, no books approved, `data/manifest.json` untouched.**
> **Machine-Readable Summary:** [audit_summary.json](../data/audits/gutenberg/audit_summary.json)

---

## 1. Integrity & Encoding Verification

| ID | Filename | Size (Bytes) | Size Match | SHA-256 Match | UTF-8 | Replacement / Ctrl / NUL | START / END Markers | Header / Footer (chars) |
| ---: | --- | ---: | :---: | :---: | :---: | :---: | :---: | ---: |
| `11` | `pg11_alice_in_wonderland.txt` | `174,311` | Yes | Yes | Valid | `0 / 0 / 0` | `True / True` | `910 / 18,815` |
| `84` | `pg84_frankenstein.txt` | `448,885` | Yes | Yes | Valid | `0 / 0 / 0` | `True / True` | `1,057 / 18,822` |
| `1342` | `pg1342_pride_and_prejudice.txt` | `772,479` | Yes | Yes | Valid | `0 / 0 / 0` | `True / True` | `1,034 / 18,863` |

---

## 2. Exact Corpus & Body Statistics *(Tokenizer-Independent)*

| ID | Detected Title | Detected Author | Total Chars | Body Chars | Total Words | Body Words | Unique Body Words | Type-Token Ratio | Avg Word Len | Paragraphs | Dup Paras (All / ≥60c) |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `11` | Alice's Adventures in Wonderland | Lewis Carroll | `167,712` | `147,987` | `30,478` | `27,427` | `2,575` | `0.0939` | `3.94` | `817` | `8 / 0` |
| `84` | Frankenstein; or, The modern Prometheus | Mary Wollstonecraft Shelley | `446,582` | `426,703` | `78,399` | `75,328` | `6,977` | `0.0926` | `4.41` | `797` | `4 / 0` |
| `1342` | Pride and Prejudice | Jane Austen | `763,177` | `743,280` | `131,642` | `128,565` | `6,729` | `0.0523` | `4.39` | `2,509` | `181 / 1` |
| **Total** | — | — | **`1,377,471`** | **`1,317,970`** | **`240,519`** | **`231,320`** | — | — | — | **`4,123`** | **`193 / 1`** |

---

## 3. Notable Raw-Text Observations (For Future Cleaning Phase)

- **Project Gutenberg wrappers present in all 3 files:** `~910–1,057` header chars and `~18.8k` footer license/trademark chars per book (detected only, **not** removed yet).
- **Encoding health:** Zero replacement characters (`\ufffd`), zero control characters, zero NUL bytes across all 3 files.
- **Repeated lines found:**
  - `id=11` (*Alice*): asterisk scene dividers (`* * * * * * *` ×6, `* * * * * *` ×3) and intentional song refrain (`"Beau—ootiful Soo—oop!"` ×4).
  - `id=84` (*Frankenstein*): `"_To Mrs. Saville, England._"` ×4 (letter headings).
  - `id=1342` (*Pride and Prejudice*): **`"[_Copyright 1894 by George Allen._]]"` ×32** (illustration caption remnants from the 1894 edition — **should be stripped during the cleaning phase!**).

---

## 4. Legal Status Reminder

All 3 raw files remain:
- `acquisition_status: "downloaded"`
- `copyright_review_status: "human_legal_review_required"`
- `approved_for_training: false`
