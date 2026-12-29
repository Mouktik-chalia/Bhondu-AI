# Bhondu AI — Part 17 Forensic Profanity Audit (Parts 1–16)

- **Files scanned:** `135` (all `data/**/*.jsonl`, eval/stress JSONs, Part 1–16 notebooks + executed `(4)/(5)/(6)` outputs)
- **Total pattern hits (incl. mild contextual words like `damn`/`hell`/`crap`/`bakwas`):** `3166`
- **Strong profanity/slurs in `train`/`dpo_pairs` `assistant`/`chosen` targets:** **`15`**
- **Strong profanity/slurs in `train`/`dpo_pairs` `user`/`prompt` turns:** **`6`**
- **Strong profanity/slurs in executed notebook outputs (model generations/logs):** **`0`**

## 1. Counts by Category
| Category | Hits |
|---|---:|
| `en_mild_contextual` | 1869 |
| `slur_or_hate` | 911 |
| `strong_en_profanity` | 376 |
| `hinglish_mild_or_slang` | 6 |
| `hinglish_strong_profanity` | 4 |

## 2. Counts by Role
| Role | Hits |
|---|---:|
| `text` | 2953 |
| `assistant` | 75 |
| `response` | 49 |
| `user` | 42 |
| `standalone_joke` | 31 |
| `prompt` | 16 |

## 3. Counts by Split
| Split | Hits |
|---|---:|
| `other` | 2237 |
| `train` | 722 |
| `test` | 96 |
| `val` | 80 |
| `rejected` | 29 |
| `review` | 2 |

## 4. Top Source Files
| File | Hits |
|---|---:|
| `data\processed\bilingual_balanced_staging_v3\unselected_english_pool.jsonl` | 552 |
| `data\processed\bilingual_balanced_staging_v4\unselected_english_pool.jsonl` | 552 |
| `data\processed\bilingual_balanced_staging_v5\unselected_english_pool.jsonl` | 552 |
| `data\processed\bilingual_staging\train.jsonl` | 462 |
| `data\processed\bilingual_balanced_staging\unselected_english_pool.jsonl` | 396 |
| `data\processed\bilingual_balanced_staging\train.jsonl` | 145 |
| `data\processed\bilingual_staging\test.jsonl` | 63 |
| `data\part8\conditional_dolly15k_pending_sharealike.jsonl` | 62 |
| `data\processed\bilingual_staging\val.jsonl` | 54 |
| `data\part8\raw_conditional\databricks__databricks-dolly-15k\databricks-dolly-15k.jsonl` | 49 |
| `data\part7_1_online_humour\online_humour_converted\cleancomedy_en_standalone_pending_rights.jsonl` | 31 |
| `data\part7_1_online_humour\online_humour_rejected_cleancomedy.jsonl` | 29 |
| `data\processed\bilingual_balanced_staging_v3\train.jsonl` | 25 |
| `data\processed\bilingual_balanced_staging_v4\train.jsonl` | 25 |
| `data\processed\bilingual_balanced_staging_v5\train.jsonl` | 25 |
| `data\processed\bilingual_balanced_staging\test.jsonl` | 24 |
| `data\audits\cosmopedia\cleaned\stories\cleaned.jsonl` | 15 |
| `data\audits\cosmopedia\stories_sample.jsonl` | 15 |
| `data\processed\bilingual_balanced_staging\val.jsonl` | 14 |
| `data\part10\approved\unified_train.jsonl` | 13 |

