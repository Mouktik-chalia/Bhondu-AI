# Bhondu AI

**Bhondu AI** is a decoder-only Large Language Model built **completely from scratch** using Python 3.11 and PyTorch, inspired by the architecture and training approach shown in the Green Code videos.

> **Core Principle:** Every component—tokenizer, Transformer architecture, training loop, evaluation, and generation—is written and trained from **random initial weights**. No pretrained model weights or pretrained tokenizers are used.

---

## Architecture Overview

- **Custom Byte-Level BPE Tokenizer** (`src/bhondu_ai/tokenizer/`)
  - 256 raw UTF-8 byte base vocabulary + special tokens (`<|pad|>`, `<|unk|>`, `<|bos|>`, `<|eos|>`)
  - Unicode-aware pre-tokenization (supports English and Devanagari/Hindi)
  - Incremental pair-frequency training, lossless `encode()` / `decode()`, JSON serialization
- **Dataset Preparation Pipeline** (`src/bhondu_ai/data/`)
  - Read-only raw `.txt` loader, NFC & line-ending normalization, empty/invalid filtering
  - Exact deduplication, deterministic `90/10` train/val split (`seed=42`), stats reporting, JSONL save/load
- **Decoder-Only Transformer** (`src/bhondu_ai/model/`)
  - Learned token & positional embeddings
  - Pre-norm decoder blocks with causal multi-head self-attention and GELU feed-forward network
  - Final LayerNorm, weight-tied language modeling head, next-token cross-entropy loss
  - Benchmark configuration (`configs/model_benchmark.yaml`): `d_model=128`, `n_layers=4`, `n_heads=4`, `context_length=256`, `vocab_size=8000` (`1,844,352` total parameters)
- **Checkpointing & GPU Benchmarking** (`src/bhondu_ai/training/checkpoint.py`, `scripts/benchmark_gpu.py`)
  - Atomic checkpoint save/resume (model weights, optimizer state, optional scheduler state, step, config)
  - Synthetic CUDA/CPU forward+backward benchmark reporting device, VRAM, AMP support, throughput, and peak GPU memory

---

## Folder Structure

```text
bhondu-ai/
├── configs/
│   ├── base.yaml               # Shared default settings
│   ├── model_small.yaml        # Small local smoke-test preset
│   ├── model_benchmark.yaml    # Small GPU benchmark preset (1.84M params)
│   └── train_colab.yaml        # Future Colab GPU training preset
├── data/                       # Ignored by Git (except .gitkeep)
│   ├── raw/
│   ├── processed/
│   └── tokenizer/
├── checkpoints/                # Ignored by Git (except .gitkeep)
├── logs/                       # Ignored by Git (except .gitkeep)
├── notebooks/
│   └── bhondu_ai_colab.ipynb   # Google Colab Free preparation notebook
├── scripts/
│   ├── benchmark_gpu.py        # CUDA/CPU synthetic benchmark script
│   └── try_tokenizer.py        # Interactive tokenizer demo script
├── src/
│   └── bhondu_ai/
│       ├── config.py           # Typed & validated dataclass config system
│       ├── data/               # Dataset preparation pipeline
│       ├── tokenizer/          # Custom byte-level BPE tokenizer
│       ├── model/              # Decoder-only Transformer
│       ├── training/           # Atomic checkpoint save/resume utilities
│       ├── generation/         # Placeholder (upcoming)
│       ├── evaluation/         # Placeholder (upcoming)
│       └── utils/              # Placeholder (upcoming)
├── tests/                      # Unit tests and sample test fixture
├── .env.example                # Environment variable template
├── .gitignore                  # Excludes data, weights, logs, secrets, venvs
├── pyproject.toml              # Project metadata, pytest & ruff config
├── requirements.txt            # Python dependencies
└── README.md
```

---

## Local Setup (Windows PowerShell)

1. Install **Python 3.11 (64-bit)** and, on Windows, the **Microsoft Visual C++ 2015–2022 Redistributable (x64)** (required by PyTorch CPU DLLs).
2. Create and activate the virtual environment:

```powershell
cd bhondu-ai
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

3. Install dependencies:

```powershell
pip install PyYAML numpy tqdm regex pytest ruff
pip install torch --index-url https://download.pytorch.org/whl/cpu
```

4. Optionally copy `.env.example` to `.env` for local path overrides (never commit `.env`).

---

## Local Testing & Demos

```powershell
.\.venv\Scripts\Activate.ps1
$env:PYTHONPATH = "src"

# Run full test suite (CUDA test skips gracefully on CPU-only machines)
pytest tests src/bhondu_ai/tokenizer/test_tokenizer.py -v

# Interactive tokenizer demo
python scripts/try_tokenizer.py

# CPU smoke benchmark (synthetic tokens only)
python scripts/benchmark_gpu.py --config configs/model_benchmark.yaml --base-config configs/base.yaml --device cpu --batch-size 4 --seq-len 64 --warmup-steps 1 --steps 3
```

---

## Google Colab Free Notebook

Open [`notebooks/bhondu_ai_colab.ipynb`](notebooks/bhondu_ai_colab.ipynb) in Google Colab:

1. Select **Runtime → Change runtime type → T4 GPU** (or any available GPU).
2. Mount Google Drive.
3. Either upload `bhondu-ai` (excluding `.venv/`) to `My Drive/bhondu-ai` **or** set `REPO_URL` in Cell 2 to clone from GitHub.
4. Run the cells to install lightweight dependencies (keeping Colab's CUDA PyTorch), inspect the GPU, run `scripts/benchmark_gpu.py`, and run `pytest`.
5. No datasets are downloaded and no training starts automatically.

---

## Current Development Status

- [x] **Phase 0 — Project Initialization:** Folder layout, Python 3.11 `.venv`, PyTorch CPU verification, config system, `.gitignore`, Git init.
- [x] **Phase 1 — Custom BPE Tokenizer:** Byte-level BPE from scratch, English + Unicode/Hindi support, lossless round-trip, save/load, unit tests.
- [x] **Phase 2A — Dataset Preparation Pipeline:** Read-only loader, normalization, filtering, deduplication, deterministic `90/10` split, stats, JSONL save/load. *(Approved large pretraining dataset still pending.)*
- [x] **Phase 3 — Decoder-Only Transformer & Colab Prep:** Model architecture (`1.84M` benchmark params), atomic checkpointing, GPU benchmark script, Colab notebook, unit tests (`30 passed, 1 skipped on CPU`).
- [ ] **Phase 4 — GitHub Repository Upload:** Pending safe-directory configuration, commit, and private repo creation.
- [ ] **Phase 5 — Approved Dataset & Training Engine:** Full training loop, LR schedule, evaluation, text generation, and Colab GPU training.
- [ ] **Phase 6 — Instruction Tuning (SFT):** Conversational tuning of our own base model.

---

## Engineering Rules

1. **Train from scratch:** Random initial weights only; no pretrained LLM weights or tokenizers.
2. **Original implementation:** Clean, readable, modular PyTorch code written for Bhondu AI.
3. **Never commit large or sensitive files:** Datasets, checkpoints, model weights, logs, `.venv/`, and `.env` secrets are excluded via `.gitignore`.
4. **English-only codebase:** Keep all code, configs, docs, and notebooks in English.
5. **Test locally, train on Colab:** Verify every module with local unit tests before spending GPU time.
