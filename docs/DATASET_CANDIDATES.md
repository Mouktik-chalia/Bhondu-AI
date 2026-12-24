# Bhondu AI — Real Dataset Candidate Research & Licensing Report (Phase 10)

> **Status:** Research complete — **NO dataset is marked `approved` yet.**
> **Verification Date:** `2026-12-24`
> **Governance Policy:** See [DATASET_LICENSING.md](DATASET_LICENSING.md). Repository licenses do **not** automatically cover underlying records. No datasets were downloaded, scraped, or added to an active `data/manifest.json`.

---

## 1. Executive Summary

| Category | Candidate | Primary License | Commercial Use | AI/ML Training | Languages | Scale | Verification Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Pretraining** | **Common Pile v0.1** (incl. `project_gutenberg`) | Public Domain & Open Definition 2.1 (CC BY, CC BY-SA, permissive OSS) | Allowed (per subset terms) | Explicitly curated for LLM training | Primarily English (+ 15 code langs) | ~8 TB raw (30+ sources) | `pending_review` (strongest legal posture) |
| **Pretraining** | **Wikimedia / Wikipedia Dumps** | Dual-licensed CC BY-SA 4.0 & GFDL | Allowed with attribution & SA caveats | Contested legal area (WMF views training as fair use; RAG requires attribution) | 300+ languages incl. English & Hindi | Multi-GB monthly dumps | `pending_review` (attribution/SA uncertainty for weights) |
| **Pretraining** | **FineWeb-Edu** (HuggingFaceFW) | ODC-By v1.0 (dataset compilation) | Allowed for compilation; **underlying web text unverified** | Common Crawl derivatives remain legally debated | Primarily English | ~1.3T tokens | `pending_review` (underlying web copyright unresolved) |
| **Pretraining** | **AI4Bharat Sangraha** | CC BY 4.0 (dataset compilation) | Allowed for compilation; **underlying web text unverified** | Underlying web scrapes subject to third-party copyrights | 22 Indic languages (incl. Hindi) | ~251B tokens | `pending_review` (underlying web copyright unresolved) |
| **SFT** | **OpenAssistant OASST1** | Apache License 2.0 | Allowed | Allowed (crowd-sourced contributions) | 35 languages (strong EN/ES/RU/DE; low Hindi) | 161,443 messages / 10k+ trees | `pending_review` (PII/toxicity & contributor terms review needed) |
| **SFT** | **Databricks Dolly-15k** | CC BY-SA 3.0 Unported | Allowed | Allowed (employee-written, explicitly open for commercial LLM tuning) | English | 15,000+ records (~13.1 MB) | `pending_review` (SA implication on weights unresolved) |
| **Validation** | Held-out `val.jsonl` from approved pretraining/SFT sources | Inherits source license | Inherits | Inherits | Matches training | 10% deterministic split | `pending_review` |
| **Test** | Held-out `test.jsonl` from approved pretraining/SFT sources | Inherits source license | Inherits | Inherits | Matches training | 10% deterministic split | `pending_review` |

---

## 2. Detailed Candidate Records

### A. Pretraining Datasets

#### 1. Common Pile v0.1 (`common-pile/comma_v0.1_training_dataset` / `common-pile/project_gutenberg`)
- **Original dataset URL:** `https://arxiv.org/abs/2506.05209` / Hugging Face org `https://huggingface.co/common-pile`
- **Publisher & maintainers:** EleutherAI, Hugging Face, Allen Institute for AI, Vector Institute, MIT, CMU, Cornell, and collaborators.
- **Exact license & version:** Heterogeneous collection restricted to **Public Domain** and licenses conforming to **Open Knowledge Foundation Open Definition 2.1** (including CC BY, CC BY-SA, and Blue Oak Council–certified permissive licenses). Not a single blanket license.
- **Commercial use permissions:** **Allowed** at the collection level for properly licensed subsets (no NC or ND licenses admitted by curation policy).
- **AI/ML training permissions:** **Explicitly designed for open LLM pretraining** (validated with Comma v0.1-1T and Comma v0.1-2T 7B models).
- **Attribution requirements:** Per-source; CC BY and CC BY-SA subsets require appropriate credit/license notice on redistribution of text.
- **Share-alike requirements:** Applies to CC BY-SA subsets (e.g., Wikimedia-derived components); does **not** apply to public-domain subsets like `project_gutenberg`.
- **Underlying content provenance:** 30+ curated sources including research papers, public-domain books (`project_gutenberg` / PG19), encyclopedias, educational material, government docs, and permissive code (15 programming languages).
- **Known restrictions:**
  - Maintainers explicitly warn about occasional **license laundering** or inaccurate upstream metadata.
  - Project Gutenberg trademark guidelines apply to redistribution of branded archives (raw public-domain text is free of copyright).
- **Verification status:** `pending_review` — **top pretraining candidate for English**, especially public-domain/CC0/CC-BY subsets.
- **Verified vs. Unresolved:**
  - *Verified:* ~8 TB raw size, Open Definition 2.1 curation standard, English-focused general text.
  - *Unresolved:* Individual subset selection must be audited before adding to `data/manifest.json`; limited Hindi/Indic coverage.

