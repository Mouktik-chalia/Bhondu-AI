# Phase 19 — English + Roman Hinglish Dataset Acquisition Plan

> **Date:** `2026-12-24`
> **Project:** Bhondu AI (`C:\Users\Mouktik\Desktop\LLM\bhondu-ai`)
> **Language Target (Provisional):** **70% English / 30% Roman-script Hinglish**
> **Excluded:** Devanagari-only / pure formal Hindi and unrelated Indic-language datasets.
> **Status:** Planning & research only — **no datasets downloaded, no `data/manifest.json` created, no dataset marked `approved`, no tokenizer modified, no training started.**

---

## 1. Candidate Research Matrix

### A. English Pretraining Candidates

| Dataset & Official URL | Size & Composition | License & Version | Commercial Use | AI/ML Training | Attribution / Share-Alike | Underlying 3rd-Party & PII Risks | Suitability & Storage |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **`common-pile/project_gutenberg`** (`https://huggingface.co/datasets/common-pile/project_gutenberg`) | English public-domain books + PG19 (>100 yrs old); subset of ~8 TB Common Pile v0.1 | Public Domain (U.S.); PG trademark rules on headers/footers | Allowed (raw PD text without PG trademark) | Explicitly curated for open LLM pretraining | No legal attribution on PD text; no share-alike | U.S. PD ≠ global PD; verify PG headers/footers stripped; minor metadata error risk; minimal PII | **Strongest legal posture** for starter English pretraining. Use a small subset (50–500 MB) for T4 baseline. |
| **`HuggingFaceFW/fineweb` (`sample-10BT`)** (`https://huggingface.co/datasets/HuggingFaceFW/fineweb`) | ~10B GPT-2 tokens, English web text | **ODC-By v1.0** (compilation only) | Compilation allowed; **underlying web text unverified** | Common Crawl derivatives remain legally debated | Credit Hugging Face; no SA; subject to Common Crawl ToS | Individual scraped sites retain copyrights; residual PII/toxicity possible | High modern conversational/web fluency, **requires legal review** before approval. ~27.6 GB parquet download (~2.15 GB/shard). |
| **Other `common-pile` PD / CC-BY subsets** (`https://huggingface.co/common-pile`) | Multi-GB open educational, science, and government text (English-heavy) | Open Definition 2.1 (per-subset: PD, CC-BY, CC-BY-SA, permissive OSS) | Allowed (no NC/ND admitted) | Explicitly curated for open LLM pretraining | Per-subset (CC-BY needs credit; CC-BY-SA needs SA review) | Maintainers warn of rare *license laundering*; audit each subset individually | Good supplementary English pool after per-subset review. |

### B. English Conversational Instruction-Tuning (SFT) Candidates

| Dataset & Official URL | Size & Composition | License & Version | Commercial Use | AI/ML Training | Attribution / Share-Alike | Underlying 3rd-Party & PII Risks | Suitability & Storage |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **`OpenAssistant/oasst1`** (`https://huggingface.co/datasets/OpenAssistant/oasst1`) | 161,443 messages / 10k+ trees, 35 langs (**filter to English/Roman**) | **Apache 2.0** | **Allowed** | **Allowed** | Retain Apache 2.0 notice; no share-alike | Crowdsourced *"as is"*; possible residual PII/toxicity or copy-pasted text | **Best primary SFT candidate.** Small download (<150 MB). |
| **`OpenAssistant/oasst2`** (`https://huggingface.co/datasets/OpenAssistant/oasst2`) | Larger successor (100K–1M tier), multilingual (**filter to English/Roman**) | **Apache 2.0** | **Allowed** | **Allowed** | Retain Apache 2.0 notice; no share-alike | Same crowdsourced *"as is"* PII/toxicity caveats as `oasst1` | Strong upgrade/companion SFT candidate after filtering Devanagari-only rows. |
| **`databricks/databricks-dolly-15k`** (`https://huggingface.co/datasets/databricks/databricks-dolly-15k`) | ~15,000 English instruction/response pairs (~13.1 MB JSONL) | **CC BY-SA 3.0** | **Allowed** | **Allowed** | Attribution + **Share-Alike** | Employee-authored; some contexts cite Wikipedia (SA-compatible) | Clean secondary English SFT source once SA obligations on redistributed derivatives are accepted. |
| **`HuggingFaceH4/no_robots`** (`https://huggingface.co/datasets/HuggingFaceH4/no_robots`) | ~10,000 human instructions | **CC BY-NC 4.0** | **NOT ALLOWED** | Non-commercial only | Attribution + NC | Violates Bhondu AI's commercial-compatibility policy | **REJECT / DO NOT USE.** |

### C. Roman-Script Hinglish Candidates

