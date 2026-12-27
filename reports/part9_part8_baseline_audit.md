# Part 9 — Verified Part 8 Baseline Audit

**Source artifact:** Uploaded `notebook0172fb5fdb_(10).ipynb` + `data/part8/unified_*.jsonl` + `scripts/part7_evaluation.py`

## Exact Definition of `37.0 → 4.3` Bad Outputs
- **`bad_outputs` is an exact mean COUNT out of `265` scenarios** (averaged across `3` seeds `[42, 123, 2026]`), **NOT a percentage!**
- Triggered when `detect_malformed()` emits ≥ 1 of: `empty_output`, `devanagari_script`, `tool_call_leak`, `raw_special_token`, or `prompt_echo` (length ≥ 18 chars).
- Expressed as a percentage: **`13.96%` (`37.0 / 265`) → `1.62%` (`4.3 / 265`)**!

## Verified Baseline Comparison (`265` scenarios, `140` auto-scored + `125` unscored human-review)
| Metric | `part4` (`ac97dc867556`) | `part8_best` (`1ad2652367d1`) | Delta |
|---|---:|---:|---:|
| Objective Score (`140` Qs) | `31.2% ± 2.7%` (`~44`) | **`40.0% ± 2.6%` (`~56`)** | **`+8.8%`** |
| Bad Outputs (`/265`) | `37.0` (`13.96%`) | **`4.3` (`1.62%`)** | **`-32.7` (`8.6×` better)** |
| Too Short on Detail Qs | `60.7%` | **`38.1%`** | **`-22.6%`** |
| Cut Off at `220`-Token Limit | `0.0%` | `7.5%` | `+7.5%` |
| Hinglish Test PPL | `413.9` | **`120.23`** | **`3.4×` better** |
| English Test PPL | `21.57` | **`15.91`** | **`-5.66` (no forgetting)** |

## Training Trace & Why Part 9 Starts from V4 (`33.7M`)
- `part8_best` trained `295` steps (`val 3.527 → 3.071`, `955,146` exact ByteBPE train tokens), proving the `OASST1+2` + `phase42` balanced recipe works.
- Part 8's Kaggle Draft Session expired overnight without a Saved Version, so **Part 9 removes all Part 4 dependencies** and cleanly warm-starts from the verified safe **`bhondu_v4_best.pt` (`33.7M`)** checkpoint!
