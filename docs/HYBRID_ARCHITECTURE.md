# Bhondu AI — Hybrid LLM + RAG Architecture Design (Phase 13)

> **Status:** Architecture & documentation only — **no RAG code is implemented yet**, no datasets were downloaded, no active manifest was modified, and no model training was started.
> **Project Root:** `C:\Users\Mouktik\Desktop\LLM\bhondu-ai`
> **Target Languages:** English + Hindi (Devanagari) + Hinglish (Romanized Hindi/code-mixed)
> **Hardware Baseline:** Local Windows CPU (dev/tests/RAG indexing) + Google Colab Free NVIDIA T4 (16 GB VRAM, initial training/benchmarking)

---

## 1. Current Project Audit (Verified Baseline)

| Subsystem | Current Files | Verified State |
| --- | --- | --- |
| **Model** | `src/bhondu_ai/model/transformer.py` | `BhonduTransformerLM`: pre-norm decoder-only Transformer with learned token & positional embeddings, explicit `tril` causal mask (`(1, 1, T, T)`), GELU MLP (`4 * d_model`), optional weight tying. `model_benchmark.yaml` / `train_colab.yaml`: **1,844,352 params** (`d_model=128, n_layers=4, n_heads=4, ctx=256, vocab=8000`). `base.yaml`: **13,792,128 params** (`d_model=384, n_layers=6, n_heads=6, ctx=256, vocab=8000`). |
| **Tokenizer** | `src/bhondu_ai/tokenizer/` & `data/tokenizer/tokenizer.json` | Custom byte-level BPE, NFC/Unicode-safe pretokenization for Devanagari combining marks, `DEFAULT_SPECIAL_TOKENS = ("<|pad|>", "<|unk|>", "<|bos|>", "<|eos|>")` (`256..259`). Target vocab `8000`; current artifact has **501 active tokens** (tiny sample corpus). `CONVERSATIONAL_SPECIAL_TOKENS = ("<|user|>", "<|assistant|>")` reserved for future SFT. |
| **Training & Checkpoints** | `src/bhondu_ai/training/` | `Trainer` (AdamW, cosine/linear/constant warmup, grad accum/clip, FP16/BF16/FP32 AMP, resume), atomic `save_checkpoint` / `load_checkpoint` (`format_version=1`), strict `TokenSequenceDataset`. |
| **Generation & Eval** | `src/bhondu_ai/generation/`, `src/bhondu_ai/evaluation/` | Greedy / temperature / top-k / top-p sampling, EOS stopping, sliding-window context cropping, `valid_vocab_size` logit masking, `load_model_for_inference()`, token-weighted cross-entropy loss & perplexity under `torch.inference_mode()`. |
| **Data & Governance** | `src/bhondu_ai/data/`, `docs/DATASET_*.md` | `DatasetPreparationPipeline` (NFC normalize, filter, exact dedup before split, deterministic **80/10/10** `train/val/test` JSONL export), `DatasetManifest` approval gate (`verify_manifest_for_category`). No approved `data/manifest.json` exists yet. |
| **Config & Tests** | `configs/*.yaml`, `tests/` | All YAML presets aligned on `vocab_size=8000` and canonical special tokens. Suite: **57 passed, 4 skipped** (CUDA skipped on local CPU). |

> **Compatibility Principle:** The RAG subsystem lives in a **new, independent package** (`src/bhondu_ai/rag/`) that feeds constructed context strings into the existing `generate_text()` interface. `BhonduTransformerLM`, `BPETokenizer`, `Trainer`, and existing checkpoints remain completely untouched.

---

## 2. High-Level Hybrid Architecture

```mermaid
flowchart LR
    subgraph Offline["Offline Knowledge Pipeline (Local / CPU)"]
        SRC["Approved Sources (TXT / MD / PDF / Transcripts)"] --> ING["Document Ingestion & Provenance Check"]
        ING --> CLN["NFC Cleaning & Normalization (EN / HI / Hinglish)"]
        CLN --> CHK["Chunker (Sliding Window + Overlap)"]
        CHK --> DB["SQLite Store + FTS5 Index (Phase 14)"]
        CHK -. "Future" .-> VEC["Multilingual Embedding Index (Phase 16+)"]
    end

    subgraph Online["Online Hybrid Inference Flow"]
        UQ["User Query (EN / HI / Hinglish)"] --> QP["Query Processor (Normalize + Script/Lang Detect)"]
        QP --> RET["Retriever (FTS5 Top-k; Hybrid Dense+BM25 later)"]
        DB --> RET
        VEC -.-> RET
        RET --> CTX["Context Builder (Budget-Aware + Source Tags)"]
        CTX --> LM["BhonduTransformerLM (generate_text)"]
        LM --> OUT["Final Response + Source References"]
    end
```

