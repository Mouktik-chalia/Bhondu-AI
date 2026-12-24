# Bhondu AI — Phase 14 RAG Implementation Guide

This document summarizes the local-first SQLite FTS5 RAG subsystem implemented under `src/bhondu_ai/rag/`.

## Modules

| File | Responsibility |
| --- | --- |
| `schema.py` | `DocumentMetadata`, `Document`, `Chunk`, `RetrievalResult`, `Citation`, `RAGPromptResult`, SHA-256 content hashing, approval validation. |
| `cleaner.py` | Reuses `bhondu_ai.data.pipeline.normalize_text()` for Unicode NFC normalization; preserves Hindi/Devanagari marks, punctuation, and paragraph breaks; strips transcript timestamps. |
| `ingest.py` | Read-only ingestion for `.txt`, `.md`/`.markdown`, `.srt`/`.vtt`/`.transcript`, and optional `.pdf` (behind `pypdf`). Rejects missing or unapproved provenance. |
| `chunker.py` | Overlapping chunker preferring paragraph, newline, sentence (`।`, `.`, `?`, `!`), and word boundaries while enforcing `len(chunk.text) <= chunk_size` and attaching full metadata. |
| `store.py` | `SQLiteRAGStore` with `documents`, `chunks`, and `chunks_fts` (FTS5, `unicode61 remove_diacritics 0`), SHA-256 duplicate skipping, parameterized SQL, and BM25 ranking (negated so higher score = better match). |
| `query_expansion.py` | Deterministic offline `QueryExpander` with bidirectional Hinglish <-> Devanagari equivalence groups, protected-token guards (numbers, acronyms, technical IDs, proper names), and `VALID_RETRIEVAL_STRATEGIES`. |
| `retriever.py` | `Retriever` protocol and `FTS5Retriever` supporting `"original"`, `"expanded"`, and `"combined"` strategies (top-k, `min_score`, empty-query safety, discounted expanded weighting, and deduplication). |
| `prompt_builder.py` | Token-budget-aware prompt construction with `[Source 1]`, `[Source 2]`, ... labels and anti-hallucination / no-fake-citation instructions for English, Hindi, and Hinglish. |
| `pipeline.py` | `HybridRAGPipeline` connecting query cleaning -> retrieval -> prompt construction (`RAGPromptResult`). |
| `answer.py` | `RAGAnswerGenerator` and `RAGAnswerResult` connecting `HybridRAGPipeline` to `BhonduTransformerLM` via `generate_text()`, with strict context-budget checks, optional abstention, injectable `text_generator`, and preserved citation provenance. |

## Retrieval Strategies (Phase 15)

| Strategy | Behavior |
| --- | --- |
| `"original"` *(default)* | Queries only the cleaned user query (backwards-compatible). |
| `"expanded"` | Queries deterministic Hinglish <-> Devanagari lexical variants (falls back to original if no term expands). |
| `"combined"` | Runs the original query (weight `1.0`) plus expanded variants (discounted `expanded_weight=0.85`), deduplicates by chunk/text keeping the highest score, and ranks exact matches ahead of expanded matches. |

## End-to-End RAG Answer Generation (Phase 16)

```text
User Query
  -> HybridRAGPipeline.prepare() (clean + retrieve + token-budgeted prompt + [Source N] labels)
  -> RAGAnswerGenerator._resolve_prompt_budget() (caps to model.config.context_length - max_new_tokens)
  -> Abstain if no relevant sources & abstain_when_no_context=True
  -> generate_text(model, tokenizer, prompt, ...)
  -> RAGAnswerResult(query, answer, prompt, citations, retrieved, has_relevant_sources, ...)
```

```python
from bhondu_ai.config import GenerationConfig
from bhondu_ai.generation import load_model_for_inference
from bhondu_ai.rag import (
    DocumentMetadata,
    FTS5Retriever,
    HybridRAGPipeline,
    RAGAnswerGenerator,
    SQLiteRAGStore,
    build_document_from_text,
    chunk_document,
)
from bhondu_ai.tokenizer import BPETokenizer

tokenizer = BPETokenizer.load("data/tokenizer")
model, project_cfg, _meta = load_model_for_inference(
    "checkpoints/model.pt",
    device="cpu",
    tokenizer=tokenizer,
)

with SQLiteRAGStore("data/rag/knowledge.db") as store:
    meta = DocumentMetadata(
        title="Bhondu Notes",
        source="synthetic/notes.txt",
        license_name="CC0-1.0",
        approval_status="approved",
        language="en",
    )
    doc = build_document_from_text("Bhondu AI supports local SQLite FTS5 search.", meta)
    store.add_document(doc, chunk_document(doc, chunk_size=200, overlap=20))

    rag = HybridRAGPipeline(
        retriever=FTS5Retriever(store, strategy="combined"),
        top_k=2,
        token_budget=180,
        tokenizer=tokenizer,
    )
    answer_gen = RAGAnswerGenerator(
        rag_pipeline=rag,
        model=model,
        tokenizer=tokenizer,
        generation_config=GenerationConfig(max_new_tokens=32, temperature=0.8),
        abstain_when_no_context=True,
    )
    result = answer_gen.answer("How does Bhondu AI search locally?")
    print(result.answer)
    print(result.citations)
```

## Known Limitations
- **Untrained model quality:** With no trained checkpoint yet, end-to-end generation runs cleanly as a pipeline but outputs random/uninformative text until `BhonduTransformerLM` is trained on an approved corpus.
- **Query expansion is NOT equivalent to semantic multilingual embeddings:** The deterministic dictionary only bridges common explicitly listed Hinglish <-> Devanagari words. Synonyms, paraphrases, rare spellings, morphology, and conceptual matches across languages require a future multilingual dense embedding retriever behind the `Retriever` protocol.
- **No external API or LLM query rewriting:** Stays 100% offline and deterministic.
- **Small context window (`256`):** Long prompts/instructions plus retrieved chunks can exceed `context_length - max_new_tokens`; `RAGAnswerGenerator` fails loudly with `ValueError` rather than silently truncating citations.
- **Optional PDF support:** Requires installing `pypdf` separately (not added to core dependencies).