| Dataset & Official URL | Size & Composition | License & Version | Commercial Use | AI/ML Training | Attribution / Share-Alike | Underlying 3rd-Party & PII Risks | Suitability & Storage |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **`google-research-datasets/Hinglish-TOP-Dataset`** (`https://github.com/google-research-datasets/Hinglish-TOP-Dataset`) | 10,000 human-annotated + 170,000 synthetic (CST5) code-switched task utterances | **Apache 2.0** | **Allowed** | **Allowed** | Retain Apache 2.0 notice; no share-alike | Short command/slot-filling utterances derived from TOPv2; low PII risk | **Best legally clean Roman Hinglish starter**, though **narrow domain** (commands/tasks, not free-form chat). Small download. |
| **`Abhishekcr448/Hinglish-Everyday-Conversations-1M`** (`https://huggingface.co/datasets/Abhishekcr448/Hinglish-Everyday-Conversations-1M`) | 1M+ synthetic everyday Roman Hinglish `input`/`output` pairs | Repo badge: **MIT** | **UNVERIFIED** (depends on generator model terms) | **Requires legal review** | MIT notice on repo | **Repo MIT license does NOT automatically clear synthetic data terms** of whichever LLM generated the text | **Do NOT approve** until upstream generation model, prompts, and license compliance are verified. |
| **`festvox/cmu_hinglish_dog`** (`https://huggingface.co/datasets/festvox/cmu_hinglish_dog`) | ~2.5 MB JSON/Parquet movie dialogues (Hinglish + English) | Academic/open research hosting (verify exact license file) | **Requires legal review** | Verify upstream license | Check CMU DoG attribution terms | Derived from Wikipedia movie articles + crowdsourced turns | Useful small dialogue sample only after explicit license confirmation. |
| **Original Bhondu AI Roman Hinglish Corpus** *(recommended supplement)* | Start with 500–2,000+ original curated dialogues/sentences | Owned by Bhondu AI | **Allowed** (100% first-party) | **Allowed** | None | Zero third-party copyright risk if written originally without scraping | **Highest quality & safest legal path** for natural conversational Roman Hinglish. |

> **Explicit Rejection Rule:** Formal/Devanagari-only Hindi datasets (e.g., pure `hi` news/Wikipedia dumps, Sangraha `hi` Devanagari splits) are **excluded** and must never be substituted for Roman Hinglish.

---

## 2. Recommended Initial Corpus (Colab Free T4 Baseline)

Target a **small, fast, reproducible starter corpus** before scaling:

- **Provisional Mix:** **~70% English / ~30% Roman Hinglish** (by token count after tokenization).
- **Suggested Initial Scale (T4 baseline with `1.84M`–`13.79M` params):**
  - **Pretraining target:** **~10M–50M tokens** total (~50–250 MB cleaned UTF-8 text).
    - English (~70%, ~7M–35M tokens): small reviewed slice of `common-pile/project_gutenberg` (public-domain text only, PG headers stripped).
    - Roman Hinglish (~30%, ~3M–15M tokens): approved subset of `Hinglish-TOP-Dataset` (task utterances) + **original Bhondu AI Roman Hinglish corpus** (conversational prose & dialogues). *(If only small clean Hinglish is ready initially, accept a lower real % and report the true measured ratio honestly rather than padding with bad/unlicensed data.)*
  - **SFT target (separate pipeline):**
    - English: filtered `OpenAssistant/oasst1` (and optionally `oasst2`) keeping English/Roman-script trees with high quality scores and clean moderation flags.
    - Roman Hinglish: original curated Hinglish instruction/response turns following `data/templates/hinglish_corpus_schema.json`.
- **Storage estimate:** `< 1 GB` raw + processed JSONL + tokenizer + checkpoints — fits comfortably inside free Google Drive and local disk.

### How to Measure Actual English vs. Hinglish Distribution After Preprocessing
1. Tokenize `train.jsonl`, `val.jsonl`, and `test.jsonl` with the retrained BPE tokenizer.
2. Compute **record count %**, **character %**, and **token %** tagged by source (`en` vs. `hinglish`).
3. Run a script/Unicode check on every record confirming Devanagari character share `== 0%` (or strictly below a tiny threshold like `1%` for accidental symbols) so unwanted Hindi-script text never slips into the Roman Hinglish mix.

---

## 3. Safe Data Pipeline Integration Plan

Reuse Bhondu AI's existing `src/bhondu_ai/data/` components:
1. **Separate manifest categories (`data/manifest.json`):**
   - `pretraining_text`: English + Roman Hinglish pretraining sources (each `approved` with verified metadata).
   - `sft_conversations`: OASST1/OASST2 English + original Hinglish chat pairs (kept **strictly separate** from pretraining).
   - `validation_data` & `test_data`: held-out provenance records.