---

## 3. Proposed Folder Structure & Module Responsibilities

```text
src/bhondu_ai/rag/
├── __init__.py          # Public exports
├── schema.py            # Document, Chunk, RetrievalResult, Citation dataclasses
├── ingest.py            # Loaders for TXT, Markdown, PDF (optional dep), approved transcripts
├── cleaner.py           # Reuses bhondu_ai.data.pipeline.normalize_text + transcript cleanup
├── chunker.py           # Character/token-aware overlapping chunker with boundary respect
├── store.py             # SQLite persistence (documents, chunks, provenance, FTS5 virtual table)
├── retriever.py         # FTS5Retriever (BM25 ranking), RetrievalConfig, future EmbeddingRetriever interface
├── prompt_builder.py    # Token-budget-aware context construction + abstention templates
└── pipeline.py          # HybridRAGPipeline: query -> retrieve -> build context -> generate_text()
```

- **Reuse existing modules:**
  - `cleaner.py` reuses `bhondu_ai.data.pipeline.normalize_text()`.
  - `prompt_builder.py` uses `BPETokenizer.encode()` to enforce strict token budgets against `model.config.context_length`.
  - `pipeline.py` calls existing `bhondu_ai.generation.generate_text()` and `load_model_for_inference()`.
  - Provenance checks reuse `bhondu_ai.data.manifest` concepts (no unapproved sources indexed).

### Local SQLite Schema (Initial FTS5 Backend)
- **`documents` table:** `doc_id` (PK), `source_path`, `source_url`, `title`, `doc_type` (`txt|md|pdf|transcript`), `language`, `license_name`, `approval_status`, `sha256_hash`, `ingested_at`.
- **`chunks` table:** `chunk_id` (PK), `doc_id` (FK), `chunk_index`, `text`, `char_start`, `char_end`, `token_count`, `metadata_json`.
- **`chunks_fts` virtual table (FTS5):** indexes `text` and `title` with `unicode61` tokenizer (supports Devanagari + Latin text). Future phase can add an external multilingual embedding table (`embeddings` / FAISS / sqlite-vec) behind the same `Retriever` protocol.

---

## 4. Supported Document Formats & Chunking

| Format | Parser Strategy | Dependencies |
| --- | --- | --- |
| **TXT** | UTF-8 read-only via stdlib `pathlib` | None |
| **Markdown (`.md`)** | Read-only + optional heading extraction for chunk metadata | None |
| **PDF (`.pdf`)** | Optional plug-in loader (e.g., `pypdf`), fails with clear `ImportError` if absent | Optional (`pypdf`) |
| **Approved Transcripts** | Plain-text / JSONL / SRT timestamp stripping while retaining speaker tags & provenance | None |

**Chunking defaults (configurable):**
- For current `context_length=256`: **~64–80 tokens per chunk**, `overlap=16 tokens`, `top_k=2` (leaves room for prompt + query + generation).
- For upgraded `context_length=1024`: **~180–220 tokens per chunk**, `overlap=32–40 tokens`, `top_k=3–4`.
- For upgraded `context_length=2048`: **~256–320 tokens per chunk**, `overlap=48–64 tokens`, `top_k=4–6`.
- Hard invariant: never split inside a UTF-8 character or Devanagari combining mark sequence.

---

## 5. Online Hybrid Inference Flow & Edge-Case Behavior

```text
User Query
  -> 1. Normalize query (NFC, trim, keep script) & detect script/language (EN / HI / Hinglish / Mixed)
  -> 2. Retrieve top-k passages from SQLite FTS5 (BM25 score, filtered by min_score threshold)
  -> 3. Apply context token budget (reserve tokens for system rules + query + max_new_tokens)
  -> 4. Format prompt with numbered source tags [1], [2], ...
  -> 5. Call BhonduTransformerLM via generate_text()
  -> 6. Attach structured citations (title, source_path/url, chunk_index, score) to response
```

