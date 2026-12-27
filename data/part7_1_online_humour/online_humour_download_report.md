# Part 7.1 — Download & Integrity Report

**Generated:** `2026-12-26T14:55:07.334186+00:00`

## Successfully Downloaded (Preserved Unmodified in `online_humour_raw/`)
- **`gorovuha/CleanComedy`** (`rev=6d96f4245733080cd7bfb787d013add85492d4ea`):
  - `README.md` (`2,766` bytes)
  - `train/en/clean_comedy_en_text.csv` (`4,122,418` bytes, `sha256=b1fd5b00b5fa789e2ca90953b16e3d20cb52548b015ff3e3b9933b92e27a37fb`, `44,480` rows)
  - *Skipped:* `train/ru/clean_comedy_ru.csv` (`8.45 MB`, Russian excluded per language policy)
- **`winduald/figlang2020-sarcasm`** (`rev=0fa4114fef16d86d851c7852f613edcef8fa3179`):
  - `README.md` (`497` bytes)
  - `data/train-00000-of-00001.parquet` (`1,418,868` bytes, `sha256=84add9a49d011448325e1c3eee12fe49a5dfb85ba874f2d9c5963922c236a063`, `3,600` rows)
  - `data/test-00000-of-00001.parquet` (`1,418,868` bytes, `sha256=84add9a49d011448325e1c3eee12fe49a5dfb85ba874f2d9c5963922c236a063`, `3,600` rows — **byte-for-byte duplicate of train!**)

## Intentionally Skipped After Pre-Download Provenance Audit
- **`fchaubard/funny_bench`** (`rev=61c7bba8f4e386c7ee5ab113a74a6ede6b2a0a8e`): `README.md` saved for audit evidence only. `99.40 MB` TikTok stand-up comedy transcripts **NOT downloaded** because pre-download audit rejected copyrighted stand-up performances & TikTok ToS.

## Failed / Unresolved URLs (HTTP 401 Unauthorized)
- `rahulvyasm/humor-chains` — HTTP 401 (does not exist publicly or private/renamed)
- `llm-wizard/JokeGPT` — HTTP 401 (does not exist publicly or private/renamed)
- `obada-mustafa/SARC` — HTTP 401 (does not exist publicly or private/renamed)
- `stephenc222/stephen-dataset` — HTTP 401 (does not exist publicly or private/renamed)

## Local Inspection Limitation Note
- No `pyarrow`/`fastparquet`/`pandas`/`duckdb` is installed on this Windows host, so `figlang2020-sarcasm` parquet schema/samples were verified via Hugging Face's public `datasets-server` API (`size` + `first-rows`, 100 rows; full pagination hit HTTP 429). Exact SHA-256 checksums were verified directly on the downloaded `.parquet` files.