2. **Pre-split filtering & hygiene (add in a future implementation phase when approved data arrives):**
   - **Script filter:** Drop records containing Devanagari code points (`U+0900..U+097F`) above a configured threshold to prevent formal Hindi leakage.
   - **Language tagging:** Record source-level `language` (`"en"` or `"hinglish"`) and verify natural Roman Hinglish presence.
   - **PII scrubbing:** Strip emails, phone numbers, URLs with user tokens, and obvious account handles before saving processed JSONL.
   - **Exact deduplication before splitting:** Existing `deduplicate_exact()` guarantees zero train/val/test leakage.
   - **Deterministic 80/10/10 split:** Existing `split_train_val_test()` exports `train.jsonl`, `val.jsonl`, `test.jsonl`, and `metadata.json`.
3. **Original Hinglish schema template:** See [hinglish_corpus_schema.json](../data/templates/hinglish_corpus_schema.json) — **empty template only** (no fabricated conversations pretending to be human data).

---

## 4. Tokenizer Retraining Plan (`8000` Target Vocabulary)

*Do **not** modify `data/tokenizer/tokenizer.json` until the approved English + Roman Hinglish `train.jsonl` is ready.*

- **Current state:** `data/tokenizer/tokenizer.json` uses byte-level BPE with target `8000`, active vocab **`501`**, and special tokens `("<|pad|>", "<|unk|>", "<|bos|>", "<|eos|>")` at IDs `256..259`.
- **Retraining command (once approved `train.jsonl` is converted to a clean `.txt` corpus):**
  ```powershell
  python -m bhondu_ai.tokenizer.train_tokenizer --corpus data/processed/<run>/tokenizer_train.txt --output data/tokenizer --vocab-size 8000 --min-frequency 2 --seed 42
  ```
- **Post-training verification checklist:**
  1. **UTF-8 lossless round-trip:** `decode(encode(text)) == text` on English, Roman Hinglish, punctuation, numbers, emojis.
  2. **Compression / token efficiency:** Common English words (`because`, `learning`, `question`) and Roman Hinglish words (`kya`, `kaise`, `samajh`, `bhai`, `aasaan`, `chahiye`, `bohot`, `bahut`, `nahi`, `haan`) merge into 1–2 tokens rather than single bytes.
  3. **Mixed-language expressions:** Check `"Yaar, ye code run kyun nahi ho raha?"`, `"Please explain this simple mein."`, `"Kal 10:30 AM pe milte hain!"`.
  4. **Special token IDs unchanged:** `pad=256`, `unk=257`, `bos=258`, `eos=259`.
  5. **Model vocab compatibility:** `active_vocab_size <= 8000` (ideally `~8000` active tokens so embedding capacity is fully utilized).
  6. **Future SFT note:** When moving from pretraining to SFT, add `CONVERSATIONAL_SPECIAL_TOKENS = ("<|user|>", "<|assistant|>")` cleanly at that stage rather than prematurely breaking pretraining IDs.

---

## 5. Deep-Dive Evaluation: `HuggingFaceTB/cosmopedia` (All 8 Subsets)