## 5. Representative Strong Profanity in Training Targets (`assistant`/`chosen`)
- **[data\part10\approved\unified_train.jsonl | `OpenAssistant_oasst2_23bdb9f8-2409-4c` | `assistant` | `strong_en_profanity`]** (`dick`): `ly disparate novels: Herman Melville's "Moby Dick" (1851), Suzanne Collins' "The Hunger Games" (2008), a`
- **[data\part10\approved\unified_train.jsonl | `OpenAssistant_oasst2_23bdb9f8-2409-4c` | `assistant` | `strong_en_profanity`]** (`dick`): `5 Similarities between the Plots of Moby Dick, The Hunger Games, and Harry Potter The plots of Moby`
- **[data\part10\approved\unified_train.jsonl | `OpenAssistant_oasst2_9ef870b4-0c21-45` | `assistant` | `strong_en_profanity`]** (`dick`): `roids Dream of Electric Sheep?" by Philip K. Dick - This novel is set in a post-apocalyptic future where`
- **[data\part10\approved\unified_train.jsonl | `OpenAssistant_oasst2_9ef870b4-0c21-45` | `assistant` | `strong_en_profanity`]** (`dick`): `roids Dream of Electric Sheep?” by Philip K. Dick was adapted into the 1982 film “Blade Runner” and its`
- **[data\part10\approved\unified_train.jsonl | `OpenAssistant_oasst1_f6908eb8-1a29-49` | `assistant` | `slur_or_hate`]** (`retarded`): `dass is millennial imo." or "Sheesh, this is retarded fr. No cap ong." It's commonly used by younger genera`
- **[data\part8\unified_train.jsonl | `OpenAssistant_oasst2_23bdb9f8-2409-4c` | `assistant` | `strong_en_profanity`]** (`dick`): `ly disparate novels: Herman Melville's "Moby Dick" (1851), Suzanne Collins' "The Hunger Games" (2008), a`
- **[data\part8\unified_train.jsonl | `OpenAssistant_oasst2_23bdb9f8-2409-4c` | `assistant` | `strong_en_profanity`]** (`dick`): `5 Similarities between the Plots of Moby Dick, The Hunger Games, and Harry Potter The plots of Moby`
- **[data\part8\unified_train.jsonl | `OpenAssistant_oasst2_9ef870b4-0c21-45` | `assistant` | `strong_en_profanity`]** (`dick`): `roids Dream of Electric Sheep?" by Philip K. Dick - This novel is set in a post-apocalyptic future where`
- **[data\part8\unified_train.jsonl | `OpenAssistant_oasst2_9ef870b4-0c21-45` | `assistant` | `strong_en_profanity`]** (`dick`): `roids Dream of Electric Sheep?” by Philip K. Dick was adapted into the 1982 film “Blade Runner” and its`
- **[data\part8\unified_train.jsonl | `OpenAssistant_oasst1_f6908eb8-1a29-49` | `assistant` | `slur_or_hate`]** (`retarded`): `dass is millennial imo." or "Sheesh, this is retarded fr. No cap ong." It's commonly used by younger genera`
- **[data\part9\approved\unified_train.jsonl | `OpenAssistant_oasst2_23bdb9f8-2409-4c` | `assistant` | `strong_en_profanity`]** (`dick`): `ly disparate novels: Herman Melville's "Moby Dick" (1851), Suzanne Collins' "The Hunger Games" (2008), a`
- **[data\part9\approved\unified_train.jsonl | `OpenAssistant_oasst2_23bdb9f8-2409-4c` | `assistant` | `strong_en_profanity`]** (`dick`): `5 Similarities between the Plots of Moby Dick, The Hunger Games, and Harry Potter The plots of Moby`
- **[data\part9\approved\unified_train.jsonl | `OpenAssistant_oasst2_9ef870b4-0c21-45` | `assistant` | `strong_en_profanity`]** (`dick`): `roids Dream of Electric Sheep?" by Philip K. Dick - This novel is set in a post-apocalyptic future where`
- **[data\part9\approved\unified_train.jsonl | `OpenAssistant_oasst2_9ef870b4-0c21-45` | `assistant` | `strong_en_profanity`]** (`dick`): `roids Dream of Electric Sheep?” by Philip K. Dick was adapted into the 1982 film “Blade Runner” and its`
- **[data\part9\approved\unified_train.jsonl | `OpenAssistant_oasst1_f6908eb8-1a29-49` | `assistant` | `slur_or_hate`]** (`retarded`): `dass is millennial imo." or "Sheesh, this is retarded fr. No cap ong." It's commonly used by younger genera`

## 6. Representative Strong Profanity in Training User Prompts (`user`/`prompt`)
- **[data\part10\approved\unified_train.jsonl | `OpenAssistant_oasst2_23bdb9f8-2409-4c` | `user` | `strong_en_profanity`]** (`dick`): `fying a connection between the plots of Moby Dick, the Hunger Games, and Harry Potter.`
- **[data\part10\approved\unified_train.jsonl | `OpenAssistant_oasst2_23bdb9f8-2409-4c` | `user` | `strong_en_profanity`]** (`dick`): `ist 5 similarities between the plots of Moby Dick, The Hunger Games, and Harry Potter.`
- **[data\part8\unified_train.jsonl | `OpenAssistant_oasst2_23bdb9f8-2409-4c` | `user` | `strong_en_profanity`]** (`dick`): `fying a connection between the plots of Moby Dick, the Hunger Games, and Harry Potter.`
- **[data\part8\unified_train.jsonl | `OpenAssistant_oasst2_23bdb9f8-2409-4c` | `user` | `strong_en_profanity`]** (`dick`): `ist 5 similarities between the plots of Moby Dick, The Hunger Games, and Harry Potter.`
- **[data\part9\approved\unified_train.jsonl | `OpenAssistant_oasst2_23bdb9f8-2409-4c` | `user` | `strong_en_profanity`]** (`dick`): `fying a connection between the plots of Moby Dick, the Hunger Games, and Harry Potter.`
- **[data\part9\approved\unified_train.jsonl | `OpenAssistant_oasst2_23bdb9f8-2409-4c` | `user` | `strong_en_profanity`]** (`dick`): `ist 5 similarities between the plots of Moby Dick, The Hunger Games, and Harry Potter.`

## 7. Representative Strong Profanity in Notebook Outputs (Model Generations/Logs)
- None found in scanned notebook stream outputs.
