# Part 7.1 — Online Humour Dataset Audit (Bhondu AI)

**Generated:** `2026-12-26T14:55:07.334186+00:00` | **Training launched:** `NO` | **Existing 725 approved records modified:** `NO`

> **Bottom line:** **0 of 7** requested repositories are `APPROVED` for commercial Bhondu AI training. **0** direct conversational SFT records are safe to import. Only **`24,848`** screened English standalone jokes from `gorovuha/CleanComedy` are retained as **`standalone_humour` auxiliary (`PENDING_RIGHTS_REVIEW`)** — **NOT** converted into fake conversations.

## Per-Repository Licence & Underlying-Content Audit

| # | Requested Repository | Accessible? | Declared License | Underlying Provenance | Status | Eligible for Approved SFT? |
|---:|---|---|---|---|---|---|
| 1 | `gorovuha/CleanComedy` | Yes (`6d96f42457`) | `cc-by-4.0` | Filtered aggregation of existing web/Reddit/Kaggle joke dumps (`upvote` string confirmed in CSV) | **`PENDING_RIGHTS_REVIEW`** | **No** (standalone aux only; unverified underlying copyrights + 353 severe keyword hits!) |
| 2 | `fchaubard/funny_bench` | Yes (`61c7bba8f4`) | `apache-2.0` | **29,729 TikTok stand-up comedy clips** transcribed via Canary-Qwen 2.5B | **`REJECTED`** | **No** (copyrighted comedian routines + TikTok ToS) |
| 3 | `winduald/figlang2020-sarcasm` | Yes (`0fa4114fef`) | `apache-2.0` | FigLang 2020 Shared Task — **Reddit/Twitter** (`[deleted]` verified in first-rows) | **`REJECTED`** | **No** (Reddit/X content + **100% identical train/test parquet SHA-256** + classification only) |
| 4 | `rahulvyasm/humor-chains` | **No (HTTP 401)** | Unknown | Repo missing/private (`ZSvedic/humor-chains` is a separate Reddit-sourced repo) | **`REJECTED`** | **No** |
| 5 | `llm-wizard/JokeGPT` | **No (HTTP 401)** | Unknown | Repo missing/private (`TzJ2006/JokeGPT-Dataset` is a separate Reddit + Qwen3-Gard + chatGPT 5 nano repo) | **`REJECTED`** | **No** |
| 6 | `obada-mustafa/SARC` | **No (HTTP 401)** | Unknown | Repo missing/private; SARC = Self-Annotated **Reddit** Corpus | **`REJECTED`** | **No** |
| 7 | `stephenc222/stephen-dataset` | **No (HTTP 401)** | Unknown | Repo missing/private (`dgtalbug/stephen-dataset` mixes **Friends TV scripts** + Reddit jokes) | **`REJECTED`** | **No** |

## Critical Quality Discoveries
1. **`winduald/figlang2020-sarcasm` 100% Split Leakage:** Both `train-00000-of-00001.parquet` and `test-00000-of-00001.parquet` are `1,418,868` bytes with **identical SHA-256** `84add9a49d011448325e1c3eee12fe49a5dfb85ba874f2d9c5963922c236a063`.
2. **`gorovuha/CleanComedy` Safety & Garbage Leaks:** Despite paper claims of ethical toxicity filtering, keyword screening caught **`353`** severe/offensive jokes (disability, shooting, Nazi/Hitler, dead baby, Alzheimer's, terrorist references), **`35`** garbage/repetitive rows (e.g. `"Lock test Lock test lock test lock test"`), and **`34`** URL/subreddit/`upvote` artifacts. Actual EN CSV row count is **`44,480`** (README states `44,481`).
3. **Heavy Template Repetition in `CleanComedy` EN:** Top 3-word openings among kept jokes remain heavily formulaic (`[('what do you', 2078), ('what did the', 553), ('why did the', 538), ('did you hear', 443), ("what's the difference", 437)]`) — feeding standalone dad-jokes into SFT would make Bhondu robotic and repetitive, NOT spontaneously witty.
4. **No Roman Hinglish / No Conversational Banter:** None of the 7 sources provide natural Roman Hinglish, multi-turn callbacks, playful flirting (`J`), or emotional restraint (`N`).