#### 2. Wikimedia / Wikipedia Text Dumps (`dumps.wikimedia.org`)
- **Original dataset URL:** `https://dumps.wikimedia.org/`
- **Publisher & maintainers:** Wikimedia Foundation (WMF) and volunteer Wikipedia editors.
- **Exact license & version:** Dual-licensed **CC BY-SA 4.0 International** and **GNU Free Documentation License (GFDL)**.
- **Commercial use permissions:** **Allowed** under CC BY-SA 4.0 and GFDL when terms are met.
- **AI/ML training permissions:** **Nuanced.** WMF has publicly stated (including in amicus briefs) that model *training* can qualify as fair use/transformative use, while *RAG or verbatim quotation* must obey CC BY-SA 4.0 attribution and share-alike terms.
- **Attribution requirements:** Appropriate credit, link to license, and indication of changes when redistributing text or RAG excerpts.
- **Share-alike requirements:** CC BY-SA 4.0 requires derivative *redistributed* works to carry the same or compatible license.
- **Underlying content provenance:** Collaborative encyclopedia articles edited by volunteers worldwide; raw monthly XML dumps include English (`enwiki`), Hindi (`hiwiki`), and 300+ other languages.
- **Known restrictions:** High bulk download bandwidth puts load on donation-funded WMF servers (commercial large-scale production pipelines often use paid Wikimedia Enterprise APIs). Individual pages may occasionally contain unflagged copyrighted snippets pending editor removal.
- **Verification status:** `pending_review`.
- **Verified vs. Unresolved:**
  - *Verified:* Dual CC BY-SA 4.0 / GFDL license, commercial use permitted, strong Hindi + English factual coverage.
  - *Unresolved:* Whether trained LLM weights constitute a "derivative work" triggering CC BY-SA 4.0 share-alike obligations and how attribution applies to opaque weights remain legally debated.

