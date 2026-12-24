# Phase 28 — Project Gutenberg Conservative Text Cleaning

> **Date:** `2026-12-24`
> **Project:** Bhondu AI (`C:\Users\Mouktik\Desktop\LLM\bhondu-ai`)
> **Script:** [clean_gutenberg.py](../scripts/clean_gutenberg.py) | **Tests:** [test_clean_gutenberg.py](../tests/test_clean_gutenberg.py)
> **Metadata Summary:** [cleaning_summary.json](../data/audits/gutenberg/cleaning_summary.json)
> **Legal Status:** Raw files untouched; all 3 books remain `human_legal_review_required` and `approved_for_training: false`. `data/manifest.json` untouched.

---

## 1. Commands

```powershell
# Dry-run (default — writes nothing)
python scripts/clean_gutenberg.py

# Write cleaned copies to data/processed/gutenberg/ and cleaning_summary.json
python scripts/clean_gutenberg.py --execute
```

---

## 2. Exact Before / After Statistics & Removals

| ID | Book | Words (Before → After) | Chars (Before → After) | Header Removed (chars) | Footer Removed (chars) | 1894 Captions Removed | Warnings |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `11` | *Alice's Adventures in Wonderland* | `30,478` → `27,427` (`-3,051`) | `167,712` → `144,530` (`-23,182`) | `882` | `18,464` | `0` | `0` |
| `84` | *Frankenstein* | `78,399` → `75,328` (`-3,071`) | `446,582` → `419,189` (`-27,393`) | `1,028` | `18,471` | `0` | `0` |
| `1342` | *Pride and Prejudice* | `131,642` → `128,425` (`-3,217`) | `763,177` → `726,931` (`-36,246`) | `1,001` | `18,512` | **`35`** | `0` |
| **Total** | — | **`240,519` → `231,180`** | **`1,377,471` → `1,290,650`** | **`2,911`** | **`55,447`** | **`35`** | **`0`** |

*(Phase 29.1 update: added inline & multiline-wrapped `[_Copyright 1894 by George Allen._]` removal so `Pride and Prejudice` rose from `33` to `35` captions removed without touching surrounding literary text.)*

*(Remaining char deltas come strictly from `\r\n` → `\n` normalization, trailing space trimming, and collapsing `3+` consecutive blank lines to a single blank line.)*

### Input → Output SHA-256
- **`11`:** `01b38ea4c710a84bc18d0bd41271a5a1a92b94e97b2812f4dece97d4a694725e` → `a4c81ef23eb99f8b14be2474be0410b708cc99293ce6d88cf6799335926639b9`
- **`84`:** `2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42` → `3fef5c99657c90b1ba1ada7453d8800c5a7d2ebe9899b9ff01f0022dab682bd2`
- **`1342`:** `db9ada266958b1876bb95abedc2e9531813daafcb2ff9c6cf1218d1bfe856883` → `a55a421815df0346f2035d1010288cdbf79008c47c268af68f5d8339958459aa`

---

## 3. Preserved Literary Content
- Chapter headings, dialogue, punctuation, poetry, leading indentation, and letter headers (`_To Mrs. Saville, England._`).
- Asterisk scene dividers (`* * * * * * *`).
- Legitimate repeated refrains (`"Beau—ootiful Soo—oop!"`).
- No content removed based on frequency alone.
