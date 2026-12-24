"""Local-first SQLite FTS5 RAG knowledge system for Bhondu AI."""

from bhondu_ai.rag.answer import DEFAULT_ABSTENTION_MESSAGE, RAGAnswerGenerator, RAGAnswerResult
from bhondu_ai.rag.chunker import chunk_document
from bhondu_ai.rag.cleaner import clean_query, clean_text, clean_transcript_text
from bhondu_ai.rag.ingest import build_document_from_text, ingest_file
from bhondu_ai.rag.pipeline import HybridRAGPipeline
from bhondu_ai.rag.prompt_builder import (
    DEFAULT_SYSTEM_INSTRUCTION,
    NO_CONTEXT_INSTRUCTION,
    build_rag_prompt,
    default_token_counter,
)
from bhondu_ai.rag.query_expansion import (
    DEFAULT_EQUIVALENCE_GROUPS,
    VALID_RETRIEVAL_STRATEGIES,
    QueryExpander,
)
from bhondu_ai.rag.retriever import FTS5Retriever, Retriever
from bhondu_ai.rag.schema import (
    SUPPORTED_DOC_TYPES,
    VALID_APPROVAL_STATUSES,
    Chunk,
    Citation,
    Document,
    DocumentMetadata,
    RAGPromptResult,
    RetrievalResult,
    compute_content_hash,
    make_doc_id,
)
from bhondu_ai.rag.store import SQLiteRAGStore

__all__ = [
    "DEFAULT_ABSTENTION_MESSAGE",
    "DEFAULT_EQUIVALENCE_GROUPS",
    "DEFAULT_SYSTEM_INSTRUCTION",
    "NO_CONTEXT_INSTRUCTION",
    "SUPPORTED_DOC_TYPES",
    "VALID_APPROVAL_STATUSES",
    "VALID_RETRIEVAL_STRATEGIES",
    "Chunk",
    "Citation",
    "Document",
    "DocumentMetadata",
    "FTS5Retriever",
    "HybridRAGPipeline",
    "QueryExpander",
    "RAGAnswerGenerator",
    "RAGAnswerResult",
    "RAGPromptResult",
    "RetrievalResult",
    "Retriever",
    "SQLiteRAGStore",
    "build_document_from_text",
    "build_rag_prompt",
    "chunk_document",
    "clean_query",
    "clean_text",
    "clean_transcript_text",
    "compute_content_hash",
    "default_token_counter",
    "ingest_file",
    "make_doc_id",
]
