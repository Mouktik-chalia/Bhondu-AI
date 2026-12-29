# Bhondu AI — Part 12 Dataset Quality & Rights Report

**Generated:** `2026-12-27` | **Manifest:** [part12_dataset_manifest.json](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/data/part12/part12_dataset_manifest.json)
**Focus Mode:** `ENGLISH_FIRST_WITH_LIGHT_ROMAN_HI_RETENTION` (`~90%` English gradient, `~280` approved Roman Hinglish retention slice, **zero Devanagari**).

## 1. Approved Human-Origin External Sources (Non-NC, Non-SA, Verified READMEs)
| Source | License | Origin | Part 12 Role | Verified Cap / Local Count |
| --- | --- | --- | --- | --- |
| `OpenAssistant/oasst2` | `apache-2.0` | Human crowdsourced | Multi-turn EN core (de-clichéd) | `2,421` train rows (local `part8`) |
| `OpenAssistant/oasst1` | `apache-2.0` | Human crowdsourced | Multi-turn EN core (de-clichéd) | `296` train rows (local `part8`) |
| `local_phase42_approved_hinglish` | `first_party_reviewed` | Human-reviewed Phase 42 | Light Roman HI retention (`~8–10%`) | `583` pool (`280` S1 / `140` S2 cap) |
| `CohereLabs/aya_dataset` (`eng`) | `apache-2.0` | Human crowdsourced/expert | English Q&A & instructions (deduped) | Live fetch cap `2,200` on Kaggle |
| `allenai/qasc` | `cc-by-4.0` | Human crowdsourced science QA | Open-ended fact + 2-step reasoning (`fact1+fact2+combinedfact`) | Live fetch cap `1,800` on Kaggle |
| `tau/commonsense_qa` | `mit` | Human crowdsourced | Option-selection instruction following | Live fetch cap `600` on Kaggle |
| `lin-says/everyday-english-conversations` | `cc-by-4.0` | Real-life everyday dialogues | Natural greetings & small talk | Live fetch cap `900` on Kaggle |

## 2. First-Party Engineering Packs (Separated for Provenance Transparency)
*Explicitly marked `assistant_drafted_first_party_pending_owner_review` — **NOT** silently mixed as external human-origin data.*
- [part12_anchors_en.jsonl](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/data/part12/part12_anchors_en.jsonl): **`138` rows** (`factual_qa=30`, `explanation=25`, `output_formatting=28`, `context_retention=15`, `honesty_uncertainty=20`, `casual_conversation=6`, `empathy_support=6`, `roman_hinglish=8`). `0` `**bold**`, `0` Devanagari, `0` overlap vs `EN-20` & `Eval-210`.
- [part12_dpo_pairs_en.jsonl](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/data/part12/part12_dpo_pairs_en.jsonl): **`60` real-failure preference pairs** (derived from actual Part 9/10/11 failures & generalized parallel phrasing). `0` `**bold**` in `chosen`, `0` overlap vs `EN-20` & `Eval-210`.

## 3. Strictly Excluded Sources (Provenance & Legal Hygiene)
- **Synthetic excluded by default (`INCLUDE_SYNTHETIC_DATASETS = False`):**
  - `AIMadeSimpleResearch/simple-everyday-conversations` (`apache-2.0`, `gemma-4-26b-a4b-it` synthetic)
  - `3nesdeniz/english-daily-dialogues-10k` (`cc-by-4.0`, deterministic synthetic)
- **Conditional held separate (pending ShareAlike / ToS review):**
  - `databricks/databricks-dolly-15k` (`cc-by-sa-3.0`, `13,967` rows locally)
  - `allenai/ai2_arc` (`cc-by-sa-4.0`), `google-research-datasets/nq_open` (`cc-by-sa-3.0`), `wikimedia/wikipedia` (`cc-by-sa-3.0/gfdl`), `bhondu_part11_clean_480_qa` (`user_submitted_batch_qa`)
- **Rejected:**
  - `awsaf49/persona-chat` & `google/Synthetic-Persona-Chat` (first-person roleplay confusion in Part 11)
  - `allenai/sciq` (`CC-BY-NC-3.0`), `tatsu-lab/alpaca` (`CC-BY-NC-4.0`), `HuggingFaceH4/no_robots` (`CC-BY-NC-4.0`)
  - `Anthropic/hh-rlhf` (README forbids SFT dialogue training)
  - `google-research-datasets/taskmaster1` & `taskmaster2` (legacy Python loading script unsupported in HF `datasets >= 3.x`)

## 4. Measured Local Cleaning Run on `data/part8/unified_train.jsonl`
Exact Cell 5 cleaner executed locally via [validate_part12.py](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/scripts/validate_part12.py):
- Kept: **`3,291 / 3,300`**
- `bold_stripped`: **`110`** (`0` remaining!)
- `cliche_or_disclaimer_drop`: **`9`** (surgical drop of `"I'm sorry to hear that"` / `"as an AI language model"` / misinfo lectures while keeping genuine contextual apologies!)
- Remaining Devanagari: **`0`**
- Exact ByteBPE token counts for the combined live HF + base + anchor pool are computed live in Kaggle Cell 5 (this Windows host lacks `torch`/`datasets`).

## 5. Shortfall Note
- Category **Roman Hinglish** remains intentionally capped (`~280` retention rows) until V2 bilingual `16K` tokenizer; first-party human-reviewed English casual/empathy/format volume (`138` anchors) is compact — **conditional human `databricks-dolly-15k` (`13,967` rows) is the biggest legal unlock if ShareAlike review is approved in the future.**
