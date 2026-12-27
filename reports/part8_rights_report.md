# Part 8 Dataset Rights & Provenance Report

- **Generated:** `2026-12-26T15:46:42.420658+00:00` | **Counts:** `{'APPROVED': 3, 'CONDITIONAL': 7, 'QUARANTINED': 7, 'REJECTED': 13}`

## APPROVED (3)
- **`local_phase42_approved_hinglish`** (`first_party_reviewed_synthetic`, `human_reviewed_synthetic`): 725 human-reviewed Roman Hinglish dialogues (zero Devanagari, zero PII); approved in Phase 42 rubric review.
- **`OpenAssistant/oasst1`** (`apache-2.0`, `human_crowdsourced_voluntary`): Voluntary human-crowdsourced multi-turn conversations explicitly released under Apache-2.0; includes review_result, synthetic flag, rank, and detoxify scores. Filter strictly lang=='en', synthetic==False, review_result==True, deleted==False, detoxify.toxicity<0.15, and exclude 'Open Assistant' self-identity mentions.
- **`OpenAssistant/oasst2`** (`apache-2.0`, `human_crowdsourced_voluntary`): Newer, cleaner human-crowdsourced multi-turn dataset under Apache-2.0 with identical quality/safety filters (`lang=='en'`, `synthetic==False`, `review_result==True`, `detoxify.toxicity<0.15`).

## CONDITIONAL (7)
- **`databricks/databricks-dolly-15k`** (`cc-by-sa-3.0`, `human_employee_authored`): 100% human-written (commercial permitted under CC-BY-SA-3.0), downloaded separately into raw_conditional/. Held out of unified APPROVED train until ShareAlike legal review is signed off.
- **`allenai/prosocial-dialog`** (`cc-by-4.0`, `hybrid_gpt3_prompts_human_responses`): README explicitly notes GPT-3 generates unsafe user utterances & some seeds come from ethics_reddit; keep conditional until GPT-3 ToS + ethics_reddit exclusion verified.
- **`allenai/ai2_arc`** (`cc-by-sa-4.0`, `human_exam_questions`): Multiple-choice science QA under ShareAlike.
- **`rajpurkar/squad`** (`cc-by-sa-4.0`, `wikipedia_extractive_qa`): Extractive QA over Wikipedia; short span answers.
- **`google/boolq`** (`cc-by-sa-3.0`, `wikipedia_yes_no_qa`): Binary yes/no QA; minimal conversational utility.
- **`yoonholee/humor-greats-public-domain`** (`cc0-1.0`, `pre_1929_public_domain_books`): Standalone Victorian/Edwardian aphorisms, NOT modern Roman Hinglish dialogue; auxiliary style/eval study only (excluded from conversational SFT).
- **`festvox/cmu_hinglish_dog`** (`cc-by-sa-3.0 / gfdl`, `crowdsourced_translated_movie_chat`): ShareAlike/GFDL legal review required; also restricted to movie-discussion domain.

## QUARANTINED (7)
- **`Abhishekcr448/Hinglish-Everyday-Conversations-1M`** (`mit`, `synthetic_gpt4o_mini_api`): Natural-looking Roman Hinglish, BUT README explicitly states generated via OpenAI GPT-4o-mini API. OpenAI ToS restrict developing competing models with API outputs; MIT repo badge cannot override upstream ToS.
- **`one-thing/chatbot_arena_conversations_hinglish`** (`apache-2.0`, `gemini_pro_translated_lmsys`): README admits translated from lmsys/chatbot_arena_conversations using Gemini Pro — upstream LMSYS + Google Gemini output ToS unverified.
- **`HuggingFaceTB/smoltalk`** (`missing_top_level_mixed_subsources`, `mixed_synthetic_and_human`): 4.15 GB aggregate without top-level license tag; contains tool-call/math/disclaimer traces that corrupted Part 3/4.
- **`allenai/soda`** (`cc-by-4.0`, `synthetic_gpt3_5`): Synthetic GPT-3.5 dialogues (OpenAI ToS review needed); previously caused character-name bleed ('Jacen'/'Max').
- **`BhabhaAI/Cross-Hindi-Hinglish-chat`** (`NONE`, `converted_openhermes_subset`): No license declared; README cites OpenHermes-2.5 conversion with formal Hindi transliteration ('emily dickinson kii style main...').
- **`arihantbarjatya/hinglish_conversation_uncensored`** (`mit`, `unknown_no_readme`): No README, viewer failed, labeled 'uncensored' — unverified origin and safety.
- **`gorovuha/CleanComedy`** (`cc-by-4.0`, `scraped_third_party_jokes`): Part 7.1 verified upstream sources are scraped short-jokes-dataset / Pun of the Day / Reddit with no per-record rights; 353 severe/offensive jokes passed paper filter.

## REJECTED (13)
- **`Anthropic/hh-rlhf`** (`mit`, `rlhf_preference_redteam`): README explicitly warns: 'NOT meant for supervised training of dialogue agents... likely to lead to harmful models and this should be avoided.' Sample[0] contains profanity list.
- **`AashishKumar/chatml-hinglish-conversation-gpt4`** (`apache-2.0`, `gpt4_translated_formal_hindi`): Unnatural formal/transliterated output ('risaikling abhiyan', 'Main ek AI hoon') + GPT-4 output ToS.
- **`findnitai/english-to-hinglish`** (`apache-2.0`, `mt_aggregated_translation`): Translation pairs (not dialogue) with broken literal MT ('namaste, sada hua tomatoes score mahaan hai').
- **`allenai/sciq`** (`cc-by-nc-3.0`, `crowdsourced_science_qa`): Non-Commercial (CC-BY-NC-3.0).
- **`tatsu-lab/alpaca`** (`cc-by-nc-4.0`, `synthetic_gpt3`): Non-Commercial (CC-BY-NC-4.0) + OpenAI ToS.
- **`HuggingFaceH4/no_robots`** (`cc-by-nc-4.0`, `human_instruction_data`): Non-Commercial (CC-BY-NC-4.0).
- **`naradatum/hinglish-code-switched-conversations-v1`** (`cc-by-nc-4.0`, `code_switched_conversations`): Non-Commercial (CC-BY-NC-4.0).
- **`agarwalayushi/hinglish`** (`cc-by-4.0`, `audio_devanagari_corpus`): 242.9 GB audio dataset containing Devanagari script.
- **`Abhisingh-18/hindi-english-codeswitch-dataset`** (`apache-2.0`, `audio_devanagari_corpus`): 1.28 GB audio dataset containing Devanagari script.
- **`Resvand/Code-Switching_English-Hindi_Synthetic`** (`apache-2.0`, `audio_corpus`): 3.39 GB audio dataset (text-only policy).
- **`raj9rthakur/synthesised-conv-hinglish`** (`NONE`, `unknown`): 30 GB, no license, no README, viewer failed.
- **`fchaubard/funny_bench`** (`apache-2.0`, `tiktok_standup_transcripts`): Part 7.1 verified: 29,729 scraped TikTok stand-up comedy transcripts.
- **`winduald/figlang2020-sarcasm`** (`apache-2.0`, `reddit_twitter_sarcasm_cls`): Part 7.1 verified: Reddit threads + 100% identical train/test parquet SHA-256 + classification task.
