# Part 8 Evaluation Report & Baseline

- **Part 8 Eval Suite:** [part8_eval_suite_260.json](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/data/part8_eval_suite_260.json) — **`265` independent scenarios** across **`15` dimensions** (`140` `auto_scored`, `125` `human_review`, `117` Roman Hinglish, `148` English, `0` internal duplicates, `0` overlap vs all `4,136` unified records).
- **Verified Multi-Seed Baseline (Part 7 Kaggle Run, 150-scenario suite, `[42, 123, 2026]`):**
  - `part3`: `30.0% ± 3.8%` | `mal=12.7` | `under-det=73.5%` | `Hinglish PPL 352 / 455`
  - **`part4` (parent)**: **`31.9% ± 3.3%`** | `mal=12.7` | **`under-det=65.7%`** | `Hinglish PPL 352 / 455`
  - `part5`: `29.5% ± 0.8%` | `mal=10.3` | `under-det=68.6%` | `Hinglish PPL 352 / 455`
  - `part6_best`: `21.4% ± 5.0%` | **`mal=1.3`** | `under-det=88.2%` | **`Hinglish PPL 94.6 / 115.4`**
- **New Part 8 checkpoint evaluation:** **NOT RUN YET** (no Part 8 GPU training executed; `0` optimizer steps).
