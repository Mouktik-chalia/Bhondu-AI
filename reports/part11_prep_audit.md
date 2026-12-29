# Bhondu AI V1 Part 11 — Dataset Preparation & Audit Report

**Status:** PREPARATION ONLY — **No Part 11 notebook or training pipeline built yet** (waiting for Part 10 Kaggle results first).
**Part 10 files:** Untouched.

## 1. Audited Clean Candidates (Ready to Filter When Building Part 11)

| Dataset | Repo / Location | License | Verified Size & Breakdown | Sample Quality & Real Finding | Planned Part 11 Role |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **English Daily Dialogues 10k** | `3nesdeniz/english-daily-dialogues-10k` (already on local disk) | `CC BY 4.0` | `train=7,878`, `val=1,054`, `test=1,068` (avg `7.94` turns, 10 everyday domains: `smalltalk_and_social: 710`, `family_and_home: 617`, `work_and_office: 753`, `hobbies_and_leisure: 802`, `food_and_cooking: 774`, etc.) | **Very strong natural multi-turn flow** (synthetic template-free-feeling casual dialogue; note `source=synthetic` deterministically crafted, no closed-LLM API). | **Include diverse slice** (`~1,500–2,000` chats, `150–200`/domain) for multi-turn context & everyday tone. |
| **CohereLabs Aya Dataset** | `CohereLabs/aya_dataset` (`sha: f9ea04583f02...`, ungated) | `Apache 2.0` | `train=202,362` total (`eng=3,944`, `hin=1,153`, `urd=654`). | **100% human-crowdsourced!** Contains duplicate `re-annotations` (must dedupe on `targets`!). `hin` contains **both Devanagari AND genuine Roman Hinglish** (e.g. `"Bharat ki rajdhani kya h"` -> `"Bharat ki rajdhani New delhi h"`, plus noisy contributor-name replies like `"mera naam sshubam hai"` that must be filtered!). | **Download & filter on Kaggle** (since local Windows lacks `pyarrow`): dedupe `eng` (`~2K–3K` clean) + strictly Roman-script quality-filtered `hin`. |
| **English-Hinglish TOP** | `rvv-karma/English-Hinglish-TOP` (`sha: 5ab10562888b`, ungated; original HF path `google-research-datasets/Hinglish-TOP-Dataset` is 404) | `Apache 2.0` | `val=1,390` (human), `test=6,513`, `train=176,596` (`en`, `hi_en`, `domain`, `generated_by`). | **100% clean Roman Hinglish**, zero Devanagari, **strictly narrow voice-assistant commands** (`"Pause my timer."` -> `"Mere timer ko roko."`, alarms, weather, music). | **Do NOT flood SFT!** Optional tiny slice (`~0–200` translation/vocab prompts) — best saved for **V2 bilingual tokenizer / CPT** (`176K` Roman Hinglish rows!). |
| **SKT-HIN (Investigate Only)** | `sKT-Ai-Labs/HIN` (`sha: e646bfecd582`, `gated: auto`) | `Apache 2.0` tag | Files include `hinglish_conversations_4000.json`, `hinglish_natural_qa_part1_80k.json`, etc. | **HTTP 403 `GatedRepoError`** (README readable, data locked until HF gate accepted). README says *"built with multiple response templates"*, **zero provenance** disclosing human vs closed-API origin. | **BLOCKED / PENDING** — only inspect if user accepts HF gate and we verify zero closed-API / template spam. |

## 2. Existing Clean Core Carried Forward
- `OpenAssistant/oasst1` + `oasst2` (`Apache 2.0`, leak-free `0/0/0`)
- `local_phase42_approved_hinglish` (`725` first-party rows)
- Part 10 `user_submitted_batch_qa` (`480` saved now; **`500`** once `A281–A300` land!)
- `shirshatzman/flirtflip-dataset` (`MIT`, `320` deduplicated respectful playful/gentle lines)

## 3. Strictly Excluded (Never Enter Part 11)
All closed-API (`GPT-4o-mini`, `Claude`, `Gemini/Bard`, `Codex`), `CC BY-NC` / `NC-SA` (`DailyDialog`, `EmpatheticDialogues`, `L3Cube-HingCorpus`), unverified-provenance (`nadil-dulnidu`, `imsahibnanda`, `diwank/hinglish-dump`), scraped Tinder (`alyssafrndz`), audio ASR, and NSFW repos.

