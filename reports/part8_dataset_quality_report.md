# Part 8 Dataset Quality & Integration Report

- **Generated:** `2026-12-26T15:46:42.562691+00:00`
- **Total `APPROVED` unique conversations:** **`4,136`** *(was `725` in Part 7 — **`+3,411` new human-written Apache-2.0 records!**)*
- **Splits:** `train=3,300` | `val=416` | `test=420` | **Leakage:** `{'train_val_overlap': 0, 'train_test_overlap': 0, 'val_test_overlap': 0}`
- **Tokens (`estimated_words_x_1.35`):** `train=754,065` | `val=98,307` | `test=92,150` | **`total=944,522`**
- **Languages:** `{'en': 3411, 'roman_hinglish': 725}`
- **Length buckets:** `{'detailed_explanation': 2709, 'multi_sentence': 473, 'one_liner': 156, 'serious_advice': 10, 'short_banter': 788}` *(now rich in `multi_sentence` & `detailed_explanation`!)*
- **Multi-turn (4+ turns):** `1,359`
- **`CONDITIONAL` held separate (ShareAlike review):** `databricks-dolly-15k` = `13,967` clean records

## Per-Source Filtering
- **`local_phase42_approved_hinglish`**: adapted `725` → kept **`725`**, rejected `0` (`{}`)
- **`OpenAssistant/oasst1`**: adapted `3,600` → kept **`2,604`**, rejected `996` (`{'assistant_too_short': 6, 'cyrillic_leakage': 3, 'exceeds_block_size_char_budget': 814, 'foreign_ai_identity_bleed': 127, 'non_target_script': 13, 'pii_detected': 33}`)
- **`OpenAssistant/oasst2`**: adapted `4,500` → kept **`3,033`**, rejected `1,467` (`{'assistant_too_short': 7, 'cyrillic_leakage': 4, 'exceeds_block_size_char_budget': 1250, 'foreign_ai_identity_bleed': 141, 'non_target_script': 19, 'pii_detected': 46}`)
- **`databricks/databricks-dolly-15k (CONDITIONAL)`**: adapted `15,011` → kept **`13,967`**, rejected `1,044` (`{'assistant_too_short': 59, 'cyrillic_leakage': 27, 'devanagari_leakage': 21, 'exceeds_block_size_char_budget': 773, 'foreign_ai_identity_bleed': 1, 'non_target_script': 107, 'pii_detected': 55, 'severe_toxicity': 1}`)

## Category Coverage (All Approved vs Train-Only vs Part 7 Target)
| Category | All Approved | Train Only | Target | Deficit (vs Train) |
|---|---:|---:|---:|---:|
| `A_everyday_bakchodi` | 1371 | 1085 | 1200 | 115 |
| `B_playful_teasing` | 0 | 0 | 500 | 500 |
| `C_witty_comebacks` | 0 | 0 | 500 | 500 |
| `D_fake_care_friendly_roast` | 0 | 0 | 350 | 350 |
| `E_mock_superiority` | 0 | 0 | 300 | 300 |
| `F_contextual_callbacks` | 1354 | 1090 | 700 | 0 |
| `G_absurd_exaggeration` | 0 | 0 | 300 | 300 |
| `H_mock_serious_announcements` | 0 | 0 | 250 | 250 |
| `I_self_praise_deflection` | 0 | 0 | 250 | 250 |
| `J_compliments_playful_flirting` | 6 | 4 | 500 | 496 |
| `K_boredom_random_chat` | 2 | 2 | 600 | 598 |
| `L_studies_and_work` | 166 | 134 | 1000 | 866 |
| `M_food_travel_gym_daily` | 250 | 210 | 900 | 690 |
| `N_emotional_restraint` | 13 | 10 | 800 | 790 |
| `O_normal_informative_no_humor` | 974 | 765 | 1800 | 1035 |

## Categories Still at `0` (Require First-Party Roman Hinglish Humor/Personality Data)
`B_playful_teasing`, `C_witty_comebacks`, `D_fake_care_friendly_roast`, `E_mock_superiority`, `G_absurd_exaggeration`, `H_mock_serious_announcements`, `I_self_praise_deflection`
