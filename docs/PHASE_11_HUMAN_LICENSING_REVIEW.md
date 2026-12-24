# Phase 11 — Final Human Licensing Review Packet

> **Review Date:** `2026-12-24`
> **Project:** Bhondu AI (`C:\Users\Mouktik\Desktop\LLM\bhondu-ai`)
> **Status:** **Prepared for human sign-off — NO dataset is marked `approved` in `data/manifest.json`.**
> **Governance Policy:** [DATASET_LICENSING.md](DATASET_LICENSING.md) | Candidate overview: [DATASET_CANDIDATES.md](DATASET_CANDIDATES.md) | Manifest schema: [manifest.py](../src/bhondu_ai/data/manifest.py)

---

## 1. `common-pile/project_gutenberg` (Pretraining Candidate)

### Official Source & License Documents
- **Hugging Face Dataset Card:** `https://huggingface.co/datasets/common-pile/project_gutenberg`
- **Common Pile Paper:** `https://arxiv.org/abs/2506.05209` (*"The Common Pile v0.1: An 8TB Dataset of Public Domain and Openly Licensed Text"*)
- **Upstream Source — Project Gutenberg License & Trademark Policy:** `https://www.gutenberg.org/policy/license.html`
- **Upstream Source — Project Gutenberg Terms of Use:** `https://www.gutenberg.org/policy/terms_of_use.html`

### Short Official Excerpt
From the `common-pile/project_gutenberg` dataset card:
> "We use all books that are 1) English and 2) marked as in the Public Domain according to the provided metadata. Additionally, we include any books that are part of the PG19 dataset, which only includes books that are over 100 years old."

### Verified Facts
- **License name & version:** No single copyright license governs the underlying books — texts are selected as **Public Domain (primarily U.S. public domain)**. Project Gutenberg's own wrapping headers/footers and branding are governed by the **Project Gutenberg License** and registered trademark rules.
- **Commercial use:**
  - *Underlying public-domain text (without Project Gutenberg trademark/headers/footers):* Permitted in the U.S.
  - *Verbatims retaining the "Project Gutenberg" trademark:* Commercial distribution requires permission or compliance with PGLAF trademark/royalty terms.
- **AI/ML training:** Common Pile v0.1 explicitly curates this subset for open LLM pretraining (used to train Comma v0.1). Neither Project Gutenberg's public-domain status nor Common Pile's curation policy prohibits AI/ML training.
- **Attribution requirements:** None legally required for clean public-domain text in the U.S. (though attribution to the Common Pile curators is good scholarly practice, and Project Gutenberg **prohibits** implying endorsement or using its trademark commercially without permission).
- **Share-alike obligations:** **None** on public-domain texts.
- **Coverage (compilation vs. individual records):** Selection targets individual books marked Public Domain in metadata plus PG19 (>100 years old). Common Pile maintainers separately disclose that upstream metadata errors or *license laundering* can occasionally occur across large aggregated corpora.
- **Privacy / personal data:** Historical literary works (typically >100 years old or public domain); minimal modern PII risk compared to web crawls or crowdsourced chats.
- **Redistribution & derivative datasets:** Clean public-domain text can be freely modified, split, and redistributed **without** Project Gutenberg branding, headers, or footers.

### Unresolved Legal Questions
1. **Non-U.S. copyright status:** Project Gutenberg metadata primarily reflects **U.S. public-domain status**. Some books in the U.S. public domain may still be protected in other jurisdictions (e.g., countries with life + 70 years or other statutory terms).
2. **Header/footer stripping verification:** We have not downloaded any files to verify whether every single Project Gutenberg header, footer, and trademark notice was completely stripped by `common-pile/project_gutenberg`.
3. **Metadata error spot-check:** Relying solely on upstream metadata does not guarantee 0% misclassified books across the full dataset.

### Interpretation / Inference *(not legal advice)*
- This is likely the **lowest-risk English pretraining candidate** currently shortlisted, provided we (a) confirm we use only the text without invoking the Project Gutenberg trademark and (b) acknowledge potential non-U.S. copyright edge cases if distributing globally or commercially.

---

## 2. `OpenAssistant/oasst1` (Supervised Fine-Tuning Candidate)

### Official Source & License Documents
- **Hugging Face Dataset Card:** `https://huggingface.co/datasets/OpenAssistant/oasst1`
- **Official Paper:** `https://arxiv.org/abs/2304.07327` (*"OpenAssistant Conversations — Democratizing Large Language Model Alignment"*)
- **License Text:** Apache License 2.0 — `https://www.apache.org/licenses/LICENSE-2.0`
- **Contributor Attribution List:** `https://open-assistant.io/contributors`