> **Status:** `pending_review` — **not downloaded, not approved in `data/manifest.json`.**
> **Official Dataset Card:** `https://huggingface.co/datasets/HuggingFaceTB/cosmopedia`
> **Technical Blog:** `https://huggingface.co/blog/cosmopedia`
> **Dataset License:** **Apache 2.0** (covers Hugging Face's synthetic generated text release; generator model `Mixtral-8x7B-Instruct-v0.1` is also **Apache 2.0**).
> **Language:** English only (zero Roman Hinglish).

### Dataset License vs. Underlying Seed-Content Rights
- **Dataset license (`Apache 2.0`):** Grants permissive commercial use, modification, and redistribution for the *synthetically generated text files*.
- **Underlying seed-content rights (DISTINCT layer):** Cosmopedia was prompted using topic outlines/samples from third-party sources (**OpenStax**, **Khan Academy**, **wikiHow**, **Stanford courses**, **web datasets like RefinedWeb/RedPajama**, and **instruction datasets**). Apache 2.0 on Cosmopedia does **not** retroactively relicense those original seed websites (e.g., original wikiHow content uses **CC BY-NC-SA**, OpenStax typically uses **CC BY**). Whether prompting a model with topic outlines/text creates derivative rights in the synthetic output is a nuanced legal question, especially for web-scraped seeds (`web_samples_v1`/`v2`).

### Evaluation of All 8 Subsets

| Subset | Approx. Rows | Seed Source | English Pretraining Fit | Seed-Data Risk Level | Notes |
| --- | ---: | --- | --- | --- | --- |
| **`openstax`** | ~126k | OpenStax textbook outlines (open educational resources, typically CC BY) | **High** (clean, structured explanations) | **Low–Moderate** (strongest provenance among educational subsets) | Great starter educational English for a 1.84M–13.8M model. |
| **`stories`** | ~4.99M | Instruction-tuning dataset seeds | **High** (natural modern prose/dialogue rhythm) | **Moderate** (verify exact upstream seed list before approving) | Very helpful for fluency & conversational style in small models. |
| **`wikihow`** | ~179k | wikiHow topic outlines (original site is CC BY-NC-SA) | **Medium–High** (clear step-by-step instructions) | **Moderate–High** (NC-SA upstream seed source requires human legal review) | Do **not** assume clean commercial clearance without reviewing NC-SA seed risk. |
| **`khanacademy`** | ~24.1k | Khan Academy curriculum outlines | **Medium** (small; Hugging Face notes occasional math/fact hallucinations) | **Moderate** (check Khan Academy original ToS/CC terms) | Useful tiny sample, verify factual accuracy. |
| **`stanford`** | ~1.02M | Stanford course outlines | **Medium–High** (university-level concepts, may be dense for tiny models) | **Moderate** (course outline copyrights) | Good secondary subset for technical English. |
| **`auto_math_text`** | ~1.95M | Automated math seed prompts | **Low–Medium** (general chat priority; Mixtral hallucinates complex math) | **Moderate** | Skip for initial general-purpose chatbot baseline. |
| **`web_samples_v1`** | ~12.43M | RefinedWeb / web seed samples | **Medium** (broadest topic coverage, highest scale) | **Moderate–High** (inherits web-crawl seed ambiguity) | Too large in full for Colab Free T4; review small slice only if needed. |
| **`web_samples_v2`** | ~10.35M | Additional web seed samples | **Medium** (broadest topic coverage) | **Moderate–High** (inherits web-crawl seed ambiguity) | Same as `web_samples_v1`. |

### Quality, Repetition, Hallucination & Contamination Risks
- **Hallucinations (acknowledged by HuggingFaceTB):** `Mixtral-8x7B-Instruct-v0.1` introduces factual inaccuracies, especially in history and math (`auto_math_text`, `khanacademy`). Fine for learning grammar/fluency; **do not treat synthetic pretraining text as a verified factual KB** (that's what our grounded RAG store is for!).
- **Deduplication & repetition:** Authors applied MinHash deduplication (Datatrove), reporting `<1%` duplicates across prompts, though synthetic LLM prose still carries repetitive stylistic phrases (*"In the realm of..."*, *"Let's delve into..."*).
- **Contamination:** Authors ran 10-gram overlap decontamination + `difflib.SequenceMatcher` (discarding matches `> 0.5`). Still run our own exact dedup against held-out `test.jsonl`.

### Estimated Sample Sizes for Colab Free T4 (Not Downloaded)
*Full Cosmopedia is ~31M rows / ~25B tokens — far too large for Colab Free T4.*
- **Quality audit sample:** ~1,000 rows from `openstax` + ~1,000 rows from `stories` (~1–5 MB estimated parquet/JSONL) to inspect repetition, formatting, and tone before approving.
- **Starter English slice (if approved):** ~10M–30M tokens (~50–150 MB cleaned UTF-8 text) combining **`openstax`** (factual/explanatory) + a small slice of **`stories`** (fluency), leaving room for ~30% Roman Hinglish.

### Comparison: Cosmopedia vs. Project Gutenberg vs. FineWeb

| Criterion | `HuggingFaceTB/cosmopedia` (`openstax`/`stories`) | `common-pile/project_gutenberg` | `HuggingFaceFW/fineweb` (`sample-10BT`) |
| --- | --- | --- | --- |
| **Dataset license** | Apache 2.0 | Public Domain (U.S.) | ODC-By v1.0 |
| **Underlying content rights** | Synthetic Mixtral output; **seed outlines vary (OpenStax CC BY vs. wikiHow NC-SA vs. web)** | **Strongest** (PD books, strip PG trademark/headers) | **Weakest** (raw scraped web pages retain copyrights) |
| **Modern conversational English** | **Best** for small models (clean, textbook/story style) | Dated (19th/early 20th-century literary prose) | High diversity, but noisy web artifacts |
| **Roman Hinglish** | None (0%) | None (0%) | Minimal / incidental |
| **Initial T4 friendliness** | Easy via small subset (~50–150 MB) | Easy via small subset (~50–250 MB) | Heavy (~27.6 GB for `sample-10BT`) |
| **Recommended role** | **Primary modern English pretraining candidate** (`openstax` + `stories`, pending seed review) | **Safest legal fallback / supplementary English** | Defer unless legal review clears Common Crawl risk |

