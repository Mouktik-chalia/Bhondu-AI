"""Synthetic unit tests for Bhondu AI's Phase 14 local RAG knowledge system."""

from __future__ import annotations

import tempfile
import unicodedata
import unittest
from pathlib import Path

from bhondu_ai.rag import (
    DocumentMetadata,
    FTS5Retriever,
    HybridRAGPipeline,
    QueryExpander,
    SQLiteRAGStore,
    build_document_from_text,
    build_rag_prompt,
    chunk_document,
    clean_text,
    clean_transcript_text,
    ingest_file,
)


def _approved_meta(
    title: str = "Sample Doc",
    source: str = "synthetic/sample.txt",
    language: str = "en",
    doc_type: str = "txt",
    license_name: str = "CC0-1.0",
) -> DocumentMetadata:
    return DocumentMetadata(
        title=title,
        source=source,
        license_name=license_name,
        approval_status="approved",
        language=language,
        doc_type=doc_type,
        source_url="https://example.org/synthetic",
    )


class TestRAGCleanerAndIngest(unittest.TestCase):
    def test_unicode_normalization_and_paragraph_preservation(self) -> None:
        # NFD decomposed Devanagari + excessive spaces + 4 newlines.
        raw = unicodedata.normalize("NFD", "नमस्ते   दुनिया!") + "\r\n\r\n\r\n\r\nHello    world."
        cleaned = clean_text(raw)
        self.assertEqual(cleaned, unicodedata.normalize("NFC", "नमस्ते दुनिया!\n\nHello world."))

    def test_transcript_timestamp_cleaning(self) -> None:
        raw = "1\n00:00:01,000 --> 00:00:03,000\n[00:01] Namaste dosto, welcome!\n"
        cleaned = clean_transcript_text(raw)
        self.assertEqual(cleaned, "Namaste dosto, welcome!")

    def test_ingest_txt_md_and_transcript_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            base = Path(tmpdir)
            txt = base / "note.txt"
            md = base / "guide.md"
            tr = base / "talk.srt"
            txt.write_text("Bhondu AI uses a local knowledge base.", encoding="utf-8")
            md.write_text("# Heading\n\nMarkdown content here.", encoding="utf-8")
            tr.write_text(
                "1\n00:00:01,000 --> 00:00:04,000\nHindi seekhna easy hai.\n",
                encoding="utf-8",
            )

            doc_txt = ingest_file(txt, _approved_meta(title="TXT", doc_type="txt"))
            doc_md = ingest_file(md, _approved_meta(title="MD", doc_type="md"))
            doc_tr = ingest_file(tr, _approved_meta(title="TR", doc_type="transcript"))

            self.assertIn("local knowledge base", doc_txt.content)
            self.assertIn("# Heading", doc_md.content)
            self.assertEqual(doc_tr.content, "Hindi seekhna easy hai.")

    def test_missing_or_unapproved_metadata_rejected(self) -> None:
        with self.assertRaises(ValueError):
            build_document_from_text(
                "Some text",
                DocumentMetadata(
                    title="Unapproved",
                    source="synthetic",
                    license_name="CC0-1.0",
                    approval_status="pending_review",
                ),
            )
        with self.assertRaises(ValueError):
            build_document_from_text(
                "Some text",
                DocumentMetadata(
                    title="",
                    source="synthetic",
                    license_name="CC0-1.0",
                    approval_status="approved",
                ),
            )
        with self.assertRaises(ValueError):
            build_document_from_text(
                "Some text",
                DocumentMetadata(
                    title="Rejected",
                    source="synthetic",
                    license_name="CC0-1.0",
                    approval_status="rejected",
                ),
            )


class TestRAGChunker(unittest.TestCase):
    def test_chunk_limits_overlap_and_metadata(self) -> None:
        text = (
            "First paragraph about Bhondu AI architecture and local storage.\n\n"
            "Second paragraph explains SQLite FTS5 indexing for English and Hindi.\n\n"
            "Third paragraph covers Hinglish queries and safe source citations."
        )
        doc = build_document_from_text(text, _approved_meta(title="Chunk Test", language="en"))
        chunks = chunk_document(doc, chunk_size=80, overlap=15)

        self.assertGreaterEqual(len(chunks), 3)
        for idx, chunk in enumerate(chunks):
            self.assertEqual(chunk.chunk_index, idx)
            self.assertLessEqual(len(chunk.text), 80)
            self.assertEqual(chunk.doc_id, doc.doc_id)
            self.assertEqual(chunk.title, "Chunk Test")
            self.assertEqual(chunk.source, doc.source)
            self.assertEqual(chunk.license_name, "CC0-1.0")

        with self.assertRaises(ValueError):
            chunk_document(doc, chunk_size=50, overlap=50)
        with self.assertRaises(ValueError):
            chunk_document(doc, chunk_size=0, overlap=0)


