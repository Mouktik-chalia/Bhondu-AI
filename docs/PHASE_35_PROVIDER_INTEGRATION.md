# Phase 35 — Provider Integration Guide

**Date:** 2026-12-24  
**Package:** `src/bhondu_ai/data_generation/providers/`  
**Check script:** `scripts/check_generation_provider.py`  
**Status JSON:** `data/audits/hinglish/phase35/provider_status.json`

## 1. Supported Providers (Zero Extra SDK Dependencies)

All adapters use Python stdlib `urllib.request` with HTTPS certificate verification (`certifi` when installed), configurable request timeouts, exponential-backoff retries on HTTP 429 / transient 5xx errors, and **never** print or log API secrets.

| Provider | Env Variable | Default Model | Configured Here? |
| --- | --- | --- | :---: |
| `gemini` | `GEMINI_API_KEY` | `gemini-2.0-flash` | `false` |
| `openai` | `OPENAI_API_KEY` | `gpt-4o-mini` | `false` |
| `groq` | `GROQ_API_KEY` | `llama-3.1-8b-instant` | `false` |
| `anthropic` | `ANTHROPIC_API_KEY` | `claude-3-5-haiku-latest` | `false` |
| `ollama` | `OLLAMA_HOST` | `llama3.1:8b` | `false` |
| `offline_mock` | None | `offline-mock-v1` | Always ready |

## 2. How to Enable & Run Later

Example with Gemini (PowerShell):
```powershell
$env:GEMINI_API_KEY = "YOUR_KEY_HERE"
python scripts/check_generation_provider.py
python scripts/generate_hinglish_v5.py --provider gemini --model gemini-2.0-flash --batch-size 25 --max-requests 10 --max-budget-usd 1.00 --input-cost-per-1m 0.10 --output-cost-per-1m 0.40 --execute
```

Example with local Ollama (no API key or cost):
```powershell
$env:OLLAMA_HOST = "http://localhost:11434"
python scripts/generate_hinglish_v5.py --provider ollama --model llama3.1:8b --batch-size 20 --max-requests 20 --execute
```

Assemble and audit after generating batches:
```powershell
python scripts/assemble_hinglish_batches.py --rebuild-staging-v5
```