#### 3. FineWeb-Edu (`HuggingFaceFW/fineweb-edu`)
- **Original dataset URL:** `https://huggingface.co/datasets/HuggingFaceFW/fineweb-edu`
- **Publisher & maintainers:** Hugging Face (`HuggingFaceFW` team).
- **Exact license & version:** **ODC-By v1.0** (covers Hugging Face's compilation/filtering).
- **Commercial use permissions:** **Allowed for the compilation** with attribution; **underlying web page copyright is not cleared by ODC-By**.
- **AI/ML training permissions:** Derived from Common Crawl (15T-token FineWeb filtered down to ~1.3T educational English tokens). Subject to ongoing global copyright / TDM / fair-use debate for web-scraped content.
- **Attribution requirements:** Credit Hugging Face under ODC-By v1.0.
- **Share-alike requirements:** None under ODC-By v1.0.
- **Underlying content provenance:** Common Crawl web snapshots scored by an educational quality classifier.
- **Known restrictions:** Repository license does **not** grant rights to copyrighted third-party web pages inside the crawl. Potential PII and toxic content remnants despite filtering.
- **Verification status:** `pending_review` (do **not** approve solely on the ODC-By badge).

#### 4. AI4Bharat Sangraha (`ai4bharat/sangraha`)
- **Original dataset URL:** `https://huggingface.co/datasets/ai4bharat/sangraha`
- **Publisher & maintainers:** AI4Bharat (IIT Madras).
- **Exact license & version:** **CC BY 4.0** (covers AI4Bharat's dataset package/curation).
- **Commercial use permissions:** **Allowed for the compilation** with attribution; **underlying web scrape copyright is not cleared by CC BY 4.0**.
- **AI/ML training permissions:** ~251B tokens across **22 Indic languages** (including Hindi), mixing human-verified web crawls, OCR/transcriptions, and synthetic translated Wikimedia text.
- **Attribution requirements:** Credit AI4Bharat under CC BY 4.0; upstream Wikimedia-derived subset inherits CC BY-SA obligations.
- **Share-alike requirements:** None on the outer CC BY 4.0 tag, but check Wikimedia-derived subsets individually.
- **Underlying content provenance:** Web crawls (similar to Common Crawl), OCR documents, and translated Wikimedia splits.
- **Known restrictions:** Outer CC BY 4.0 license does not override copyrights of original website owners or eliminate TDM/fair-use legal ambiguity.
- **Verification status:** `pending_review` — strongest **Hindi/Indic scale** candidate, but requires subset-level provenance review.

---

### B. Supervised Fine-Tuning (SFT) Datasets

#### 5. OpenAssistant Conversations — OASST1 (`OpenAssistant/oasst1`)
- **Original dataset URL:** `https://huggingface.co/datasets/OpenAssistant/oasst1`
- **Publisher & maintainers:** LAION and the OpenAssistant open-source project (~13,500+ volunteer contributors).
- **Exact license & version:** **Apache License 2.0**.
- **Commercial use permissions:** **Allowed.**
- **AI/ML training permissions:** **Allowed** under Apache 2.0 contributor terms.
- **Attribution requirements:** Retain Apache 2.0 copyright/license notices and note modifications if redistributing the dataset or derivatives.
- **Share-alike requirements:** **None** (permissive license).
- **Underlying content provenance:** Crowdsourced multi-turn human assistant conversation trees (161,443 messages, 461,292+ quality ratings, 10,000+ conversation trees) collected through `open-assistant.io` up to April 12, 2023.
- **Known restrictions:**
  - Provided *"as is"* without warranty.
  - May contain toxic text, bias, PII, or factual errors despite Detoxify annotations/ranking.
  - Hindi (`hi`) is present but small relative to English/Spanish/Russian/German; **Hinglish** is not a dedicated language tag.
- **Verification status:** `pending_review` — **top SFT candidate** pending internal PII/toxicity filtering check.

#### 6. Databricks Dolly-15k (`databricks/databricks-dolly-15k`)
- **Original dataset URL:** `https://huggingface.co/datasets/databricks/databricks-dolly-15k`
- **Publisher & maintainers:** Databricks.
- **Exact license & version:** **CC BY-SA 3.0 Unported**.
- **Commercial use permissions:** **Allowed** (explicitly published by Databricks for commercial LLM fine-tuning).
- **AI/ML training permissions:** **Allowed** under CC BY-SA 3.0.
- **Attribution requirements:** Credit Databricks, link to CC BY-SA 3.0, indicate modifications.
- **Share-alike requirements:** **Yes — CC BY-SA 3.0.** Requires redistributed derivative works of the dataset to share-alike.
- **Underlying content provenance:** ~15,000 English instruction/response pairs (~13.1 MB JSONL) written by Databricks employees across 7 task categories.
- **Known restrictions:**
  - English only.
  - Some closed-QA / summarization contexts reference Wikipedia passages (compatible with CC BY-SA).
- **Verification status:** `pending_review` — clean provenance, low size, good secondary English SFT source once SA obligations are accepted.

---

### C. Validation & Test Datasets
- **Strategy:** No separate unverified external benchmark is approved yet.
  - Primary pretraining `val.jsonl` (10%) and `test.jsonl` (10%) will be produced from approved pretraining sources using Bhondu AI's deduplicated deterministic `split_train_val_test()` pipeline (zero overlap guaranteed).
  - For SFT, `OpenAssistant/oasst1` provides an official held-out validation split; it remains separate from pretraining text.
- **Verification status:** `pending_review` (inherits provenance from approved parent datasets).

---

## 3. Verified Facts vs. Unresolved Legal Questions

### Verified Facts
- **Common Pile v0.1** enforces Open Definition 2.1 / public-domain curation across 30+ sources (~8 TB raw) and explicitly excludes NC/ND licenses.
- **OpenAssistant OASST1** is Apache 2.0 (permissive, commercial OK, no share-alike), crowdsourced by volunteers across 35 languages.
- **Wikimedia dumps** are dual-licensed CC BY-SA 4.0 / GFDL (commercial OK with attribution/SA).
- **Databricks Dolly-15k** is CC BY-SA 3.0 (commercial OK, employee-authored).
- **FineWeb-Edu** (ODC-By v1.0) and **AI4Bharat Sangraha** (CC BY 4.0) publish permissive outer compilation licenses, but rely heavily on web-scraped text.

### Unresolved Questions & Legal Uncertainties
1. **Do CC BY-SA / share-alike clauses attach to trained model weights?** Legal consensus is still unsettled; consult counsel before relying on CC BY-SA sources for closed/proprietary commercial weights.
2. **Outer dataset license != underlying web page copyright:** For web-crawl compilations (FineWeb-Edu, Sangraha), ODC-By / CC BY 4.0 does **not** clear copyrights of individual scraped websites.
3. **License laundering risk:** Even curated open collections (like Common Pile) acknowledge occasional metadata errors or wrongly relicensed uploads; a takedown/audit procedure is needed.
4. **PII and toxicity in crowdsourced SFT data:** OASST1 requires automated/manual filtering before production chatbot deployment.
5. **Hindi / Hinglish gap:** Common Pile v0.1 and Dolly-15k are primarily English; OASST1 has limited Hindi and no native Hinglish tag. Hindi/Hinglish coverage will need dedicated, license-verified sources (such as audited Wikimedia `hiwiki` or carefully reviewed Indic subsets).

---

## 4. Recommended Next Step
1. Start Bhondu AI's first **small, legally clean English baseline** using a single public-domain/permissive subset of **Common Pile v0.1** (e.g., `common-pile/project_gutenberg` for pretraining) paired with **OpenAssistant OASST1** (`Apache-2.0`) kept strictly separate for future SFT.
2. Perform a final human review of the chosen subset's license card, record it in a new `data/manifest.json` (copied from `data/manifest_template.json`), and mark only the reviewed subset `approved`.
3. Only after manifest validation passes (`verify_manifest_for_category`), run the Phase 9 preparation pipeline and retrain `data/tokenizer/tokenizer.json` to `8000` tokens.
