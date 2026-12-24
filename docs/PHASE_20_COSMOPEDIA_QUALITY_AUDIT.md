# Phase 20 — Cosmopedia Small-Sample Quality Audit (Actual Results)

> **Audit Date:** `2026-12-24`
> **Project:** Bhondu AI (`C:\Users\Mouktik\Desktop\LLM\bhondu-ai`)
> **Dataset:** `HuggingFaceTB/cosmopedia` (`openstax` & `stories`, 1,000 streamed samples each)
> **Live Audit Output:** `data/audits/cosmopedia/`
> **Manifest Status:** `data/manifest.json` untouched — **NO dataset is approved.**
> **Note on Law vs. Quality:** Legal seed-source review (Section 6) is strictly separated from text-quality evaluation (Sections 1–5).

---

## 1. Reproducibility & Sample Inventory

| Subset | Samples | JSONL File Size | `text_token_length` (min / avg / max) | Total Words | Avg Words | Avg Chars |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **`openstax`** | `1,000` | `5,480,835` bytes (~5.23 MB) | `163` / `876.2` / `2,102` | `543,989` | `544.0` | `3,868.9` |
| **`stories`** | `1,000` | `4,424,792` bytes (~4.22 MB) | `158` / `594.8` / `1,223` | `425,319` | `425.3` | `2,731.1` |

- Generated locally with `scripts/audit_cosmopedia.py` (no full ~25B-token download).
- Preserved fields per row: `subset`, `row_index`, `prompt`, `text`, `text_token_length`, `seed_data`, `format`, `audience`.
- **Metadata breakdown:**
  - `openstax`: `seed_data`: `openstax` (1000). `formats`: `e-learning_module` (481), `textbook_academic` (266), `scientific_article` (253). `audiences`: `college_studnets` *[typo in HF metadata]* (266), `researchers` (253), `young_children` (245), `middle_school_students` (236).
  - `stories`: `seed_data`: **`ultrachat` (576)**, **`openhermes2.5` (424)**. `formats`: `story_reddit` (263), `story_life_lessons` (259), `story_children` (227), `story_morality` (132), `story_forums` (119). `audiences`: `general` (773), `young_children` (227).

---

## 2. Exact Quality Metrics (`audit_summary.json`)

| Metric | `openstax` (1,000) | `stories` (1,000) | Interpretation |
| --- | ---: | ---: | --- |
| `empty_count` | `0` | `0` | Clean |
| `short_under_200_chars` | `0` | `0` | Clean |
| `exact_duplicate_rows` | `0` | `0` | No exact duplicates |
| `near_dup` *(same 5-word start, Jaccard ≥ 0.7)* | `0` | `0` | No near-duplicate clones detected |
| `repeated_12word_prefix_rows` | **`37`** | **`43`** | **Noticeable template openers** (see §4) |
| `incomplete_ending_count` | **`96` (9.6%)** | **`7` (0.7%)** | See root-cause breakdown in §3 |
| `repeated_line_count` *(≥3× same line ≥25 chars)* | `4` | `0` | Tables/HTML/LaTeX/prompts (`openstax`) |
| `non_ascii_rows` | `807` | `701` | Mostly benign English typography (`–`, `’`, `—`, `“`, `”`) |
| `devanagari_rows` | `0` | **`1`** | `stories` row `899` (garbled Hindi+Arabic mix) |
| `boilerplate_or_disclaimer_rows` | `10` | `8` | `openstax`: `note:` (7), `[insert` (3). `stories`: `i apologize` (3), `as an ai` (3), `note:` (1), `your name]` (1) |

---

## 3. Root-Cause Analysis: `incomplete_ending_count` (`96` vs. `7`)

How `scripts/audit_cosmopedia.py` defines `incomplete_ending_count`: strips trailing `"'”’)]}*_` and flags rows shorter than 80 chars or not ending in one of `. ! ? : ; >`.

