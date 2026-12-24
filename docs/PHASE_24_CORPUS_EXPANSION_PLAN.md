# Phase 24 — English Corpus Expansion & Roman Hinglish Data Strategy

> **Date:** `2026-12-24`
> **Project:** Bhondu AI (`C:\Users\Mouktik\Desktop\LLM\bhondu-ai`)
> **Target Languages:** English (primary) + Natural Roman-script Hinglish (secondary; **no Devanagari Hindi substitution**)
> **Environment:** Commercial-intended, Google Colab Free NVIDIA T4 (16 GB VRAM)
> **Status:** Research & planning only — **no datasets downloaded, no `data/manifest.json` modified, no dataset approved, no training started.**

---

## 1. Current Cleaned Audit Corpus (Exact Measured Size)

Computed directly from `data/audits/cosmopedia/cleaned/{openstax,stories}/cleaned.jsonl` *(audit/sample stage only — not approved)*:

| Subset | Accepted Samples | Words | Characters | HF-Reported Tokens | Est. Tokens (`chars / 4`) | Language Share |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| **`openstax`** *(cleaned)* | `906` | `501,415` | `3,444,212` | `769,967` | `~861,053` | 100% English |
| **`stories`** *(cleaned)* | `995` | `429,226` | `2,721,120` | `592,255` | `~680,280` | 100% English |
| **Total Current Sample** | **`1,901`** | **`930,641`** | **`6,165,332`** | **`1,362,222`** | **`~1,541,333`** | **100% EN / 0% Hinglish** |

> **Gap:** `1.36M` tokens is suitable only for a **pipeline smoke test**, not a useful chatbot, and currently contains **0%** Roman Hinglish.

---

## 2. Ranked Shortlist — English Pretraining Datasets

*(Separate from SFT instruction datasets. No dataset is marked approved here.)*

| Rank | Dataset | License & Commercial Use | Source-Level & Synthetic Risks | Colab Free T4 Fit | Recommended Order |
| :---: | --- | --- | --- | --- | :---: |
| **1** | **`common-pile/project_gutenberg`** | Public Domain (U.S.); **Commercial OK** without PG trademark/headers | Strongest source-level clarity. U.S. PD ≠ global PD; strip headers/footers. Dated literary English. | Stream 50–200 MB slice | **1st (legally cleanest baseline)** |
| **2** | **`common-pile/uspto` / `pressbooks`** | USPTO: U.S. gov Public Domain. Pressbooks: open CC licenses (mostly CC BY / CC BY-SA) — **Commercial OK** per subset | Patent prose is technical; Pressbooks is modern educational English. Check SA subsets individually. | Stream 50–200 MB slice | **2nd (modern clean open text)** |
| **3** | **`HuggingFaceTB/cosmopedia` (`openstax`)** | Apache 2.0 (dataset & Mixtral generator) | **Synthetic text**; seed outlines are OpenStax (typically CC BY). Needs Phase 23 cleaning (`90.6%` retention). Occasional Mixtral hallucinations. | Stream 100–250 MB slice | **3rd (best readability for tiny models)** |
| **4** | **`common-pile/peS2o`** | Filtered open-access papers (CC BY subset) — **Commercial OK** with attribution | Academic density; high factual rigor, low conversational style. | Stream small slice | **4th (supplementary technical EN)** |
| **5** | **`common-pile/stackexchange`** | CC BY-SA — **Commercial OK** with attribution & SA | Great Q&A style; **CC BY-SA share-alike implications on weights unresolved**. | Stream small slice | **5th (after SA review)** |
| **6** | **`HuggingFaceTB/cosmopedia` (`stories`)** | Apache 2.0 (dataset & Mixtral generator) | **Synthetic text**; seeds are **`ultrachat` + `openhermes2.5`** (separate legal review required). Heavy AI tropes. | Stream 100–200 MB slice | **6th (after seed review)** |
| **7** | **`HuggingFaceFW/fineweb` (`sample-10BT`)** | ODC-By v1.0 (compilation only) | **Weakest source-level clearance** (Common Crawl scraped pages retain copyrights). | ~27.6 GB (heavy for free T4) | **Defer** |

---

## 3. Separate English Instruction / Conversation (SFT) Shortlist

*(Kept strictly separate from pretraining corpora under `sft_conversations` in `data/manifest.json`.)*

