# Phase 32 — Roman Hinglish Data Source Research

> **Date:** `2026-12-24`
> **Project:** Bhondu AI (`C:\Users\Mouktik\Desktop\LLM\bhondu-ai`)
> **Mode:** Research only — **no external Hinglish dataset downloaded or approved in `data/manifest.json`.**

| Dataset | Source / Script | Size & Content Type | License & Commercial Use | Classification | Risks & Rationale |
| --- | --- | --- | --- | :---: | --- |
| **`google-research-datasets/Hinglish-TOP-Dataset`** | Google Research (GitHub), Roman Hinglish | `10k` human + `170k` synthetic task utterances | **Apache 2.0** (commercial allowed) | **Potentially usable** | Narrow command/slot-filling domain (not open chat), cleanest external license. |
| **`Abhishekcr448/Hinglish-Everyday-Conversations-1M`** | Hugging Face, Roman Hinglish | `1M+` synthetic `input`/`output` pairs | Repo badge **MIT** | **Needs legal review** | MIT repo badge does **not** clear upstream generator LLM terms. |
| **`festvox/cmu_hinglish_dog`** | CMU / OpenDataLab, Roman Hinglish + EN | `~2.5 MB` movie dialogues | Academic/research hosting | **Needs legal review** | Derived from Wikipedia/CMU DoG; verify exact commercial license. |
| **`PHINC`** | Community HF mirrors (`veezbo/phinc`), Roman Hinglish | `13,738` social-media sentences | Conflicting mirrors (**CC BY 4.0** vs. **CC BY-NC 4.0**) | **Needs legal review** | Social-media/Twitter provenance + conflicting mirror license tags. |
| **`LinCE` / `GLUECoS`** | Academic benchmarks, Roman code-mixed | Task/eval benchmarks (NER/POS/sentiment/QA) | Mixed constituent licenses | **Needs legal review** | Designed for evaluation, not general chat pretraining; audit each sub-corpus. |
| **`L3Cube-HingCorpus`** | IIT/L3Cube (HF), Roman Twitter | `52.93M` sentences / `1.04B` tokens | **CC BY-NC-SA 4.0** | **Non-commercial only** | Non-commercial clause prohibits commercial training. |
| **Devanagari-only Hindi corpora** *(e.g. pure `hi` dumps)* | Various | Devanagari script | Various | **Rejected** | Violates Roman-script Hinglish target. |
| **First-party synthetic pilot** (`pilot_500` + `pilot_5000`) | Bhondu AI local composer | `5,500` records (template-composed) | First-party synthetic (`pending_review`) | **Potentially usable** *(pipeline/baseline)* | Zero 3rd-party copyright/PII risk, **but** low vocabulary diversity (`TTR=0.00431`). |
