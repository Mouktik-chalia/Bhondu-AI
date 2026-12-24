# Phase 25 — Project Gutenberg English Corpus Acquisition Plan

> **Date:** `2026-12-24`
> **Project:** Bhondu AI (`C:\Users\Mouktik\Desktop\LLM\bhondu-ai`)
> **Status:** Preparation only — **no book contents downloaded, no book approved, `data/manifest.json` untouched.**

---

## 1. Book-Level Copyright Requirements (U.S. vs. India)

Do **not** assume U.S. public-domain status automatically equals public domain in India.

- **Indian Copyright Act, 1957 — Section 22 (Published Literary Works):**
  - Term: **lifetime of the author + 60 years**, counted from the **beginning of the calendar year next following the year of death**.
  - For joint authors, the 60-year period runs from the death of the **last surviving author**.
  - As of **`2026`**, a sole-authored work enters the public domain in India under Section 22 only if the author died **in or before `1965`** (`1965 + 61 = 2026`).
  - **Translators, editors, annotations, and introductions** carry separate copyrights — verify `translator_or_editor` for every specific edition before approving.
- **Project Gutenberg Trademark & Headers/Footers:**
  - Strip all Project Gutenberg headers, footers, license boilerplate, and trademark references before commercial use (`gutenberg.org/policy/license.html`).
  - Do not imply endorsement by Project Gutenberg or PGLAF.

---

## 2. Review Status Lifecycle

| Status | Meaning |
| --- | --- |
| `candidate` | Listed for consideration; metadata not yet double-checked. |
| `metadata_verified` | Book ID, author, death year, publication year, and URL confirmed against official records. |
| `human_legal_review_required` | Metadata listed, awaiting personal human check of edition/translator/jurisdiction rules *(current status of all 10 candidates)*. |
| `approved_for_commercial_training` | Explicitly approved by the project owner after verifying U.S. + India Section 22 public-domain status. |

---

## 3. Initial 10-Book Candidate List

Template file: [gutenberg_candidates_template.json](../data/gutenberg_candidates_template.json)

| ID | Title | Author | Death Year | Pub. Year | India PD Year (Sec. 22) | Status |
| ---: | --- | --- | ---: | ---: | ---: | --- |
| `11` | Alice's Adventures in Wonderland | Lewis Carroll | `1898` | `1865` | `1959` | `human_legal_review_required` |
| `35` | The Time Machine | H. G. Wells | `1946` | `1895` | `2007` | `human_legal_review_required` |
| `43` | The Strange Case of Dr. Jekyll and Mr. Hyde | Robert Louis Stevenson | `1894` | `1886` | `1955` | `human_legal_review_required` |
| `84` | Frankenstein; Or, The Modern Prometheus | Mary Wollstonecraft Shelley | `1851` | `1818` | `1912` | `human_legal_review_required` |
| `120` | Treasure Island | Robert Louis Stevenson | `1894` | `1883` | `1955` | `human_legal_review_required` |
| `174` | The Picture of Dorian Gray | Oscar Wilde | `1900` | `1890` | `1961` | `human_legal_review_required` |
| `345` | Dracula | Bram Stoker | `1912` | `1897` | `1973` | `human_legal_review_required` |
| `1342` | Pride and Prejudice | Jane Austen | `1817` | `1813` | `1878` | `human_legal_review_required` |
| `1661` | The Adventures of Sherlock Holmes | Arthur Conan Doyle | `1930` | `1892` | `1991` | `human_legal_review_required` |
| `2701` | Moby-Dick; or, The Whale | Herman Melville | `1891` | `1851` | `1952` | `human_legal_review_required` |

*(Verify each exact Gutenberg edition has no modern copyrighted introduction, footnotes, or translator/editor before setting `approved_for_commercial_training`.)*

---

## 4. Validation Command

```powershell
# Schema & metadata validation (default)
python scripts/validate_gutenberg_manifest.py --manifest data/gutenberg_candidates_template.json --reference-year 2026

# Strict approval gate (fails until every entry is approved & PD in India)
python scripts/validate_gutenberg_manifest.py --manifest data/gutenberg_candidates_template.json --reference-year 2026 --require-approved
```

---

## 5. Phase 26 — Independent Metadata Verification Results

All 10 candidate books were cross-checked against *Encyclopædia Britannica*, the Library of Congress, and official Project Gutenberg records (`metadata_verification_status: "verified"`). **All 10 remain `human_legal_review_required` (none approved).**

### Corrections & Edition Nuances Recorded
- **`#11` (*Alice's Adventures in Wonderland*):** Clarified full legal name `Lewis Carroll (Charles Lutwidge Dodgson)`. Text only (exclude modern notes/third-party illustrations).
- **`#1661` (*The Adventures of Sherlock Holmes*):** Clarified full name `Sir Arthur Conan Doyle`; collection published `1892` (stories serialized `1891–1892`).
- **`#35` (*The Time Machine*):** Serialized `1894`, book edition `1895` (H. G. Wells died `1946`, India PD `2007`).
- **`#84` (*Frankenstein*):** First published `1818`, heavily revised standard edition `1831`. Confirm exact edition inside Gutenberg `#84` before ingestion.
- **`#120` (*Treasure Island*):** Serialized `1881–1882`, book edition `1883`.
- **`#174` (*The Picture of Dorian Gray*):** Magazine novella `1890`, expanded 20-chapter book edition with Preface `1891`.

### Shortlist Verdict
- **Translations:** None.
- **Shortlist removals:** None required.
- **Additional legal review required before downloading/approving:** Confirm each exact Gutenberg file contains no modern copyrighted introduction, footnotes, or Project Gutenberg headers/trademarks.

