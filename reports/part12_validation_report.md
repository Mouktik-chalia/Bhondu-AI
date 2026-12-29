# Bhondu AI — Part 12 Local Validation Report

- **Validator Script:** [validate_part12.py](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/scripts/validate_part12.py)
- **Builder Script:** [build_part12_notebook.py](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/scripts/build_part12_notebook.py)
- **Result:** **`PASS=34 | FAIL=0`** (pure-Python local environment: Windows, Python `3.11.9`)

## Verified Checks (PASS)
- Notebook JSON valid: `1` markdown + `12` code cells (`417,521` B), zero empty cells, all `12` cells AST-valid, all `[DONE]` markers present.
- Safety audits: `0` occurrences of `weights_only=False` or `strict=False`, `0` hardcoded `hf_` tokens, `persona-chat` / `awsaf49` absent from Cell 5 fetch code, `INCLUDE_SYNTHETIC_DATASETS = False`.
- Bug fixes confirmed in generated `.ipynb`: `RUN_MODE="TRAIN"`, `RUN_TRAINING=True`, Cell 1 `HF_TOKEN` load, `GPU_CC[0] >= 8` T4 guard, `.reshape(-1)` in Cells 4 & 6, `generate_kv()` + `max_kv_diff` equivalence test, `dpo_candidate` registered in `checkpoint_manifest.json`, real `p12_eval.check_spec` inside Cell 9 Decoding Sweep.
- Data & leakage verified: `EN-20 = 20`, `Eval-210 = 210` across `14` categories (`151` auto-scored + `59` human-review), `anchors = 138`, `dpo = 60`, `0` overlap vs `EN-20` & `Eval-210`.
- Exact Cell 5 cleaner executed against real `data/part8/unified_train.jsonl`: `3,291 / 3,300` kept, `110` bold stripped (`0` remaining), `9` clichés/disclaimers dropped, `0` Devanagari.
- Evaluator calibration verified:
  - Actual executed Part 11 `best.pt` replies re-scored: **`5/20 (25.0%)`** (`hallucinations=12`, `cliches=6`) — matches manual human audit vs old misleading `19/20 clean`.
  - Ideal reference answers: **`20/20 (100.0%)`**, `0` failures.
  - JSON validator unit test: PASS.
- Tokenizer JSON check (`C:\Users\Mouktik\Downloads\tokenizer_8k.json`): `4 + 256 + 7932 = 8192`.
- Historical notebooks (`Part 9`, `Part 10`, `Part 11`) and reports (`part8_rights_report.md`, `part9_execution_summary.md`) preserved intact.

## Fixes Applied During Validation
1. Refined `count_sentences()` in [part12_evaluation.py](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/scripts/part12_evaluation.py) to treat single greeting/farewell interjections (`"Goodbye! Have a great day."`) as part of one sentence (fixed `19/20 → 20/20` calibration without loosening multi-sentence checks).
2. Updated `persona_chat_not_fetched` in [validate_part12.py](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/scripts/validate_part12.py) to ignore comment lines so it tests actual fetch code only.

## NOT TESTED LOCALLY (Requires Kaggle GPU Runtime)
- PyTorch model construction, forward/backward step, FP16 AMP, peak VRAM, and KV-cache numerical equivalence test.
- Live HF dataset fetches (`CohereLabs/aya_dataset`, `allenai/qasc`, `tau/commonsense_qa`, `lin-says/everyday-english-conversations`).
- Full 2-stage SFT training, gentle DPO, Cell 9 Decoding Sweep, Cell 10 `EN-20` & `Eval-210` generation, Cell 12 private HF upload.