class TestRAGStoreAndRetriever(unittest.TestCase):
    def test_english_hindi_hinglish_fts5_search_and_ranking(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "rag.db"
            with SQLiteRAGStore(db_path) as store:
                en_doc = build_document_from_text(
                    "Python Transformers use causal self attention masks for decoding.",
                    _approved_meta(title="Transformer Guide", source="en.txt", language="en"),
                )
                hi_doc = build_document_from_text(
                    "भारत की राजधानी नई दिल्ली है और यहाँ हिंदी बोली जाती है।",
                    _approved_meta(title="भारत जानकारी", source="hi.txt", language="hi"),
                )
                hinglish_doc = build_document_from_text(
                    "Bhondu AI ko local laptop par test karna bahut aasaan hai.",
                    _approved_meta(title="Setup Hinglish", source="hg.txt", language="hinglish"),
                )

                self.assertTrue(store.add_document(en_doc, chunk_document(en_doc, 200, 20)))
                self.assertTrue(store.add_document(hi_doc, chunk_document(hi_doc, 200, 20)))
                self.assertTrue(
                    store.add_document(hinglish_doc, chunk_document(hinglish_doc, 200, 20))
                )
                # Duplicate ingestion is safely skipped.
                self.assertFalse(store.add_document(en_doc, chunk_document(en_doc, 200, 20)))
                self.assertEqual(store.count_documents(), 3)

                retriever = FTS5Retriever(store)

                en_hits = retriever.retrieve("causal self attention", top_k=2)
                self.assertGreaterEqual(len(en_hits), 1)
                self.assertEqual(en_hits[0].title, "Transformer Guide")
                self.assertGreater(en_hits[0].score, 0.0)

                hi_hits = retriever.retrieve("नई दिल्ली", top_k=2)
                self.assertGreaterEqual(len(hi_hits), 1)
                self.assertEqual(hi_hits[0].language, "hi")
                self.assertIn("दिल्ली", hi_hits[0].text)

                hg_hits = retriever.retrieve("local laptop test", top_k=2)
                self.assertGreaterEqual(len(hg_hits), 1)
                self.assertEqual(hg_hits[0].source, "hg.txt")

                # Empty query and zero-match query return empty list safely.
                self.assertEqual(retriever.retrieve("   "), [])
                self.assertEqual(retriever.retrieve("zzzznonexistenttoken999"), [])

                # SQL injection / FTS syntax payload is handled safely via parameters.
                injection_hits = retriever.retrieve("foo'; DROP TABLE chunks; -- \"(*)")
                self.assertIsInstance(injection_hits, list)
                self.assertEqual(store.count_documents(), 3)
                self.assertEqual(store.count_chunks(), 3)


class TestRAGPromptBuilderAndPipeline(unittest.TestCase):
    def test_prompt_token_budget_and_source_integrity(self) -> None:
        with SQLiteRAGStore(":memory:") as store:
            doc1 = build_document_from_text(
                "SQLite FTS5 provides fast BM25 keyword ranking on local devices.",
                _approved_meta(title="SQLite FTS5", source="fts5.md", language="en"),
            )
            doc2 = build_document_from_text(
                "SQLite stores documents, chunks, and provenance metadata safely.",
                _approved_meta(title="SQLite Storage", source="storage.md", language="en"),
            )
            store.add_document(doc1, chunk_document(doc1, 200, 20))
            store.add_document(doc2, chunk_document(doc2, 200, 20))

            pipeline = HybridRAGPipeline(
                retriever=FTS5Retriever(store),
                top_k=3,
                token_budget=140,
            )
            result = pipeline.prepare("How does SQLite FTS5 work?")

            self.assertTrue(result.has_relevant_sources)
            self.assertLessEqual(result.estimated_prompt_tokens, 140)
            self.assertGreaterEqual(len(result.citations), 1)
            for idx, citation in enumerate(result.citations, start=1):
                expected_label = f"[Source {idx}]"
                self.assertEqual(citation.label, expected_label)
                self.assertIn(expected_label, result.prompt)
            self.assertIn("Do not invent facts or citations", result.prompt)

            # Tight budget excludes oversized chunks cleanly without crashing.
            prompt_small, cites_small, _ = build_rag_prompt(
                query="SQLite",
                retrieved=result.retrieved,
                token_budget=20,
            )
            self.assertEqual(cites_small, [])
            self.assertIn("No matching knowledge-base sources", prompt_small)

            # No-match query produces safe abstention instruction and no citations.
            empty_res = pipeline.prepare("completelyunknownwordxyz")
            self.assertFalse(empty_res.has_relevant_sources)
            self.assertEqual(empty_res.citations, [])
            self.assertIn("No matching knowledge-base sources", empty_res.prompt)


class TestMultilingualQueryExpansion(unittest.TestCase):
    def test_protects_numbers_technical_terms_and_proper_names(self) -> None:
        expander = QueryExpander(protected_terms={"Bhondu"})
        for term in ("PyTorch", "SQLite", "FTS5", "LLM", "RAG", "2026", "Bhondu", "v0.1"):
            self.assertEqual(expander.token_variants(term), [])

        # Common Hinglish/Devanagari words expand deterministically.
        self.assertIn("भारत", expander.token_variants("bharat"))
        self.assertIn("bharat", expander.token_variants("भारत"))
        self.assertEqual(expander.expand("   "), [])

    def test_hinglish_query_matches_devanagari_and_vice_versa(self) -> None:
        with SQLiteRAGStore(":memory:") as store:
            hi_doc = build_document_from_text(
                "भारत की राजधानी नई दिल्ली है। यहाँ इतिहास, विज्ञान और जानकारी उपलब्ध है।",
                _approved_meta(title="भारत ज्ञान", source="hi_kb.txt", language="hi"),
            )
            hg_doc = build_document_from_text(
                "bharat ki rajdhani dilli ke baare mein jaankari yahan aasaan hai.",
                _approved_meta(title="Hinglish KB", source="hg_kb.txt", language="hinglish"),
            )
            en_doc = build_document_from_text(
                "PyTorch tensors and SQLite FTS5 indexing run locally on CPU.",
                _approved_meta(title="Tech EN", source="en_tech.txt", language="en"),
            )
            store.add_document(hi_doc, chunk_document(hi_doc, 200, 20))
            store.add_document(hg_doc, chunk_document(hg_doc, 200, 20))
            store.add_document(en_doc, chunk_document(en_doc, 200, 20))

            # Original-only strategy misses cross-script Devanagari doc for Hinglish query.
            orig_retriever = FTS5Retriever(store, strategy="original")
            self.assertFalse(
                any(r.language == "hi" for r in orig_retriever.retrieve("bharat rajdhani dilli"))
            )

            # Combined strategy matches BOTH Hinglish & Devanagari docs without duplicates.
            combined_retriever = FTS5Retriever(store, strategy="combined")
            hits_hg = combined_retriever.retrieve("bharat rajdhani dilli", top_k=3)
            self.assertEqual(len(hits_hg), len({h.chunk_id for h in hits_hg}))
            self.assertTrue(any(h.language == "hi" for h in hits_hg))
            self.assertTrue(any(h.language == "hinglish" for h in hits_hg))

            # Devanagari query matches Hinglish doc under expanded/combined strategies.
            hits_hi = combined_retriever.retrieve("भारत दिल्ली जानकारी", top_k=3)
            self.assertTrue(any(h.language == "hi" for h in hits_hi))
            self.assertTrue(any(h.language == "hinglish" for h in hits_hi))
            # Exact-script original match ranks at least as high as cross-script expanded match.
            self.assertEqual(hits_hi[0].language, "hi")

            # English technical query matches English doc cleanly.
            en_hits = combined_retriever.retrieve("PyTorch SQLite FTS5", top_k=2)
            self.assertGreaterEqual(len(en_hits), 1)
            self.assertEqual(en_hits[0].title, "Tech EN")

            # Expanded strategy works and falls back to original when no expansion applies.
            exp_hits = combined_retriever.retrieve("PyTorch", top_k=2, strategy="expanded")
            self.assertEqual(len(exp_hits), 1)
            self.assertEqual(exp_hits[0].title, "Tech EN")

            # Empty and invalid strategy handling.
            self.assertEqual(combined_retriever.retrieve("", top_k=3), [])
            with self.assertRaises(ValueError):
                FTS5Retriever(store, strategy="semantic_magic")
            with self.assertRaises(ValueError):
                combined_retriever.retrieve("hindi", strategy="unknown_mode")


if __name__ == "__main__":
    unittest.main()
