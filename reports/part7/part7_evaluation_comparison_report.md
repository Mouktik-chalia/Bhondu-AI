# Part 7 Evaluation Comparison & `65.7%` Under-Detailed Root-Cause Report

## 1. Exact Multi-Seed / Single-Seed Historical Comparison
| Model | Source Run | Auto-Scored Passed | Malformed | SHA-256 Verified |
|---|---|---:|---:|---|
| `part3` | Part 6 single-seed stdout (recomputed) | `30 / 105 (28.57%)` | `5` | `e5ea8406fd37...` *(verified distinct on Kaggle in Part 7 Cell 7!)* |
| `part4` | Part 6 single-seed stdout (recomputed) | **`35 / 105 (33.33%)`** | **`2`** | `ac97dc867556...` *(provisional parent)* |
| `part5` | Part 6 single-seed stdout (recomputed) | `30 / 105 (28.57%)` | `4` | *Pending Cell 7 completion on Kaggle* |

- **Part 7 (`150` scenarios):** Strictly separates **`70` `auto_scored`** checks from **`80` `human_review`** scenarios (never counted as passed!).
- **Multi-seed protocol:** `[42, 123, 2026]` (mean ± std) — *no improvement may be claimed from 1 seed or 1 score.*
- **Part 7 Cell 7 partial Kaggle run (user output):** `part3` achieved `auto_acc = 0.3000 ± 0.0378` (`70` scored), `malformed = 12.67`, `factual_loss = 5.837 (ppl 342.76)`, `conv_loss = 5.9842 (ppl 397.11)`, `under_detailed = 0.735`, `SHA-256 distinctness = True`.

## 2. Root-Cause Investigation: Why Part 4's `under_detailed_rate` Was **`65.7%`**
1. **Exact denominator math:** `part7_eval_suite_150.json` puts **`34` scenarios** in the `under_detailed_rate` denominator (`multi_sentence: 20`, `detailed_explanation: 4`, `serious_advice: 10`). Across 3 seeds (`102` total evaluations), **`67 / 102 = 65.69%` (`~65.7%`)** fell below `min_words_required` (`16w` / `45w` / `30–40w`).
2. **Real root cause is training data length, NOT a buggy scorer:**
   - In **`phase42_approved` (`725` records)**, assistant replies range **`min=4, median=17, max=35` words** — **`222/725` (`30.6%`) are `<16w`**, only **`18/725` are `>=30w`**, and **`0/725` (`0.0%`) are `>=40w`!**
   - Part 4 was also evaluated with shorter `max_new_tokens=110` in Parts 4–6 and trained predominantly on concise OASST/`smoltalk`/`prosocial` replies, causing early `<|eos|>` stops on `detailed_explanation` (`min=45w`) and `serious_advice` (`min=30–40w`) prompts.
3. **Evaluator upgrade applied:** [part7_evaluation.py](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/scripts/part7_evaluation.py) now reports **per-bucket `under_detailed_rate`**, **`mean/median/p90` actual word counts**, **separate `auto_scored` vs `human_review` under-detailed rates**, and **`hit_max_tokens_rate` vs `eos_stopped_rate`** so early EOS stops are immediately distinguishable from truncation!
