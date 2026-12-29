# Bhondu AI — Part 12 Audit Analysis & Historical Comparison

## 1. Repository & Audit Discovery (Chronological Order)
1. **Part 8 Rights & Final Reports** (`2026-12-26`): [part8_rights_report.md](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/reports/part8_rights_report.md), [part8_final_report.md](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/reports/part8_final_report.md) — `4,136` approved rows (`oasst1/2` + `local_phase42`), `EN=3,411`, `HI=725`; `allenai/sciq` (`CC-BY-NC-3.0`), `alpaca` (`CC-BY-NC-4.0`), `no_robots` (`CC-BY-NC-4.0`), `hh-rlhf` rejected; `dolly-15k` (`CC-BY-SA-3.0`) held conditional.
2. **Part 9 Execution Summary & Source Manifest** (`2026-12-27 09:26`): [part9_execution_summary.md](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/reports/part9_execution_summary.md), [part9_source_checkpoint_manifest.json](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/reports/part9_source_checkpoint_manifest.json) — verified lossless `33,696,256 → 80,898,560` migration from `bhondu_v4_best.pt` (`sha256=787081ddc517...`). Kaggle Part 9 `best.pt` (`1445d19530ef`) achieved **`auto_acc=43.1%`, `EN PPL=11.29`, `HI PPL=50.52`, `bad=0.31%`, `cut_off=15.7%`**.
3. **Part 10 Executed Kaggle Audit**: `bhondu-ai-v1-part-9_(3).ipynb` — `best.pt` (`9967a1f2f1ad`): `auto_acc=39.4%`, `HI PPL=33.17`, `EN PPL=11.92`, `cut_off=8.3%`; poisoned by `**bold**` headers + `Report misinformation` 8-turn loop.
4. **Part 11 Prep Audit** (`2026-12-27 12:35`): [part11_prep_audit.md](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/reports/part11_prep_audit.md) — screened HF datasets, caught `GPT-4o-mini` / `Claude` / `NC-SA` contamination.
5. **Latest Executed Audit — Part 11 (`bhondu-ai.ipynb`, `2026-12-27 14:31`) + [part12_backlog.md](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/reports/part12_backlog.md)** *(Primary Reference)*:
   - `best.pt` (`4af45392cd97`): `325-eval auto_acc=31.9%` (`-11.2 pts` vs Part 9!), `bad=0.00%`, `cut_off=4.0%`, `bold=0`, `misinfo=0`, `EN PPL=11.70`, `HI PPL=37.85`, `top2w='i'm sorry' (22x)`.
   - `dpo_candidate.pt` (`2ae06497fa47`): `auto_acc=33.8%`, `HI PPL=39.56` (40-pair 3-epoch overfit), nailed `"Bhondu AI... by Mouktik"` on `b25_16`.
   - `KV_CACHE_VERIFIED=True` (`max_abs_logit_diff=1.335e-05`), private HF backup OK (`10` files).
   - Cell 6 CPT silently skipped on step 1: `RuntimeError: view size is not compatible... Use .reshape(...) instead`.
   - Cell 5 had `EN=3,147,504` vs `HI=72,675` (`43x` imbalance); `aya_dataset` gave only `2` Roman HI rows; `Synthetic-Persona-Chat` dropped `1,244/1,500`.
   - Cell 10 Sweep (`8` probes) had a **4-way tie at `9.375`**, picking `rep_pen=1.0` arbitrarily.

## 2. Production Model Architecture Verified (Distinction vs Legacy `src/`)
- **Legacy `src/bhondu_ai/model/transformer.py`:** Early `BhonduTransformerLM` (`LayerNorm`, `GELU`, learned `position_embedding`). **Not** the production 80.9M checkpoint! Preserved untouched.
- **Actual Production `BhonduLLM`** (`bhondu-hf-space/app.py`, Parts 8–12): **`80,898,560` params**, `n_layer=26`, `n_embd=512`, `n_head=8`, `n_kv_head=4` (GQA), `SwiGLU` (`hid=1408`), `RMSNorm`, `RoPE` (`theta=10000`), `block_size=512`, `vocab_size=8192`, tied `tok_emb`/`lm_head`, `dropout=0.05`.
- **Production Tokenizer:** `ByteBPETokenizer` (`tokenizer_8k.json`, `146,245` B, `sha256=5201306d0eb08075...`, `merges=7932`, special tokens `["<|pad|>", "<|eos|>", "<|user|>", "<|assistant|>"]`, IDs `0,1,2,3`). Note `data/tokenizer/tokenizer.json` (`15,583` B) is an older smaller tokenizer — **do not confuse them!**

## 3. Strict Re-Scoring of Part 11 `EN-20` Baseline
Running [part12_evaluation.py](file:///C:/Users/Mouktik/Desktop/LLM/bhondu-ai/scripts/part12_evaluation.py) against the actual saved replies in executed `bhondu-ai.ipynb` Cell 15:
- **Old misleading auto-flag report:** `19/20 clean`
- **New strict correctness score:** **`5/20 (25.0%)`** | `hallucination_triggers=12` | `cliche_count=6`
  - **Root causes mapped to Part 12 solutions:**
    1. *Persona roleplay confusion* (`"since I was a child"`, `"Japan with my sister"`) → **Remove `awsaf49/persona-chat` & `google/Synthetic-Persona-Chat`.**
    2. *Cliché takeover* (`"I'm sorry to hear that"` / `"language model"` `22x`) → **`BAD_ASST_RE` filter + cliché-free empathy anchors + 60-pair DPO.**
    3. *Weak science/tech facts & explanations* (`Red Planet`, `gold=Gold`, `RAM=neural nodes`, `2.5 km/s`) → **`allenai/qasc` (`CC-BY-4.0`) + targeted factual/explanation anchors + real-failure DPO.**
    4. *Instruction & formatting collapse* (`3 fruits → 22 numbered items`, echoed goodbye) → **Format anchors (`comma lists`, `JSON`, `bullets`, `1-sentence`) + `tau/commonsense_qa` option following + strict deterministic checks.**
    5. *Memory recall & honesty failure* (`Arjun/football`, `blue bicycle`, `Apple stock`) → **Multi-turn recall anchors + abstention/wrong-premise anchors.**
    6. *Pipeline bugs* → **`.reshape(-1)` fix, Cell 1 `HF_TOKEN`, gentle DPO (`2 ep`, `lr=1e-6`, `nll=0.15`, manifest registration), tie-free 16-probe real-validator sweep, `EN-20` + `210`-scenario 14-category suite.**

## 4. Selected Part 12 Parent
**`PART9_80M`** (`sha256=1445d19530ef6620...`) — cleanest English baseline (`EN PPL=11.29`, `auto_acc=43.1%`, zero Part 11 roleplay/`"I'm sorry"` drift). Part 11 `best.pt` is automatically loaded for **comparison only** when present on Kaggle.
