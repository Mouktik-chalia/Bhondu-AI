# Phase 30 — Project Gutenberg Corpus Expansion Plan

> **Date:** `2026-12-24`
> **Project:** Bhondu AI (`C:\Users\Mouktik\Desktop\LLM\bhondu-ai`)
> **Expansion Manifest:** [gutenberg_expansion_candidates.json](../data/gutenberg_expansion_candidates.json)
> **Status:** Shortlist & configurable downloader ready — **0 of the 20 new books downloaded automatically; none approved for commercial training; `data/manifest.json` untouched.**

---

## 1. Curated 20-Book Shortlist *(From Broader 50-Book PD English Pool)*

All 20 works are original English literature/nonfiction (no modern translations), and every author died **on or before `1946`** (well before India Copyright Act Section 22's `1965` cutoff for 2026). All remain `human_legal_review_required`.

| ID | Title | Author | Death | Pub. | Unresolved Legal / Editorial Note |
| ---: | --- | --- | ---: | ---: | --- |
| `23` | Narrative of the Life of Frederick Douglass | Frederick Douglass | `1895` | `1845` | Check for modern editorial preface. |
| `36` | The War of the Worlds | H. G. Wells | `1946` | `1898` | India Sec. 22 PD `2007`; check edition. |
| `46` | A Christmas Carol | Charles Dickens | `1870` | `1843` | Check for illustration captions. |
| `74` | The Adventures of Tom Sawyer | Mark Twain | `1910` | `1876` | Verify no modern notes. |
| `76` | Adventures of Huckleberry Finn | Mark Twain | `1910` | `1884` | Dialect & historical content sensitivity review. |
| `98` | A Tale of Two Cities | Charles Dickens | `1870` | `1859` | Clean original English novel; check headers. |
| `158` | Emma | Jane Austen | `1817` | `1815` | Clean original English novel; check headers. |
| `161` | Sense and Sensibility | Jane Austen | `1817` | `1811` | Clean original English novel; check headers. |
| `205` | Walden | Henry David Thoreau | `1862` | `1854` | Nonfiction essays; check footnotes/headers. |
| `215` | The Call of the Wild | Jack London | `1916` | `1903` | Clean original English novel. |
| `219` | Heart of Darkness | Joseph Conrad | `1924` | `1899` | Historical content sensitivity review. |
| `236` | The Jungle Book | Rudyard Kipling | `1936` | `1894` | Check illustration captions. |
| `289` | The Wind in the Willows | Kenneth Grahame | `1932` | `1908` | Check illustrations/captions. |
| `514` | Little Women | Louisa May Alcott | `1888` | `1868` | Clean original English novel. |
| `730` | Oliver Twist | Charles Dickens | `1870` | `1838` | Clean original English novel. |
| `768` | Wuthering Heights | Emily Brontë | `1848` | `1847` | Clean original English novel. |
| `910` | White Fang | Jack London | `1916` | `1906` | Clean original English novel. |
| `1260` | Jane Eyre | Charlotte Brontë | `1855` | `1847` | Clean original English novel. |
| `1400` | Great Expectations | Charles Dickens | `1870` | `1861` | Clean original English novel. |
| `5230` | The Invisible Man | H. G. Wells | `1946` | `1897` | India Sec. 22 PD `2007`; check edition. |

*(Existing 3 validated baseline books — IDs `11`, `84`, `1342` — are protected in `PROTECTED_BOOK_IDS` and can never be overwritten.)*

---

## 2. Integrated Phase 30 Pipeline & Execution Status

Script: [run_gutenberg_expansion.py](../scripts/run_gutenberg_expansion.py)
Summary JSON: [phase30_summary.json](../data/audits/gutenberg/phase30_summary.json)

| Metric | Value (Verified Local Run) |
| --- | ---: |
| Candidates researched (pool) | `50` |
| Shortlisted books | `20` |
| Metadata-verified books | `20` |
| Downloaded books | **`20`** |
| Failed downloads | **`0`** |
| Cleaned / Validated passed | **`20 / 20`** *(after Phase 30.1 `FINIS` fix for `id=158` Emma)* |
| New English words (cleaned) | **`2,021,937`** *(est. `~2,628,518` tokens)* |
| Combined with 3 baseline books | **`2,253,117` words** *(`231,180` + `2,021,937`)* |
| Approval status | All `human_legal_review_required`, `approved_for_training: false` |

### Phase 30.1 Fix (`id=158` — *Emma*)
- **Root cause:** Validator false positive — `pg158_emma.txt` preserves its complete original literary ending (`"the perfect happiness of the union."`) followed by the standalone literary marker **`FINIS`**, which `validate_cleaned_gutenberg.py` did not previously recognize.
- **Fix:** Extended the standalone literary-ending pattern from `THE END` to `(?:THE\s+END|FINIS)\.?`. Re-validation now passes **`20 / 20`** with **`100.0%` word retention**, **`100.0%` paragraph retention**, **`400 / 400` sampled passages matched**, **`0` boilerplate**, and **`0` 1894 captions**.

## 3. Run the Full Integrated Expansion Locally (With Internet)

```powershell
python scripts/run_gutenberg_expansion.py --retries 3 --timeout 20
```

This single command validates metadata, downloads the 20 shortlisted books into `data/raw/gutenberg/expansion/` (never touching baseline IDs `11`, `84`, `1342`), audits them with `audit_gutenberg.py`, cleans them into `data/processed/gutenberg/expansion/` with `clean_gutenberg.py`, validates them with `validate_cleaned_gutenberg.py`, and writes updated `data/audits/gutenberg/phase30_summary.json`.
