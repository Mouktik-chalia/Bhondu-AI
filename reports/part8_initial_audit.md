# Part 8 Initial Audit of Part 7 (Recomputed from Actual Execution & Disk)

- **Generated:** `2026-12-26T15:42:00.955971+00:00`
- **Source of truth executed notebook:** `notebook0172fb5fdb_(8).ipynb` (`11` cells, **`0` errors**)
- **Approved dataset verified:** **`725`** (`train=583, val=71, test=71`), **`0` duplicates, `0` leakage**, **`77/77` `multi_turn` clean-split (`bleed=0`)**
- **Assistant word-count bottleneck:** `min=4`, `median=17`, `p90=25`, `max=35`, **`>=40 words: 0 / 725`!**
- **Empty categories (`after=0`):** `7` -> `['B_playful_teasing', 'C_witty_comebacks', 'D_fake_care_friendly_roast', 'E_mock_superiority', 'G_absurd_exaggeration', 'H_mock_serious_announcements', 'I_self_praise_deflection']`
- **Pending human review:** `90` Part 7 seeds (`QUARANTINED`)
- **Target vs approved:** `725 / 9,950` (`9,225` deficit)
- **Part 7 readiness & training:** **`BLOCKED`**, **`0` optimizer steps executed**, no Part 7 checkpoint created.

## Verified 4-Model Multi-Seed (`[42, 123, 2026]`) Benchmark — All SHA-256 Distinct
| Model | Auto-Acc (`70` scored) | Malformed (`/150`) | Under-Detailed | Hit Max-Tok | Hinglish Factual PPL | Hinglish Conv PPL |
|---|---:|---:|---:|---:|---:|---:|
| `part3` | 30.0% ± 3.8% | 12.67 | 73.5% | 0.0% | 351.9 | 454.9 |
| `part4` | 31.9% ± 3.3% | 12.67 | 65.7% | 0.0% | 351.8 | 454.8 |
| `part5` | 29.5% ± 0.8% | 10.33 | 68.6% | 0.2% | 351.9 | 455.1 |
| `part6_best` | 21.4% ± 5.0% | 1.33 | 88.2% | 0.0% | 94.5 | 115.4 |

## Key Engineering Takeaway Driving Part 8
- **`part4` is the confirmed strongest parent (`31.9%`, lowest under-detailed `65.7%`).**
- **`part6_best` proved 80.9M learns Roman Hinglish dramatically (`ppl 352→95`, `mal 12.7→1.3`)**, **but forgot English (`31.9%→21.4%`) and got shorter (`65.7%→88.2%`)** because `phase42` lacked English replay and `>=40`-word explanations!
- Part 8 therefore discovers real, rights-auditable **English + Roman Hinglish** datasets across general conversation, instruction following, factual QA, long-form explanations, safety/boundaries, and humour — **plus** repairs category mapping, expands eval to **`260` scenarios**, and builds a **5-stage training pipeline + interactive multi-turn chat demo**.