- **`openstax` (`96` flagged / `26` end in lowercase):** **Majority are genuine truncations or degenerate loops, NOT just false positives.**
  - **`23` rows end with `'2'`** — real mid-year/mid-citation cutoffs from Mixtral generation:
    - `row=18` (`609` tokens): `"...(Nosil et al. 2"`
    - `row=71` (`690` tokens): `"...(Huerta et al., 2"`
  - **Mid-LaTeX / mid-sentence cutoffs:**
    - `row=69` (`300` tokens): `"...and $4{5}^{\circ }\text{-}4{"`
    - `row=85` (`964` tokens): `"...1.2°C above pre-industrial"`
  - **Degenerate base64 repetition loop:**
    - `row=80` (`2,102` tokens): `"...MTU1NTMxNDksMTU1NTMxNDksMTU1NTMxNDks..."`
  - **False positives (benign non-period endings):** URL reference (`row=32`), ASCII diagram (`row=52`: `D -- E`), bullet list (`row=51`).
- **`stories` (`7` flagged / `1` ends in lowercase):** **Very clean overall.**
  - ~2 genuine cutoffs: `row=530` (`"...recently completed in 2"`), `row=952` (`"...ArtLover2"`).
  - 5 benign/placeholder endings: bullet line (`row=289`), `[Your Name]` (`row=306`), `[Your username]` (`row=800`), Reddit URL (`row=567`), Python snippet (`row=831`: `df = pd.read_csv(f)`).

---

## 4. Template Repetition & Formulaic Writing

Even though `exact_duplicate_rows = 0`, Mixtral exhibits strong **stylistic clustering**:

- **`openstax` top formulaic phrases:** `"once upon a time"` (**222**), `"delve into"` (**121**), `"in conclusion"` (**92**), `"crucial role"` (**78**), `"in the realm of"` (**78**), `"pivotal role"` (**47**).
  - Repeated 12-word prefixes (`37` rows): `"welcome to our exciting e learning adventure today we will explore the"` (10× + variants ~20× total); `"once upon a time there was a young student/inventor named alex who"` (7×).
- **`stories` top formulaic phrases:** `"once upon a time"` (**201**), `"in conclusion"` (**39**), `"tapestry"` (**29**), `"testament to"` (**25**).
  - Repeated 12-word prefixes (`43` rows): `"once upon a time in the bustling city of new york there"` (8×), `"once upon a time in a small town named harmonyville lived..."` (10× combined), `"once upon a time in a small town named greenville..."` (4×).

---

## 5. Text Quality, Anomalies & Comparison

- **`openstax` anomalies:** Degenerate base64 loop (`row=80`), frequent mid-citation/mid-LaTeX truncations (`~9.6%` flagged), 4 rows with repeated table/HTML/LaTeX lines (`row=162, 351, 460, 878`), and heavy academic/Markdown/LaTeX density unsuitable without cleanup.
- **`stories` anomalies:** One garbled multilingual row (`row=899`: `"Hindi: अत : यह महत्वपूर्ण थا व्यक़्ति"` mixing Arabic `ا` inside Devanagari `था`), 3 `"as an ai"` rows, 3 `"i apologize"` rows, and `[Your Name]` / `[Your username]` placeholders.
- **Note on factual accuracy:** No claims of factual accuracy are made — synthetic Mixtral output is **not** independently fact-checked and must not be treated as a verified factual KB.
- **Tooling note discovered during Phase 20B:** `scripts/audit_cosmopedia.py`'s `--analyze-only` uses `.read_text().splitlines()`, which fails on `stories_sample.jsonl` due to raw Unicode line separators (`\u2028`/`\u2029`) inside JSON strings (use line-by-line file iteration instead in a future cleanup).

---

## 6. Legal Seed-Source Review (Separate From Quality)

