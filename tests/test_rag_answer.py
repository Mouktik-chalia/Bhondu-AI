"""Synthetic tests for Phase 16 RAG + BhonduTransformerLM integration."""

from __future__ import annotations

import unittest
from typing import Any

from bhondu_ai.config import GenerationConfig, ModelConfig
from bhondu_ai.generation import GenerationResult
from bhondu_ai.model import BhonduTransformerLM
from bhondu_ai.rag import (
    DEFAULT_ABSTENTION_MESSAGE,
    DocumentMetadata,
    FTS5Retriever,
    HybridRAGPipeline,
    RAGAnswerGenerator,
    SQLiteRAGStore,
    build_document_from_text,
    chunk_document,
)
from bhondu_ai.tokenizer import BPETokenizer
from bhondu_ai.tokenizer.tokenizer_config import BPETokenizerConfig


def _approved_meta(title: str, source: str, language: str = "en") -> DocumentMetadata:
    return DocumentMetadata(
        title=title,
        source=source,
        license_name="CC0-1.0",
        approval_status="approved",
        language=language,
        doc_type="txt",
        source_url=f"https://example.org/{source}",
    )


def _tiny_tokenizer() -> BPETokenizer:
    tok = BPETokenizer(BPETokenizerConfig(vocab_size=280, min_frequency=1))
    tok.train(["Bhondu AI SQLite FTS5", "hello world नमस्ते भारत"])
    return tok


def _mock_text_generator(
    *,
    prompt: str,
    max_new_tokens: int | None = None,
    **kwargs: Any,
) -> GenerationResult:
    return GenerationResult(
        prompt=prompt,
        generated_text="Mock grounded reply [Source 1].",
        full_text=f"{prompt} Mock grounded reply [Source 1].",
        prompt_token_ids=[1, 2, 3],
        generated_token_ids=[4, 5],
        token_ids=[1, 2, 3, 4, 5],
        stopped_on_eos=True,
        num_generated_tokens=2,
        device="cpu",
    )


def _failing_generator(**kwargs: Any) -> GenerationResult:
    raise RuntimeError("simulated CUDA OOM")