| Scenario | Required System Behavior |
| --- | --- |
| **Relevant documents found** | Inject top-k passages sorted by score within the token budget, wrap in explicit delimiters (`[Source 1] ...`), instruct the model to ground answers in provided sources, and append structured citations alongside generated text. |
| **No relevant documents found** *(below `min_score` or empty DB)* | Skip empty context injection. Either (a) answer concisely from parametric knowledge with an explicit disclaimer that no KB sources matched, or (b) abstain when `require_grounding=True`. Never fabricate citations. |
| **Retrieved documents conflict** | Include both passages with distinct source labels and timestamps/provenance metadata; in grounded mode prompt the model to state the discrepancy and cite both sources rather than silently picking one. |
| **User asks in Hindi or Hinglish** | Apply NFC normalization without transliterating Devanagari away; FTS5 matches native script directly. For Hinglish-to-Hindi/English cross-script recall, plan a future **query-expansion step** (lightweight rule/lexicon mapping first, multilingual dense embeddings in a later phase). Keep retrieved source language intact and instruct the model to reply in the user's language. |
| **Answer not present in KB** | If retrieval returns low-confidence chunks or `require_grounding=True`, return a clear abstention message (e.g., *"I do not have enough verified information in my knowledge base to answer this."* / Hindi equivalent) with zero fake citations. |

---

## 6. Context-Window Upgrade Plan (`256` -> `1024` / `2048`)

### Architecture Impact on `BhonduTransformerLM`
- **Explicit attention matrix:** `CausalSelfAttention` computes `scores = (q @ k.transpose(-2, -1)) * scale` of shape `(B, n_heads, T, T)` using a registered `tril` mask. Attention score memory & compute scale **quadratically** with `T`:
  - `T=256`: baseline (`1×`)
  - `T=1024`: **16×** attention score memory & FLOPs
  - `T=2048`: **64×** attention score memory & FLOPs
- **Positional embeddings:** `position_embedding = nn.Embedding(context_length, d_model)` grows linearly with `T`.
- **Checkpoint compatibility:** Checkpoints trained at `T=256` have `position_embedding.weight` shape `(256, d_model)`. They **cannot** be loaded strictly into a `T=1024` or `T=2048` model without either retraining from scratch or running a one-time interpolation/copy utility (plus re-creating the non-persistent `causal_mask` buffer).

### Recommended Upgrade Path
1. Keep `T=256` for Phase 14 CPU/RAG integration tests and initial smoke runs.
2. Benchmark `T=512` and `T=1024` on Colab T4 using FP16 AMP and gradient accumulation before changing defaults.
3. Optional **non-breaking speed/memory optimization** before `T=2048`: replace the manual `q @ k.T` + `masked_fill` + `softmax` with PyTorch's `F.scaled_dot_product_attention(q, k, v, attn_mask=None, dropout_p=..., is_causal=True)`. Weight names and shapes stay **100% identical** (existing checkpoints remain compatible!), while cutting attention memory drastically via Flash/SDPA kernels on CUDA.
4. Only adopt `T=2048` if T4 benchmarks confirm acceptable throughput and VRAM headroom (with gradient checkpointing if needed).

---

## 7. Realistic Model Scaling & T4 Benchmarking Strategy

*Do not assume any larger config fits or trains efficiently until measured on a real Colab T4.*

| Stage | Preset Idea | Approx. Params (`vocab=8000`) | Context | Purpose |
| --- | --- | ---: | ---: | --- |
| **Baseline (existing)** | `model_benchmark.yaml` (`4L / 4H / 128D`) | **1.84M** | `256` | Pipeline smoke test, fast iteration, initial T4 throughput baseline. |
| **Small Chat (next benchmark)** | `6L / 6H / 384D` (`base.yaml` shape) | **13.79M** | `256`–`512` | First usable RAG-augmented prototype; measure VRAM & tok/s on T4. |
| **Medium Candidate** | `8L / 8H / 512D` | **~30M** (verify before run) | `512`–`1024` | Stronger English/Hindi/Hinglish fluency; benchmark FP16 + `grad_accum_steps` + SDPA on T4. |
| **Stretch Candidate** | `12L / 8H / 512D` or `10L / 10H / 640D` | **measure first** | `1024` | Only consider if T4 step time & token budget justify it (free Colab session limits apply). |

**Benchmark matrix to run on T4 before each scale jump:**
1. Record peak allocated VRAM (`torch.cuda.max_memory_allocated()`).
2. Record steady-state tokens/sec and step time across `batch_size` ∈ `{4, 8, 16}` with `grad_accum_steps` adjusted to keep effective batch size constant.
3. Verify FP16 GradScaler stability (zero persistent NaN/Inf loss).
4. Stop scaling when VRAM exceeds ~80% of T4 (leaving headroom for activation spikes and checkpoint saving).

---

## 8. Separate Data Pipelines