## 4. Additional Round-2 Discovery (Focus: Basic English & Roman Hinglish Texting BEFORE Flirting)

### Strong Verified Additions
| Dataset | License / Origin | Size | Audit Verdict | Best Role |
| :--- | :--- | :--- | :--- | :--- |
| **`AIMadeSimpleResearch/simple-everyday-conversations`** | `apache-2.0` tag (`google/gemma-4-26b-a4b-it` synthetic — verify Gemma Terms notice clause) | `13,995` train / `1,005` val | **EXCELLENT** natural everyday English multi-turn texting (`"I'm so hungry..." -> "I feel you! Are you in the mood for..."`). Zero coding/math/disclaimers! | **Primary English texting upgrade for Part 11 SFT!** |
| **`google/Synthetic-Persona-Chat`** | `CC BY 4.0` (official Google Research Generator-Critic) | `10K–100K` multi-turn EN | Very natural casual getting-to-know-you English dialogue. Must strip `[user 1's name]` placeholders! | **Part 11 SFT everyday EN slice (`~1,500–2,000`).** |
| **`lin-says/everyday-english-conversations`** | `CC BY 4.0` | `1,482` dialogues (`11,849` lines) | Real-life everyday situations (coffee, airport, neighbour small talk). | **Part 11 SFT clean EN slice.** |
| **`awsaf49/persona-chat`** | `MIT` tag (Zhang et al. 2018 crowdworker PersonaChat — double-check original ParlAI terms) | Multi-turn EN | 100% human-written casual English chat; strip `your persona:` headers. | **Part 11 SFT clean human EN slice.** |
| **`google-research-datasets/taskmaster1`** | `CC BY 4.0` (100% human-crowdsourced) | `6,168` train / `770` val / `770` test | Task-oriented real texting (ordering food, tickets, coffee). | **Optional small slice (`~500`) for practical multi-turn EN.** |
| **`zaltahir/roman-urdu-parl-clean`** | `apache-2.0` (1.62M Roman Urdu sentences) | `1,620,201` sentences | **100% Latin script**, shares ~80% North-Indian Hinglish grammar (`"acha chalein aap naam likh dein"`). Slightly Pakistani spellings (`aik`, `taq`), **sentence pairs (not Q&A)**. | **GOLDMINE for Raw CPT (grammar fix) & V2 Bilingual Tokenizer** (NOT direct SFT!). |
| **`ai4bharat/IndicCMix`** | `MIT` tag (`gated: auto`, has `romanized_casual` column!) | `1M–10M` (text + audio `.wav`) | Locked (`401`); accept AI4Bharat HF gate to inspect `hi` text-only parquet! | **Potential HUGE Hinglish CPT goldmine** (verify provenance first!). |

### Disqualified in Round 2 (Caught in READMEs)
- **`Abhishekcr448/Hinglish-Everyday-Conversations-1M`** (`mit` badge) — **REJECTED:** README explicitly admits **`generated using GPT4o-mini`** (OpenAI ToS restriction!).
- **`agarwalayushi/hinglish`** (`cc-by-4.0`) — **REJECTED:** `243 GB` audio ASR dataset with Devanagari.
- **`findnitai/english-to-hinglish`** (`apache-2.0`) — **SKIP:** bundles mixed sub-sources (`HinGE`, `PHINC`, `CMU Dog`) + stiff translations (`"sada hua tomatoes score mahaan hai"`).
- **`HuggingFaceTB/everyday-conversations-llama3.1-2k`** (`apache-2.0`) — **HOLD:** Llama-3.1-70B generated (carries Meta Llama naming/attribution requirements if training non-Llama models).

## 5. Locked Part 11 Technical Blueprint (DO NOT BUILD until Part 10 Results Arrive!)

