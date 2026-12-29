# Bhondu AI — Backup & Restore (30 Dec 2026)

RDP/Azure VM band hone se pehle ka backup. Goal: next RDP par bina dikkat yahi se resume.

## Folder format (Desktop\LLM)
- `bhondu-ai/` — main project, git repo (GitHub: Mouktik-chalia/Bhondu-AI). `src/` code, `notebooks/` Kaggle notebooks part2–part17 (+backups), `scripts/` data-build/eval scripts, `reports/` part11–part17 audits/final reports, `data/` datasets/manifests, `configs/`, `docs/`, `experiments/`, `backups/` pre-repair snapshots, `archive/` sibling projects ke code copies (oasst1-llm, bhondu-hf-space), `.venv/` (backup nahi, recreate).
- `bhondu-hf-space/` — Hugging Face Space app code (app.py, README.md, requirements.txt).
- `oasst1-llm/` — purana OASST1 experiment: code + 4 checkpoints (~33MB each) + data txt/npy.
- `data/` — ~99.7GB external public corpora (backup NAHI, neeche dekho).
- `2nd data/` — empty tha.

## Kya kahan save hai
### GitHub (Mouktik-chalia/Bhondu-AI, main)
Code (`src/`), notebooks part2–part17, scripts, reports, docs, configs, data manifests/eval JSON (part11–part17), `archive/oasst1-llm/` code+README+notebook+stats, `archive/bhondu-hf-space/` app code, ye restore doc. `.gitignore` ke hisaab se jsonl/pt/venv/external GitHub par nahi jate.

### Hugging Face PRIVATE model (mouktik6782/Bhondu-AI)
- Pehle se: checkpoints part10–part16 folders, `bhondu_v3_identity.pt`, `tokenizer_8k.json`.
- `rdp_backup_20261230/` (30 Dec backup): `bhondu-ai/data/` (external cache aur part8 raw_approved/raw_conditional chhod ke), `bhondu-ai/backups/`, `bhondu-ai/experiments/` ke .pt checkpoints, `bhondu-ai/notebooks/` saare ipynb, `bhondu-ai/configs/`, ye doc, `oasst1-llm/` complete (checkpoints+data+code, __pycache__ chhod ke), `bhondu-hf-space/` code, aur `MANIFEST.json` (file list, sizes, >10MB files ke sha256, skipped list).

### Hugging Face PRIVATE Space (mouktik6782/Bhondu-AI)
app.py, requirements.txt, README, `bhondu_v4_best.pt`, `tokenizer_8k.json`. Visibility private hi rakhi gayi.

### Kaggle (mouktikchalia)
Datasets: `bhondu-33m-backup` (bhondu_v4_best.pt + tokenizer_8k.json), `part 6`, `part 8` (unified_train/validation/test.jsonl). Notebook: Part 9 `bhondu-ai-v1-part-9`.
Training state (last known, 27 Dec): Part 9 dry-run Cell 4 PASS_EXACT_LOSSLESS, Cell 7 SMOKE TEST PASS, lekin readiness BLOCKED — leakage overlaps train-val 4 / train-test 7 / val-test 2, aur Stage 4 personality 0/9 categories (har category >=20 human-approved records chahiye). Training/promote/Save Version nahi hua tha. Part17 notebook latest local (28 Dec).

## Deliberately NOT backed up (dobara kaise milega)
- `Desktop\LLM\data` ~99.7GB external public corpora: FineWeb-Edu 10BT parquet (~27GB), FineFineWeb agronomy jsonl, Wikipedia (incomplete download tha). Ye public datasets hain — Hugging Face se dobara download karo (FineWeb-Edu: HuggingFaceFW/fineweb-edu; FineFineWeb; Wikipedia dump/HF wikimedia/wikipedia). Incomplete files waise bhi kaam ke nahi the.
- `bhondu-ai/data/external/` ~1.4GB Hugging Face cache (Claire dialogue arrow etc) — HF datasets dobara download/cache ho jayenge.
- `bhondu-ai/data/part8/raw_approved` + `raw_conditional` — public raw OASST/Dolly data, source se dobara mil jayega; manifests/registries backup mein hain.
- `.venv/` ~997MB — `requirements.txt` se recreate (neeche steps).
- Caches: `.pytest_cache`, `.ruff_cache`, `__pycache__`, inspection caches — regenerate ho jate hain.

## Resume steps (new RDP)
1. GitHub se clone: `git clone https://github.com/Mouktik-chalia/Bhondu-AI.git` (Desktop\LLM ke andar, naam bhondu-ai rakho to paths same rahenge).
2. Hugging Face login (`hf auth login`, apna token) phir private backup download:
   `hf download mouktik6782/Bhondu-AI --repo-type model --include "rdp_backup_20261230/*" --local-dir .\hf-restore`
   Phir `hf-restore\rdp_backup_20261230\bhondu-ai\data` ko repo ke `data\` mein, notebooks/configs/backups apni jagah, aur `oasst1-llm` / `bhondu-hf-space` ko Desktop\LLM mein wapas rakho. MANIFEST.json se sizes/sha256 verify kar sakte ho.
3. Checkpoints: private model repo ke part10–part16 folders / `bhondu_v3_identity.pt` / `tokenizer_8k.json` zarurat par download karo. Space wala v4 checkpoint Space repo mein hai.
4. Venv recreate: `py -3.11 -m venv .venv` phir `.venv\Scripts\pip install -r requirements.txt`.
5. Kaggle: notebook kholo, datasets attach karo — `bhondu-33m-backup`, `part 6`, `part 8` — GPU T4 x2. Training resume se pehle leakage fix + Stage 4 personality data wala blocker yaad rakho (upar training state).
6. External corpora chahiye to `Desktop\LLM\data` mein HF se dobara download karo (upar sources).

## Safety
Saare HF repos private hain, visibility change mat karo. Tokens kabhi repo/notebook mein mat likho — HF token sirf `~/.cache/huggingface` / env mein.

## Downloads backup
- `rdp_backup_20261230/downloads/` — VM Downloads se bhondu*.ipynb + notebook0172*.ipynb (Kaggle downloads, 27-28 Dec) + tokenizer_8k.json.
- Downloads ke bhondu_v4_best.pt / bhondu_v3_identity.pt: HF Space/model mein pehle se maujood verify kiye gaye; hash match ho to duplicate upload nahi, differ ho to downloads/ mein upload. Detail MANIFEST.json mein.