| Pipeline | Source Governance | Output Format | Consumed By |
| --- | --- | --- | --- |
| **1. Pretraining** | `manifest.json` -> `pretraining_text` (`approved` only) | `train.jsonl` (80%), `val.jsonl` (10%), `test.jsonl` (10%) | Tokenizer retraining + `Trainer` next-token LM training |
| **2. Supervised Fine-Tuning (SFT)** | `manifest.json` -> `sft_conversations` (`approved` only) | Separate role-tagged JSONL (`<|user|>`, `<|assistant|>`) | Future SFT trainer (after retraining tokenizer with conversational tokens) |
| **3. RAG Knowledge Docs** | Approved local docs with explicit provenance (`source_url`, `license_name`) | SQLite `documents` + `chunks` + `chunks_fts` | `rag.retriever.FTS5Retriever` (online inference) |
| **4. Evaluation** | Held-out `test.jsonl` + curated EN/HI/Hinglish QA set | Fixed read-only JSONL suites | `evaluation.evaluator` (perplexity) + RAG retrieval/grounding eval |

---

## 9. English, Hindi, and Hinglish Evaluation Plan

- **Language Modeling (existing):** token-weighted cross-entropy loss and perplexity separately per slice (`en`, `hi`, `hinglish`) on held-out `test.jsonl`.
- **Retrieval Quality (RAG — future):** `Recall@k`, `MRR` (Mean Reciprocal Rank), and `empty-rate` across curated EN / HI / Hinglish query–passage pairs.
- **Grounded Generation Quality (future):**
  - Citation accuracy (does every cited `[Source N]` match a retrieved chunk?).
  - Abstention accuracy (does it refuse when the answer is absent from the KB?).
  - Language/script adherence (English prompt -> English reply; Devanagari Hindi -> Devanagari Hindi; Hinglish -> Hinglish or clearly requested script).
  - Manual side-by-side spot checks on a small fixed prompt sheet (30 prompts: 10 EN, 10 HI, 10 Hinglish).

---

## 10. Proposed Configuration Example (Future `configs/rag.yaml`)

```yaml
rag:
  enabled: true
  db_path: data/rag/knowledge.db
  chunk_size_tokens: 80        # Increase to 180-220 when context_length >= 1024
  chunk_overlap_tokens: 16
  top_k: 2                     # Increase to 3-4 when context_length >= 1024
  min_score: 0.1
  require_grounding: false     # Set true to abstain when no KB source matches
  reserve_generation_tokens: 64
  max_citations: 3
  backend: fts5                # Future: "hybrid_fts5_dense"
```

---

## 11. Testing Strategy & Phased Rollout

- **Unit tests (synthetic data only, local CPU):**
  - Ingestion of TXT, Markdown, mock transcript, and missing-dep error for PDF.
  - Unicode/Hindi NFC preservation and chunk boundary/overlap invariants.
  - SQLite FTS5 indexing, deduplication by `sha256_hash`, BM25 top-k ranking, empty-DB behavior.
  - Context builder token-budget enforcement (never exceeds `model.config.context_length - max_new_tokens`).
  - End-to-end `HybridRAGPipeline` mock test verifying citations and abstention.
- **Implementation Phases:**
  - **Phase 14:** Implement `src/bhondu_ai/rag/` (schema, ingest, cleaner, chunker, SQLite FTS5 store, retriever, prompt_builder, pipeline) + tests (synthetic docs only).
  - **Phase 15:** Approve first real pretraining & SFT datasets in `data/manifest.json`, prepare 80/10/10 splits, retrain tokenizer to `8000` active tokens, and run initial T4 pretraining baseline.
  - **Phase 16:** Benchmark `T=512`/`T=1024` and `13.8M`–`30M` configs on T4 (plus optional SDPA drop-in optimization).
  - **Phase 17:** Add multilingual dense embeddings (hybrid FTS5 + vector retrieval) and Hinglish query expansion if FTS5 recall lags on cross-script queries.

---

## 12. Key Risks & Mitigations

| Risk | Impact | Mitigation |
| --- | --- | --- |
| **Tiny context window (`256`)** | Crowded prompts leave little room for retrieved chunks + answer | Keep `top_k=2` & small chunks initially; benchmark `T=512/1024` + SDPA next. |
| **Small model capacity (`1.84M`)** | Weak instruction following and paraphrasing | Keep RAG prompts short and structured; scale to `13.8M` (`base.yaml`) once T4 benchmarked. |
| **Unapproved / unverified KB docs** | Legal exposure | Store `license_name` & `approval_status` on every document row in SQLite. |
| **Hinglish lexical mismatch in FTS5** | Missed Hindi/English docs for Romanized queries | Track Hinglish `Recall@k` separately; plan query expansion & multilingual embeddings later. |
| **Free Colab T4 time/VRAM limits** | Interrupted runs or OOM | Use existing atomic periodic checkpointing + resume and benchmark before scaling. |
