# Phase 44 — Evidence-Based Legal Clearance Workflow (23 Gutenberg Books)

**Date:** 2026-12-24  
**Script:** `scripts/phase44_gutenberg_clearance.py`  
**JSON Dossier:** `reports/phase44/gutenberg_legal_evidence.json`  
**CSV Checklist:** `reports/phase44/gutenberg_legal_checklist.csv`  
**Human Legal Decisions Ledger (append-only):** `data/reviews/phase44/gutenberg_legal_decisions_log.jsonl` (created only when a human reviewer records a decision; currently `0` decisions logged)

> **Disclaimer:** This dossier organizes factual bibliographic records and statutory arithmetic for a qualified human reviewer. It does **not** constitute legal advice and **does not approve any book** for commercial training.

## 1. Indian Copyright Act, 1957 — Section 22 Framework

- **Authoritative Statute:** [Indian Copyright Act, 1957 (India Code)](https://www.indiacode.nic.in/handle/123456789/1367)
- **General Rule (Section 22 — Published Literary Works):** For a literary work published within the lifetime of a known single author, copyright subsists until **60 years from the beginning of the calendar year next following the year in which the author dies** (`earliest_pd_year = author_death_year + 61`).
- **US Public Domain vs. Indian Copyright Status:** Project Gutenberg clears works primarily under **US copyright law** ([Project Gutenberg Policy](https://www.gutenberg.org/policy/permission.html)). US PD status does **not** automatically guarantee clearance in India.
- **Edition, Editorial & Translation Caveats:** Even when the underlying work is public domain, **separate copyrights** may subsist in modern prefaces, introductions, annotations, translations, editorial notes, or illustrations included inside a specific edition.
- **Pseudonyms & Anonymous First Publication:** Noted explicitly for `Lewis Carroll` (`#11`), `Mark Twain` (`#74`, `#76`), `Frankenstein` anonymous 1818 first publication (`#84`), `Emily Brontë` / `Ellis Bell` (`#768`), and `Charlotte Brontë` / `Currer Bell` (`#1260`).

## 2. Inventory & Checksum Verification

- **Total books inspected:** **23** (`3` baseline + `20` expansion)
- **Total cleaned words:** **2,253,611**
- **Raw files found on disk:** **23 / 23**
- **Raw SHA-256 matching Phase 38 ledger:** **23 / 23** (`0` mismatches, `0` missing)
- **Cleaned files found on disk:** **23 / 23**
- **Potentially PD in India (Sec. 22 arithmetic only):** **23 / 23** (latest calculated year: `2007` for H. G. Wells, died `1946`)
- **Books requiring additional edition/human legal review:** **23 / 23**
- **Books legally cleared for commercial training:** **0 / 23**

## 3. Complete 23-Book Evidence Table

| ID | Pool | Title | Author | Death | Pub | India Sec. 22 PD Year | Words | Raw SHA OK | Opening Editorial Markers | Suggested | Human Status |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | :---: | --- | --- | --- |
| 11 | base | Alice's Adventures in Wonderland | Lewis Carroll (C. L. Dodgson) | 1898 | 1865 | 1959 | 27,429 | YES | `illustration` | `NEEDS_LEGAL_REVIEW` | `PENDING` |
| 84 | base | Frankenstein | Mary Wollstonecraft Shelley | 1851 | 1818 | 1912 | 75,394 | YES | — | `NEEDS_LEGAL_REVIEW` | `PENDING` |
| 1342 | base | Pride and Prejudice | Jane Austen | 1817 | 1813 | 1878 | 128,531 | YES | `illustration; illustrations; preface` | `NEEDS_LEGAL_REVIEW` | `PENDING` |
| 23 | exp | Narrative of the Life of Frederick Douglass | Frederick Douglass | 1895 | 1845 | 1956 | 41,372 | YES | `preface` | `NEEDS_LEGAL_REVIEW` | `PENDING` |
| 36 | exp | The War of the Worlds | H. G. Wells | 1946 | 1898 | 2007 | 61,018 | YES | — | `NEEDS_LEGAL_REVIEW` | `PENDING` |
| 46 | exp | A Christmas Carol | Charles Dickens | 1870 | 1843 | 1931 | 28,858 | YES | `preface` | `NEEDS_LEGAL_REVIEW` | `PENDING` |
| 74 | exp | The Adventures of Tom Sawyer | Mark Twain (S. L. Clemens) | 1910 | 1876 | 1971 | 74,394 | YES | `illustrations; preface` | `NEEDS_LEGAL_REVIEW` | `PENDING` |
| 76 | exp | Adventures of Huckleberry Finn | Mark Twain (S. L. Clemens) | 1910 | 1884 | 1971 | 117,787 | YES | `illustrations` | `NEEDS_LEGAL_REVIEW` | `PENDING` |
| 98 | exp | A Tale of Two Cities | Charles Dickens | 1870 | 1859 | 1931 | 138,495 | YES | — | `NEEDS_LEGAL_REVIEW` | `PENDING` |
| 158 | exp | Emma | Jane Austen | 1817 | 1815 | 1878 | 162,103 | YES | — | `NEEDS_LEGAL_REVIEW` | `PENDING` |
| 161 | exp | Sense and Sensibility | Jane Austen | 1817 | 1811 | 1878 | 120,872 | YES | `illustration` | `NEEDS_LEGAL_REVIEW` | `PENDING` |
| 205 | exp | Walden | Henry David Thoreau | 1862 | 1854 | 1923 | 117,435 | YES | — | `NEEDS_LEGAL_REVIEW` | `PENDING` |
| 215 | exp | The Call of the Wild | Jack London | 1916 | 1903 | 1977 | 32,433 | YES | — | `NEEDS_LEGAL_REVIEW` | `PENDING` |
| 219 | exp | Heart of Darkness | Joseph Conrad | 1924 | 1899 | 1985 | 39,071 | YES | — | `NEEDS_LEGAL_REVIEW` | `PENDING` |
| 236 | exp | The Jungle Book | Rudyard Kipling | 1936 | 1894 | 1997 | 52,347 | YES | — | `NEEDS_LEGAL_REVIEW` | `PENDING` |
| 289 | exp | The Wind in the Willows | Kenneth Grahame | 1932 | 1908 | 1993 | 60,770 | YES | `illustration` | `NEEDS_LEGAL_REVIEW` | `PENDING` |
| 514 | exp | Little Women | Louisa May Alcott | 1888 | 1868 | 1949 | 191,249 | YES | — | `NEEDS_LEGAL_REVIEW` | `PENDING` |
| 730 | exp | Oliver Twist | Charles Dickens | 1870 | 1838 | 1931 | 162,230 | YES | — | `NEEDS_LEGAL_REVIEW` | `PENDING` |
| 768 | exp | Wuthering Heights | Emily Brontë | 1848 | 1847 | 1909 | 119,372 | YES | — | `NEEDS_LEGAL_REVIEW` | `PENDING` |
| 910 | exp | White Fang | Jack London | 1916 | 1906 | 1977 | 73,795 | YES | `illustration` | `NEEDS_LEGAL_REVIEW` | `PENDING` |
| 1260 | exp | Jane Eyre | Charlotte Brontë | 1855 | 1847 | 1916 | 189,613 | YES | `copyright; preface` | `NEEDS_LEGAL_REVIEW` | `PENDING` |
| 1400 | exp | Great Expectations | Charles Dickens | 1870 | 1861 | 1931 | 189,057 | YES | `illustration` | `NEEDS_LEGAL_REVIEW` | `PENDING` |
| 5230 | exp | The Invisible Man | H. G. Wells | 1946 | 1897 | 2007 | 49,986 | YES | `illustration; introduction` | `NEEDS_LEGAL_REVIEW` | `PENDING` |

*Editorial markers are objective keyword scans in the opening 12,000 characters of each cleaned file to flag potential prefaces, introductions, illustration captions, or copyright notices for human inspection.*

## 4. Required Human Sign-Off Workflow

`record_gutenberg_legal_decision()` in `scripts/phase44_gutenberg_clearance.py` enforces an append-only ledger (`data/reviews/phase44/gutenberg_legal_decisions_log.jsonl`) requiring:
- Valid `gutenberg_id` in the 23-book ledger (duplicate IDs blocked)
- `decision`: `APPROVE`, `REJECT`, or `NEEDS_LEGAL_REVIEW`
- Non-empty `reviewer_id`, ISO `decision_date`, specific `decision_reason`
- Non-empty `evidence_checked` list
- Explicit `commercial_training_permitted` (`True` required for `APPROVE`; `False` required otherwise)

Existing Hinglish review decisions (`data/reviews/phase39/hinglish_decisions_log.jsonl`) are never modified.