### A. Data Plan — Basic English & Roman Hinglish Texting First (Flirting Deferred / Minimized)
- **Existing Clean Core:** `oasst1` + `oasst2` (`0/0/0` leak-free) + `local_phase42_approved_hinglish` + Part 10 `480` Q&A (`500` once `A281–A300` land!).
- **NEW Clean Basic-Texting Additions:**
  1. `AIMadeSimpleResearch/simple-everyday-conversations` (`apache-2.0`, verify Gemma notice terms) — natural multi-turn EN texting slice.
  2. `google/Synthetic-Persona-Chat` (`CC BY 4.0`) — strip `[user 1's name]` placeholders, casual EN slice.
  3. `lin-says/everyday-english-conversations` (`CC BY 4.0`) — real-life short EN dialogues.
  4. `awsaf49/persona-chat` (`MIT` tag, verify original ParlAI terms) — crowdworker human EN dialogues.
  5. `CohereLabs/aya_dataset` (`Apache 2.0`) — dedupe `eng` + strictly Roman-script quality-filtered `hin` (drop Devanagari & personal-name noise).
  6. `google-research-datasets/taskmaster1` (`CC BY 4.0`) — optional small `~500` slice for practical multi-turn EN.
  7. **Flirting (`flirtflip`):** Keep strictly low/deferred until basic EN + Hinglish texting passes blind human review!
- **NEW Honesty / Anti-Hallucination Pack (`200–300` pairs, EN + Hinglish):**
  - Unknown personal info, live weather/stock/prices, uncertain trivia, and wrong-premise corrections (teaches honest abstention!).
- **Optional CPT / Grammar Boost (before SFT if approved):**
  - Clean Latin-script slice of `zaltahir/roman-urdu-parl-clean` (`apache-2.0`, `1.62M` sentences) + `ai4bharat/IndicCMix` text-only `romanized_casual` (**only if HF gate accepted & provenance verified!**). Keep note on **V2 `16K` bilingual tokenizer** (`vocab=16384`, `seq_len=1024`, `50M–60M` Chinchilla-balanced params pretrained on `1B+` clean tokens) as separate clean V2 track!

### B. Engine, Decoding & Training Upgrades Locked for Part 11
1. **Decoding Sweep Cell (zero retrain, instant check!):**
   - Grid test `temp = [0.35, 0.50, 0.65]` × `repetition_penalty = [1.00, 1.05, 1.12]` × `no_repeat_ngram_size = [0, 3]` on Roman Hinglish prompts (specifically checks if `rep_pen=1.12` breaks Hinglish glue words `"hai"`, `"aur"`, `"ke"`, `"mein"`, `"kar"`!).
2. **KV-Cache inside `BhonduLLM.generate()` (`4–6×` faster eval & chat!):**
   - Must include a **PyTorch numerical equivalence unit test** inside Kaggle (`max_logit_diff(cached, uncached) < 1e-4`!) before running eval or saving into `app.py`.
3. **Optional Short DPO / Preference Stage (~5 min T4, AFTER SFT passes basic texting):**
   - `300–500` `(prompt, chosen, rejected)` pairs using **Bhondu's own actual Part 9/10 bad replies** (word salad, hallucinated facts, off-topic leaks, clichés) as `rejected`!
4. **25-Chat Fixed Blind Side-by-Side Eval:**
   - Fixed unseen set covering: casual EN, casual Hinglish, multi-turn name/fact recall, serious shift, unknown-info abstention trap, short-format constraint. Compares `Part 9` vs `Part 10` vs `Part 11` cleanly!
5. **Carry Forward All Part 10 Proven Guards:**
   - Tesla T4 `float16` forced (`USE_BF16=False` on SM `<8`), dynamic batch padding, EOS-preserving multi-turn truncation, per-example Hinglish-weighted loss, warmup + cosine LR, balanced early stopping, atomic `weights_only=True` checkpoints, `resume_meta.json`, private HF backup (`mouktik6782/Bhondu-AI`), `0/0/0` leak-free splits, real word-salad detector.

## 6. Exact Missing Items Before Building Part 11
1. **Part 10 Kaggle Results:** Cell 8 Report Card + Cell 9 12-turn live demo + `best.pt` hash / HF backup status.
2. **Last 20 Q&A answers (`A281–A300`)** (optional, upgrades `480 -> 500`).
3. **Optional:** Accept HF gates for `ai4bharat/IndicCMix` and/or `sKT-Ai-Labs/HIN` if you want us to audit their text-only files before deciding.