### Verified Facts
- **License name & version:** **Apache License 2.0**.
- **Commercial use:** **Permitted** under Apache 2.0 ("perpetual, worldwide, non-exclusive, no-charge, royalty-free" license to use, modify, reproduce, and distribute).
- **AI/ML training:** Released explicitly to train/align LLMs (SFT and RLHF). Apache 2.0 imposes no restriction against AI/ML training.
- **Attribution requirements:** If redistributing the dataset or derivative datasets, include the Apache 2.0 license text, preserve copyright/NOTICE notices, and indicate modifications made.
- **Share-alike obligations:** **None** (permissive license).
- **Coverage (compilation vs. individual records):** Both the repository code (LAION-AI/Open-Assistant) and the `OpenAssistant/oasst1` dataset corpus are released under Apache 2.0.
- **Contributor terms & third-party content:**
  - Crowdsourced globally from 13,500+ volunteers via `open-assistant.io` with the stated purpose of building an open public dataset.
  - Because prompts and replies are user-authored, individual records could theoretically contain third-party quoted text submitted by volunteers without independent copyright auditing.
- **Privacy / personal data:**
  - Account identities are omitted/anonymized in the public release (`user_id` fields are internal/hashed rather than raw user identities).
  - The dataset includes automated toxicity scores (Detoxify) and human-moderation evaluation flags (including `pii`, `spam`, `hate_speech`), **but** is explicitly provided *"as is"* without warranty.
- **Redistribution & derivative datasets:** Permitted under Apache 2.0 with required notices.

### Unresolved Legal Questions
1. **Individual volunteer copy-paste risk:** Apache 2.0 licensing by LAION/OpenAssistant relies on contributors actually holding rights to what they typed. There is no guarantee zero volunteers pasted copyrighted text into prompts or responses.
2. **Residual PII / toxic content:** Even with Detoxify and moderation flags, human-written chat data can retain incidental PII, bias, or unsafe text; filtering must be applied before production deployment.
3. **Hindi / Hinglish coverage gap:** Hindi (`hi`) is a small fraction of `oasst1` and Hinglish is not a dedicated language tag.

### Interpretation / Inference *(not legal advice)*
- `OpenAssistant/oasst1` is **one of the cleanest open SFT datasets available**, with explicit permissive Apache 2.0 terms and no share-alike trap. For Bhondu AI's learning/prototyping stage, it is a strong candidate once you accept standard *"as is"* crowdsourced-data caveats and plan to filter flagged rows (`pii`, `spam`, high toxicity) during preparation.

---

## 3. Final Human Decision Table

*(Per Phase 11 rules, **no row is marked `approved` in `data/manifest.json` yet** — this table summarizes readiness for your personal sign-off.)*

| Dataset | Intended Role | Recommendation Category | Summary Rationale | What You Must Personally Review Before Approving |
| --- | --- | --- | --- | --- |
| **`common-pile/project_gutenberg`** | Pretraining (English only) | **Suitable for human approval** *(after trademark & jurisdiction check)* | Public-domain books curated explicitly for open LLM training; no NC/ND; no share-alike on PD text. | Confirm your target jurisdiction (U.S. vs. global copyright terms), confirm you will not use the "Project Gutenberg" trademark commercially, and decide whether to verify header/footer stripping on a small sample after approval. |
| **`OpenAssistant/oasst1`** | Supervised Fine-Tuning (SFT, multilingual / EN-heavy) | **Suitable for human approval** *(after PII/safety policy acceptance)* | Official Apache 2.0 license; commercial use allowed; no share-alike; built specifically for LLM alignment. | Confirm you accept the Apache 2.0 *"as is"* warranty disclaimer, plan to filter rows flagged for `pii`/`spam`/toxicity before deployment, and retain Apache 2.0 attribution if redistributing derived datasets. |
| **`common-pile` non-PD subsets** (e.g., CC BY-SA components) | Pretraining | **Requires further verification** | Share-alike and attribution implications on model weights remain legally unsettled. | Audit each subset's exact license individually before adding any non-PD subset to `data/manifest.json`. |
| **`FineWeb-Edu` / `Sangraha` (full web-crawl)** | Pretraining | **Requires further verification** | Outer compilation license (ODC-By / CC BY 4.0) does not clear third-party web-page copyrights. | Do not approve solely on the Hugging Face badge; evaluate web-crawl / TDM risk in your jurisdiction first. |
| **Unverified / NC / ND datasets** | Any | **Reject / do not use** | Violates Bhondu AI's licensing policy ([DATASET_LICENSING.md](DATASET_LICENSING.md)). | Keep rejected / do not add to `data/manifest.json`. |

---

## 4. Exact Human Approval Checklist

Before creating `data/manifest.json` and changing `approval_status` from `pending_review` to `approved`:
- [ ] Read the `common-pile/project_gutenberg` dataset card and Project Gutenberg's License/Trademark Policy (`gutenberg.org/policy/license.html`).
- [ ] Decide whether Bhondu AI is strictly U.S.-aligned or global commercial, and document any jurisdiction restriction in `restrictions`.
- [ ] Read the `OpenAssistant/oasst1` dataset card and Apache 2.0 license text (`apache.org/licenses/LICENSE-2.0`).
- [ ] Confirm PII/toxicity filtering rules for `OpenAssistant/oasst1` before SFT use.
- [ ] Copy `data/manifest_template.json` to `data/manifest.json`, fill in the verified URLs/dates/notes, and explicitly set `approval_status` yourself.
