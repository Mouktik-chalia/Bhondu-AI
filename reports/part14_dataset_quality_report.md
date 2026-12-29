# Bhondu AI — Part 14 Dataset Quality & Provenance Report

**Machine-Readable Manifest:** [part14_dataset_manifest.json](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/data/part14/part14_dataset_manifest.json)

## 1. Default Part 14 Training Sources (Approved Human-Origin Only)

- **`OpenAssistant/oasst2`** (`Apache-2.0`, `2,421` local train rows before filtering) — **APPROVED**
- **`OpenAssistant/oasst1`** (`Apache-2.0`, `296` local train rows before filtering) — **APPROVED**
- **`local_phase42_approved_hinglish`** (`first_party_reviewed`, `583` local train rows) — **APPROVED**
- **Live Kaggle fetch (approved external licenses):** `CohereLabs/aya_dataset` (`Apache-2.0`, `eng` + strict Latin-only `hin`), `allenai/qasc` (`CC-BY-4.0`), `tau/commonsense_qa` (`MIT`).
- **Key repair:** `part8` has only **`12/3,300`** rows with `>=6` messages (`part8` is heavily short-turn). Part 14 upsamples genuine multi-turn (`>=4` msgs) approved dialogues **`2×`** and strips low-entropy spam (`Got it.`, `Okay, added those.`, `noted`, `ok`, etc.).

## 2. Pending / Unverified Packs Held OFF by Default

| Pack | Rows | Status | Concrete Quality Finding |
| --- | ---: | --- | --- |
| `part13_skills_pack_v2.jsonl` | `639` | `NOT_EXTERNALLY_CLEARED_PENDING_OWNER_REVIEW` | Top duplicates freshly computed from disk: **`25× "Got it."` + `25× "Okay, added those."`** (in Part 13 repeated `3×` × `3` epochs = **225 identical 2-word gradient updates**). Excluded by default (`INCLUDE_PENDING_SKILLS_PACK=False`). |
| `part13_dpo_pairs_v2.jsonl` | `98` | `FIRST_PARTY_EXPERIMENTAL_DPO_ONLY` | Short chosen replies; Part 13 DPO regressed `INLOOP-20` `7→5/20` and `val_en` `2.447→2.451`. Excluded by default (`RUN_EXPERIMENTAL_DPO=False`). |
| `part13_teacher_generated_clean.jsonl` *(Kaggle output)* | `223` accepted / `49` rejected / `217` trained | `FORMAT_CHECKED_NOT_FACT_CHECKED` | **Discrepancy note (`223→217`):** 6 rows were dropped inside Part 13 Cell 8 `clean_record()` / `dedup_and_block()` without per-row logging; exact IDs are unavailable locally because the generated JSONL resides on Kaggle / private HF backup. Part 14 adds explicit per-row `DROP_LOG`. Excluded by default (`INCLUDE_UNVERIFIED_TEACHER_SFT=False`). |

### 8-Stage Verification Status Schema Defined for Future Teacher Data
`generated` → `parsed` → `format_checked` → `fact_checked` → `deduplicated` → `leak_checked` → `approved` | `rejected`

## 3. Separate Part 14 Local Reference KB (`memory_rag` Mode ONLY)

- File: [part14_local_knowledge_kb.jsonl](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/data/part14/part14_local_knowledge_kb.jsonl) (`72` entries, `public_domain_facts` — NASA/IUPAC/NOAA/UN/RFC/NIST/textbook references).
- Strict isolation: **Never credited to Bhondu base weights.** Refuses personal/private/live queries (`5/5` verified locally).

## 4. Leakage Verification (Freshly Computed Locally)

- `part14_stress_test_v2_varied.json` (`36` unseen turns: `Rohan`, `Kochi → Mysuru`, `beagle Toby`, `filter coffee`, `Venus`, `silver/Ag`, `CPU/GPU`, `Canada/Ottawa`, `table salt`):
  - Exact overlap vs `part8` train: **`0`**
  - Exact overlap vs `stress_test_v1`: **`0`**
  - Near-duplicate (`Jaccard >= 0.75`) vs `part8` train: **`0`**
- Conditional, quarantined-synthetic, and rejected datasets (`dolly-15k`, `lin-says`, `claire`, `smoltalk`, `simple-everyday-conversations`, `persona-chat`, `sciq`, `alpaca`, `no_robots`, `hh-rlhf`, `dailydialog`, `Hinglish-Everyday-Conversations-1M`) remain strictly excluded.
