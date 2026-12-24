# Phase 22 — Quality Review of Cleaned Cosmopedia Samples

> **Date:** `2026-12-24`
> **Project:** Bhondu AI (`C:\Users\Mouktik\Desktop\LLM\bhondu-ai`)
> **Reviewer Transparency:** This document presents an **AI-assisted sample inspection** over deterministic random samples (`seed=42`). It is **not** a substitute for personal human review, legal sign-off, or independent factual verification.
> **Manifest Status:** `data/manifest.json` untouched — **no dataset is approved.**

---

## 1. Sampling Methodology

- **Inputs (unchanged):**
  - `data/audits/cosmopedia/cleaned/openstax/{cleaned.jsonl, rejected.jsonl}`
  - `data/audits/cosmopedia/cleaned/stories/{cleaned.jsonl, rejected.jsonl}`
- **Random seed:** `random.Random(42)`
- **Sample sizes:**
  - `openstax`: **100** of `903` accepted rows + **20** of `97` rejected rows.
  - `stories`: **100** of `992` accepted rows + **all 8** of `8` rejected rows.
- **Metadata preservation check:** **`100 / 100` (`0` missing)** in both subsets for `subset`, `row_index`, `text`, `seed_data`, `format`, and `audience`.
  - `openstax` sample `seed_data`: `openstax` (`100`). Formats: `e-learning_module` (`56`), `textbook_academic` (`27`), `scientific_article` (`17`).
  - `stories` sample `seed_data`: `ultrachat` (`54`), `openhermes2.5` (`46`). Formats: `story_reddit` (`32`), `story_children` (`25`), `story_life_lessons` (`19`), `story_morality` (`12`), `story_forums` (`12`).

---

## 2. Sample Observations (Good vs. Generic/Weak)

### `openstax` (`avg_words=523.3`, `avg_paras=13.7`)
- **Representative good samples:**
  - `row=26` (`textbook_academic`, `college_studnets` *[HF metadata typo]*): structured WWI aftermath lesson with clean grammar and logical progression.
  - `row=120` (`e-learning_module`, `young_children`): coherent, readable explanation of unemployment framed as an accessible story.
- **Generic / formulaic patterns:**
  - **`48 / 100`** sampled rows contain tracked AI clichés: `"once upon a time"` (`27`), `"delve into"` (`8`), `"in conclusion"` (`8`), `"crucial role"` (`4`), `"pivotal role"` (`4`), `"tapestry"` (`3`).
  - `row=719` (`e-learning_module`): classic generic *"Once upon a time, there was a young student named Alex..."* template ending with *"ever-evolving landscape of rhetoric"*.

### `stories` (`avg_words=415.0`, `avg_paras=7.9`)
- **Representative good samples:**
  - `row=25` (`story_forums`): natural first-person cooking story with realistic tone and clean ending.
  - `row=658` (`story_morality`): coherent multi-character courtroom drama with strong sentence flow.
  - `row=114` (`story_forums`): readable travel narrative (minor typo: `"A Unexpected Encounter"`).
- **Generic / formulaic patterns:**
  - **`41 / 100`** sampled rows contain tracked AI clichés: `"once upon a time"` (`19`), `"bustling"` (`14`), `"quaint"` (`7`), `"tapestry"` (`3`), `"testament to"` (`2`).

---

## 3. False-Positive & Cleaning-Rule Audit

### `openstax` Rejected Sample (`20 / 97` inspected)
- **True positives (`~18 / 20`, 90%):**
  - `base64_garbage`: `row=361, 541, 80` (all genuine degenerate base64 loops).
  - `broken_year_citation`: `row=937, 661, 883, 133, 457` (all genuinely cut off mid-year `2...`).
  - `mid_sentence_truncation`: `row=263, 418, 752, 348, 880, 350, 146` (real cutoffs).
  - `html_clutter` / `repeated_line_spam`: `row=460`.
- **False positives found (`2 / 20`):**
  1. `row=757` — ends cleanly with a closed LaTeX display equation (`$$x\_f = 190\ \text{m}$$`). **Rule tweak recommendation:** exempt balanced trailing `$$...$$` display math.
  2. `row=566` — ends cleanly with `(omitted for this format)`. Because `tail_clean` strips trailing `)`, it checked `'t'` and falsely flagged truncation. **Rule tweak recommendation:** allow complete trailing parenthetical notes when balanced.
- **Borderline (`2 / 20`):** `row=846, 337` flagged `excessive_boilerplate` (well-formed prose ending cleanly; triggered an internal marker). Worth inspecting those specific marker hits before large-scale filtering.

### `stories` Rejected Sample (`8 / 8` inspected)
- **True positives (`5 / 8`):** `row=899` (garbled Hindi+Arabic), `row=952` (`ArtLover2` cutoff), `row=530` (`completed in 2` cutoff), `row=800` (`[Your username]`), `row=306` (`[Your Name]`).
- **Needs spot-check (`3 / 8`):** `row=448, 991, 594` flagged `excessive_boilerplate` despite clean narrative endings — likely benign dialogue/meta text triggering a strict substring match.

---

## 4. Subjective Language-Quality Scores *(AI-Assisted — Separate From Law & Facts)*

| Dimension (out of 10) | `openstax` | `stories` |
| --- | ---: | ---: |
| Natural English grammar | **8.0** | **8.5** |
| Sentence coherence | **8.0** | **8.5** |
| Paragraph structure | **8.5** | **8.0** |
| Educational value *(unverified factually)* | **8.0** | **5.5** |
| General language-learning value | **7.0** | **8.0** |
| Low repetition / non-generic tone | **6.0** | **6.0** |

> **Factuality Disclaimer:** Synthetic Mixtral text is **not** independently fact-checked here. Do not treat Cosmopedia as a verified factual knowledge base; keep factual grounding in Bhondu AI's RAG store.

> **Legal Disclaimer:** Quality scores above are **strictly independent** of licensing clearance. `openstax` (`seed_data=openstax`) and `stories` (`seed_data=ultrachat / openhermes2.5`) still require separate human legal review before any approval in `data/manifest.json`.

---

## 5. Final Recommendations

| Subset | Recommendation | Rationale |
| --- | --- | --- |
| **`openstax`** | **`ACCEPT FOR FURTHER REVIEW`** | High cleaning precision (~90% true positives on rejected sample), strong readability/structure, and cleanest seed provenance (`openstax`). Optionally apply the two minor rule tweaks (`$$` display math & balanced trailing `(...)`) if scaling up, and complete human legal review before approving. |
| **`stories`** | **`NEEDS MORE CLEANING` / `MANUAL LEGAL REVIEW`** | Very strong prose cleanliness (`99.2%` retention) and good narrative flow, **but** (a) `41%` sampled rows contain generic AI clichés (`once upon a time`, `bustling`, `quaint`), (b) `3/8` boilerplate rejections deserve quick inspection, and (c) `ultrachat`/`openhermes2.5` seed provenance must be legally reviewed separately before approval. |
