# Part 8 Autonomous Hugging Face Discovery Report

- **Generated:** `2026-12-26T15:48:47.626971+00:00`
- **Live queries executed:** `34` across all 7 categories (`A–G`) + `22` curated probes (`0` errors)
- **Unique datasets discovered:** **`154`**
- **Detailed inspection (README + SHA + file tree + live sample rows):** `22` top candidates

## Best Eligible Discoveries Found
- **`OpenAssistant/oasst1`** (`apache-2.0`, `34.15 MB` `ready.trees.jsonl.gz`) — **`APPROVED`**, human-crowdsourced multi-turn + detailed explanations (`382` unique post-dedup vs `oasst2`).
- **`OpenAssistant/oasst2`** (`apache-2.0`, `54.37 MB` `ready.trees.jsonl.gz`) — **`APPROVED`**, newer/larger human-crowdsourced multi-turn (`3,029` unique clean records kept).
- **`databricks/databricks-dolly-15k`** (`cc-by-sa-3.0`, `13.09 MB` JSONL) — **`CONDITIONAL`** (`13,967` clean human-written records, held separate pending ShareAlike review).

## Notable Roman Hinglish Candidates Audited (Why Most Were Rejected/Quarantined!)
- **`Abhishekcr448/Hinglish-Everyday-Conversations-1M`** (`mit`) — Natural Roman Hinglish, **but** README confirms **GPT-4o-mini API generated** → **`QUARANTINED`**!
- **`one-thing/chatbot_arena_conversations_hinglish`** (`apache-2.0`) — Gemini Pro translated LMSYS → **`QUARANTINED`**.
- **`AashishKumar/chatml-hinglish-conversation-gpt4`** (`apache-2.0`) — Robotic GPT-4 Hindi (`"risaikling abhiyan"`, `"Main ek AI hoon"`) → **`REJECTED`**.
- **`findnitai/english-to-hinglish`** (`apache-2.0`) — Broken literal MT (`"sada hua tomatoes score mahaan hai"`) → **`REJECTED`**.
- **`agarwalayushi/hinglish`**, **`Abhisingh-18/...`**, **`Resvand/...`** — Audio/Devanagari → **`REJECTED`**.
- **`naradatum/hinglish-code-switched-conversations-v1`** (`cc-by-nc-4.0`) — Non-commercial → **`REJECTED`**.
- **`BhabhaAI/Cross-Hindi-Hinglish-chat`** — No license → **`QUARANTINED`**.
