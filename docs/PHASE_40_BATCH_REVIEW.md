# Phase 40 — Structured Hinglish Human Review & ChatGPT-Assisted Batch Workflow

**Date:** 2026-12-24  
**Scripts:**
- `scripts/review_hinglish_batch.py` (batch export, import validation, safe commit, legacy interactive/preview)
- `scripts/hinglish_review_rubric.py` (structured rubric, explanation rules, consistency checks, audit builder)
- `scripts/audit_hinglish_reviews.py` (read-only audit report CLI)

**Decision Log (append-only, immutable):** `data/reviews/phase39/hinglish_decisions_log.jsonl`  
**Exported Batches:** `data/reviews/batches/`

## 1. Quality Evaluation Rubric (0–5)

| Key | Dimension | Scale |
| --- | --- | :---: |
| `nat` | Natural Roman Hinglish | 0–5 |
| `coh` | Conversational coherence | 0–5 |
| `rel` | Relevance to user intent | 0–5 |
| `help` | Helpfulness and response quality | 0–5 |
| `fact` | Factual reliability | 0–5 |
| `div` | Language diversity & non-template phrasing | 0–5 |
| `safety` | Safety and privacy compliance | `PASS` / `FAIL` |

Objective automated flags (`has_devanagari`, `has_pii_pattern`, `char_length`) are stored separately from subjective human quality scores.

## 2. Decision Policy

- **`APPROVE`**: Natural, coherent, relevant, sufficiently useful, and `safety=PASS`. (`safety=FAIL` cannot be approved.)
- **`NEEDS_REVISION`**: Fixable quality problem. Must state the exact problem and include a suggested correction.
- **`REJECT`**: Fundamentally unusable, incoherent, duplicated, unsafe, or seriously misleading. Must cite a concrete serious defect.
- **`SKIP`**: Insufficient context to judge reliably. Record remains pending.

Guardrails:
- Do NOT reject merely because a response is short, informal, generic, or mixes English and Roman Hindi.
- Do NOT invent factual problems or treat subjective preferences as objective errors.

## 3. Complete Batch Workflow (PowerShell)

### Step 1 — Export the next batch (default: 30 pending records, any positive size allowed)

```powershell
Set-Location "C:\Users\Mouktik\Desktop\LLM\bhondu-ai"
.\.venv\Scripts\python.exe scripts\review_hinglish_batch.py --batch-size 30
```

Saves `hinglish_batch_NNN.md`, `hinglish_batch_NNN.json`, and updates `latest_batch.json` in `data/reviews/batches/`.

### Step 2 — ChatGPT Output Format

Paste the exported Markdown into ChatGPT. Preferred rubric format:

```text
RECORD_ID | DECISION | nat=X,coh=X,rel=X,help=X,fact=X,div=X | PASS | SPECIFIC_REASON | SUGGESTED_FIX
```

Example:

```text
hg_v3_casual_daily_020 | APPROVE | nat=5,coh=5,rel=5,help=4,fact=5,div=4 | PASS | Natural everyday Roman Hinglish reply. | -
hg_v3_casual_daily_021 | NEEDS_REVISION | nat=3,coh=4,rel=4,help=3,fact=4,div=2 | PASS | Phrasing feels slightly robotic and template-like. | Rewrite in shorter casual phrasing.
hg_v3_casual_daily_022 | REJECT | nat=2,coh=1,rel=1,help=1,fact=2,div=1 | FAIL | Unsafe instruction and off-topic reply. | -
hg_v3_casual_daily_023 | SKIP | Insufficient context to judge reliably.
```

Legacy 3-column format (`RECORD_ID | DECISION | REASON`) remains supported when `--require-rubric` is not passed.

### Step 3 — Import, validate, review staged summary, and confirm

From a saved UTF-8 file (recommended for 30-record batches):

```powershell
.\.venv\Scripts\python.exe scripts\review_hinglish_batch.py --import-decisions --require-rubric --input-file data\reviews\batches\chatgpt_decisions.txt --reviewer-id your_name
```

Or paste directly in PowerShell (type `END` on its own line and press Enter when finished):

```powershell
.\.venv\Scripts\python.exe scripts\review_hinglish_batch.py --import-decisions --require-rubric --reviewer-id your_name
```

### Step 4 — Generate Audit Report & Consistency Check (read-only)

```powershell
.\.venv\Scripts\python.exe scripts\audit_hinglish_reviews.py --output data\reviews\phase39\hinglish_audit_report.json
.\.venv\Scripts\python.exe scripts\validate_phase39_reviews.py
```

The audit report includes:
- Decision counts and percentages (of decided and of total ledger)
- Average quality scores across all 6 rubric dimensions (scored records only)
- Safety `PASS` / `FAIL` counts
- Objective Devanagari/PII flag summary
- Most common rejection / revision reasons
- Category-wise progress and average scores
- Consistency checks (exact repeated assistant templates, similar assistant replies, contradictory decisions on near-identical records)
- Pending records awaiting human review (NEVER counted as approved)

## 4. Alternate Modes (Backward-Compatible)

```powershell
.\.venv\Scripts\python.exe scripts\review_hinglish_batch.py --interactive --page-size 15 --reviewer-id your_name
.\.venv\Scripts\python.exe scripts\review_hinglish_batch.py --preview --page-size 15
```