| Rank | Dataset | License & Commercial Use | Risks | Size |
| :---: | --- | --- | --- | --- |
| **1** | **`OpenAssistant/oasst1`** | **Apache 2.0 — Commercial OK**, no SA | Crowdsourced *"as is"*; filter PII/toxicity & Devanagari-only rows | `< 150 MB` |
| **2** | **`OpenAssistant/oasst2`** | **Apache 2.0 — Commercial OK**, no SA | Same crowdsourced *"as is"* caveats as `oasst1` | Moderate (filter EN/Roman) |
| **3** | **`databricks/databricks-dolly-15k`** | **CC BY-SA 3.0 — Commercial OK** | Share-alike obligations on redistributed derivatives | `~13.1 MB` |
| **4** | **`allenai/tulu-3-sft-mixture`** | **ODC-By-1.0 outer license** | **Mixed constituent subsets** (some carry NC or third-party constraints!) — **do NOT approve whole mixture blindly** | `~1.41 GB` parquet |
| **✗** | **`HuggingFaceH4/no_robots`** | **CC BY-NC 4.0** | **Non-commercial only — REJECT** | ~10k rows |

---

## 4. Original Roman Hinglish Corpus Strategy (Zero Devanagari Substitution)

Because clean, commercially-cleared, natural **Roman-script Hinglish** conversational corpora are scarce (and MIT badges on synthetic scraped/LLM repos do **not** clear generator-model terms), **first-party original data** is the safest and highest-quality path.

### Target Categories (Use `data/templates/hinglish_corpus_schema.json`)
1. **Everyday conversations (30%):** greetings, plans, small talk, humor, polite refusals, clarifications.
2. **Explanations (20%):** simple concept breakdowns (*"ye basically kaise kaam karta hai"*).
3. **Q&A pairs (20%):** direct concise answers mixing natural English terms with Roman Hindi grammar.
4. **Indian everyday contexts (15%):** travel, food, college/office, festivals, weather, daily life (no PII).
5. **Technical & educational discussions (15%):** coding, Python, AI/ML basics, study tips in natural Hinglish.

### Quality & Hygiene Rules
- **Script guard:** reject rows with Devanagari characters (`U+0900..U+097F`) unless explicitly flagged as a special edge test.
- **Provenance:** every record carries `id`, `source`, `language="hinglish"`, `script="latin"`, `license_name`, `created_by`, `created_at`, and `messages`.
- **No fabricated attribution:** never label AI-generated or synthetic drafts as third-party human data; disclose provenance honestly.
- **Optional supplementary open source:** `google-research-datasets/Hinglish-TOP-Dataset` (`Apache-2.0`, 10k human + 170k synthetic task utterances) for short command/intent diversity only.

---

## 5. Realistic Corpus Size Targets (Colab Free T4)

| Stage | Target Tokens | Approx. Cleaned UTF-8 Text | Suggested Mix (Provisional) | Purpose |
| --- | ---: | ---: | --- | --- |
| **Stage 1 — Initial Experiment** | **~5M–10M** | ~25–50 MB | ~80% EN / ~20% Roman Hinglish *(honest actual ratio)* | End-to-end training loop, loss drop, tokenizer verification, Colab T4 benchmark (`1.84M` params). |
| **Stage 2 — First Useful Training Run** | **~30M–80M** | ~150–400 MB | **~70% EN / ~30% Roman Hinglish** | Meaningful baseline fluency (`13.79M` params from `base.yaml`, `ctx=256–512`, FP16 on T4) + RAG integration. |
| **Stage 3 — Future Expansion** | **~150M–500M+** | ~0.75–2.5 GB | **~70% EN / ~30% Roman Hinglish** | Stronger generalization (`~30M`+ model, SDPA, `ctx=1024`, multi-session Drive checkpoint resume). |

---

## 6. Recommended Acquisition Order

1. **Human-approve `common-pile/project_gutenberg`** (clean U.S. PD English starter slice) and optionally **`common-pile/pressbooks`** / **`uspto`**.
2. **Complete legal seed review** of **`cosmopedia/openstax`** (and separately `cosmopedia/stories`).
3. **Begin collecting original Roman Hinglish** records under `data/templates/hinglish_corpus_schema.json` (plus evaluate `Hinglish-TOP-Dataset` Apache-2.0 task utterances).
4. **Separately review `OpenAssistant/oasst1` (and `oasst2`)** for future SFT (`sft_conversations`), filtering out Devanagari-only rows and flagged PII/toxicity.
5. **Only after approval in `data/manifest.json`:** run `prepare_data` (80/10/10 split), retrain `data/tokenizer/tokenizer.json` to `8000` active tokens, verify actual EN/Hinglish token %, and run `scripts/train.py` dry-run.