- **Dataset license:** `HuggingFaceTB/cosmopedia` is **Apache 2.0** (as is generator `Mixtral-8x7B-Instruct-v0.1`).
- **Underlying seed-data distinction:**
  - `openstax`: `seed_data = openstax` (typically CC BY educational outlines) — **strongest seed provenance**.
  - `stories`: `seed_data = ultrachat` (576) + `openhermes2.5` (424) — **separate upstream dataset provenance** that must be reviewed independently before any commercial approval; do not assume `stories` shares `openstax`'s seed risk profile.

---

## 7. Evidence-Based Recommendations

| Subset | Text-Quality Verdict | Legal/Seed Status | Overall Recommendation | Why |
| --- | --- | --- | --- | --- |
| **`openstax`** | Good readability/structure on clean rows, **but ~9.6% flagged endings**, base64 garbage (`row=80`), LaTeX/HTML clutter, and heavy formulaic phrasing | Strongest seed provenance (`openstax`) | **`ACCEPT FOR FURTHER REVIEW`** *(with mandatory cleaning filter)* | Filter out truncated endings (especially mid-year `'2'` / unclosed LaTeX), base64 loops, HTML/ASCII tables, and `young_children` `"once upon a time"` slices if targeting general chat. |
| **`stories`** | Much cleaner endings (`0.7%` flagged), fluent English prose, **but** repetitive Mixtral tropes (`Harmonyville`, `New York`, `Once upon a time`), rare garbled script (`row=899`), and placeholder/refusal lines | **`ultrachat` + `openhermes2.5` seeds need separate review** | **`NEEDS MANUAL REVIEW`** | Better prose cleanliness than `openstax`, but cannot recommend approval until `ultrachat`/`openhermes2.5` seed provenance is reviewed and `"as an ai"` / non-ASCII garbled / placeholder rows are filtered. |

*(Both subsets remain **unapproved** in `data/manifest.json`.)*

---

## 8. Phase 21 — Conservative Cleaning Pipeline & Actual Run Results

Implemented in [clean_cosmopedia.py](../scripts/clean_cosmopedia.py) (unit tests: [test_clean_cosmopedia.py](../tests/test_clean_cosmopedia.py)). Original files under `data/audits/cosmopedia/` are read-only and unchanged.

### Command
```powershell
python scripts/clean_cosmopedia.py --input-dir data/audits/cosmopedia --output-dir data/audits/cosmopedia/cleaned --subsets openstax stories
```

### Actual Results (2,000 Samples)

| Subset | Total | Accepted | Rejected | Retention % | Rejection Reasons *(rows may have >1 reason)* |
| --- | ---: | ---: | ---: | ---: | --- |
| **`openstax`** | `1,000` | **`903`** | `97` | **`90.3%`** | `mid_sentence_truncation: 52`, `broken_year_citation: 26`, `base64_garbage: 12`, `broken_latex: 4`, `html_clutter: 4`, `excessive_boilerplate: 3`, `repeated_line_spam: 3` |
| **`stories`** | `1,000` | **`992`** | `8` | **`99.2%`** | `excessive_boilerplate: 5`, `mid_sentence_truncation: 3`, `broken_year_citation: 1`, `garbled_multilingual: 1` |

### Outputs Saved Separately
- `data/audits/cosmopedia/cleaned/openstax/{cleaned.jsonl, rejected.jsonl, stats.json, cleaning_config.json}`
- `data/audits/cosmopedia/cleaned/stories/{cleaned.jsonl, rejected.jsonl, stats.json, cleaning_config.json}`

### Design Highlights
- Uses strict `\n` JSONL line iteration (avoids the `\u2028`/`\u2029` `splitlines()` bug).
- Preserves valid bullet lists, URLs, ASCII diagrams, code snippets, and normal English typography (`–`, `’`, `—`, `“`, `”`).
- Tracks repeated 12-word opening templates separately in `stats.json` **without** auto-rejecting them.
- Every rejected row in `rejected.jsonl` includes explicit `rejection_reasons`.