class TestRAGAnswerGenerator(unittest.TestCase):
    def _build_store(self) -> SQLiteRAGStore:
        store = SQLiteRAGStore(":memory:")
        doc1 = build_document_from_text(
            "SQLite FTS5 ranks local documents using BM25.",
            _approved_meta("SQLite FTS5", "fts5.txt", "en"),
        )
        doc2 = build_document_from_text(
            "SQLite stores document provenance and license metadata.",
            _approved_meta("SQLite Metadata", "meta.txt", "en"),
        )
        hi_doc = build_document_from_text(
            "भारत की राजधानी नई दिल्ली है।",
            _approved_meta("भारत जानकारी", "hi.txt", "hi"),
        )
        hg_doc = build_document_from_text(
            "bharat ki rajdhani dilli ke baare mein jaankari.",
            _approved_meta("Hinglish KB", "hg.txt", "hinglish"),
        )
        for doc in (doc1, doc2, hi_doc, hg_doc):
            store.add_document(doc, chunk_document(doc, chunk_size=200, overlap=20))
        return store

    def test_successful_retrieval_multiple_citations_and_mock_generator(self) -> None:
        tokenizer = _tiny_tokenizer()
        model = BhonduTransformerLM(
            ModelConfig(
                vocab_size=tokenizer.get_vocab_size(),
                context_length=512,
                n_layers=1,
                n_heads=2,
                d_model=16,
                dropout=0.0,
            )
        )
        with self._build_store() as store:
            rag = HybridRAGPipeline(
                retriever=FTS5Retriever(store),
                top_k=3,
                token_budget=400,
                tokenizer=tokenizer,
                system_instruction="Answer concisely using only sources.",
            )
            answer_gen = RAGAnswerGenerator(
                rag_pipeline=rag,
                model=model,
                tokenizer=tokenizer,
                generation_config=GenerationConfig(max_new_tokens=16, temperature=0.0),
                text_generator=_mock_text_generator,
            )
            result = answer_gen.answer("How does SQLite work?")

            self.assertTrue(result.has_relevant_sources)
            self.assertEqual(result.answer, "Mock grounded reply [Source 1].")
            self.assertGreaterEqual(len(result.citations), 2)
            for idx, citation in enumerate(result.citations, start=1):
                self.assertEqual(citation.label, f"[Source {idx}]")
                self.assertIn(citation.label, result.prompt)
                self.assertTrue(citation.doc_id.startswith("doc_"))
                self.assertTrue(citation.chunk_id.startswith(citation.doc_id))

    def test_real_tiny_transformer_end_to_end_smoke(self) -> None:
        tokenizer = _tiny_tokenizer()
        model = BhonduTransformerLM(
            ModelConfig(
                vocab_size=tokenizer.get_vocab_size(),
                context_length=512,
                n_layers=1,
                n_heads=2,
                d_model=16,
                dropout=0.0,
            )
        )
        with self._build_store() as store:
            rag = HybridRAGPipeline(
                retriever=FTS5Retriever(store),
                top_k=1,
                token_budget=256,
                tokenizer=tokenizer,
                system_instruction="Use sources only.",
            )
            answer_gen = RAGAnswerGenerator(
                rag_pipeline=rag,
                model=model,
                tokenizer=tokenizer,
                generation_config=GenerationConfig(max_new_tokens=4, temperature=0.0),
                seed=42,
                device="cpu",
            )
            result = answer_gen.answer("SQLite FTS5")
            self.assertTrue(result.has_relevant_sources)
            self.assertGreaterEqual(result.generated_tokens, 1)
            self.assertLessEqual(result.generated_tokens, 4)
            self.assertEqual(result.device, "cpu")
            self.assertEqual(len(result.citations), 1)

    def test_no_retrieved_context_abstains_without_fake_citations(self) -> None:
        tokenizer = _tiny_tokenizer()
        model = BhonduTransformerLM(
            ModelConfig(
                vocab_size=tokenizer.get_vocab_size(),
                context_length=512,
                n_layers=1,
                n_heads=2,
                d_model=16,
            )
        )
        with self._build_store() as store:
            rag = HybridRAGPipeline(
                retriever=FTS5Retriever(store),
                top_k=2,
                token_budget=256,
                tokenizer=tokenizer,
                system_instruction="Use sources only.",
            )
            answer_gen = RAGAnswerGenerator(
                rag_pipeline=rag,
                model=model,
                tokenizer=tokenizer,
                generation_config=GenerationConfig(max_new_tokens=8),
                text_generator=_mock_text_generator,
                abstain_when_no_context=True,
            )
            result = answer_gen.answer("zzznonexistenttopic999")
            self.assertFalse(result.has_relevant_sources)
            self.assertEqual(result.citations, [])
            self.assertEqual(result.answer, DEFAULT_ABSTENTION_MESSAGE)
            self.assertEqual(result.generated_tokens, 0)

    def test_generation_failure_and_context_length_errors(self) -> None:
        tokenizer = _tiny_tokenizer()
        small_model = BhonduTransformerLM(
            ModelConfig(
                vocab_size=tokenizer.get_vocab_size(),
                context_length=64,
                n_layers=1,
                n_heads=2,
                d_model=16,
            )
        )
        with self._build_store() as store:
            rag = HybridRAGPipeline(
                retriever=FTS5Retriever(store),
                top_k=2,
                token_budget=400,
                tokenizer=tokenizer,
                system_instruction="Use sources.",
            )
            # Insufficient space left inside context_length for prompt raises ValueError.
            too_long = RAGAnswerGenerator(
                rag_pipeline=rag,
                model=small_model,
                tokenizer=tokenizer,
                generation_config=GenerationConfig(max_new_tokens=60),
                text_generator=_mock_text_generator,
            )
            with self.assertRaises(ValueError):
                too_long.answer("SQLite")

            # Model/generator runtime errors surface cleanly as RuntimeError.
            big_model = BhonduTransformerLM(
                ModelConfig(
                    vocab_size=tokenizer.get_vocab_size(),
                    context_length=512,
                    n_layers=1,
                    n_heads=2,
                    d_model=16,
                )
            )
            failing = RAGAnswerGenerator(
                rag_pipeline=rag,
                model=big_model,
                tokenizer=tokenizer,
                generation_config=GenerationConfig(max_new_tokens=8),
                text_generator=_failing_generator,
            )
            with self.assertRaises(RuntimeError) as ctx:
                failing.answer("SQLite")
            self.assertIn("simulated CUDA OOM", str(ctx.exception))

    def test_hindi_english_and_hinglish_query_preservation(self) -> None:
        tokenizer = _tiny_tokenizer()
        model = BhonduTransformerLM(
            ModelConfig(
                vocab_size=tokenizer.get_vocab_size(),
                context_length=512,
                n_layers=1,
                n_heads=2,
                d_model=16,
            )
        )
        with self._build_store() as store:
            rag = HybridRAGPipeline(
                retriever=FTS5Retriever(store, strategy="combined"),
                top_k=2,
                token_budget=400,
                tokenizer=tokenizer,
                system_instruction="Use sources.",
            )
            answer_gen = RAGAnswerGenerator(
                rag_pipeline=rag,
                model=model,
                tokenizer=tokenizer,
                generation_config=GenerationConfig(max_new_tokens=8),
                text_generator=_mock_text_generator,
            )
            for query in ("SQLite FTS5", "भारत राजधानी दिल्ली", "bharat rajdhani dilli"):
                res = answer_gen.answer(query)
                self.assertEqual(res.query, query)
                self.assertTrue(res.has_relevant_sources)
                self.assertIn(query, res.prompt)


if __name__ == "__main__":
    unittest.main()
