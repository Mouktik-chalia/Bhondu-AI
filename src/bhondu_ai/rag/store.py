"""Local SQLite storage with FTS5 full-text indexing and BM25 ranking."""

from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path
from typing import Any

from bhondu_ai.rag.schema import Chunk, Document, RetrievalResult

# Keep Unicode letters, Devanagari/combining marks, and digits; drop FTS operators/punctuation.
_QUERY_TOKEN_RE = re.compile(r"[^\s\"'():*^+\-;<>=,?.!।/\\|{}\[\]]+")


def _build_safe_fts_query(query: str) -> str:
    """Convert raw user text into a safe, parameterized FTS5 ``OR`` query string."""
    tokens = [tok.strip() for tok in _QUERY_TOKEN_RE.findall(query) if tok.strip()]
    if not tokens:
        return ""
    escaped = ['"' + tok.replace('"', '""') + '"' for tok in tokens]
    return " OR ".join(escaped)


class SQLiteRAGStore:
    """SQLite-backed document & chunk store with an FTS5 BM25 search index."""

    def __init__(self, db_path: str | Path = ":memory:") -> None:
        self.db_path: str = str(db_path)
        if self.db_path != ":memory:":
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._conn: sqlite3.Connection = sqlite3.connect(self.db_path)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON;")
        self._init_schema()

    def _init_schema(self) -> None:
        self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS documents (
                doc_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                source TEXT NOT NULL,
                source_url TEXT,
                doc_type TEXT NOT NULL,
                language TEXT NOT NULL,
                license_name TEXT NOT NULL,
                approval_status TEXT NOT NULL,
                content_hash TEXT NOT NULL UNIQUE,
                created_at TEXT NOT NULL,
                ingested_at TEXT NOT NULL,
                extra_json TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS chunks (
                chunk_id TEXT PRIMARY KEY,
                doc_id TEXT NOT NULL,
                chunk_index INTEGER NOT NULL,
                text TEXT NOT NULL,
                char_start INTEGER NOT NULL,
                char_end INTEGER NOT NULL,
                title TEXT NOT NULL,
                source TEXT NOT NULL,
                source_url TEXT,
                license_name TEXT NOT NULL,
                language TEXT NOT NULL,
                doc_type TEXT NOT NULL,
                metadata_json TEXT NOT NULL,
                FOREIGN KEY (doc_id) REFERENCES documents(doc_id) ON DELETE CASCADE
            );

            CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(
                chunk_id UNINDEXED,
                title,
                text,
                tokenize = 'unicode61 remove_diacritics 0'
            );
            """
        )
        self._conn.commit()

    def close(self) -> None:
        """Close the underlying SQLite connection."""
        self._conn.close()

    def __enter__(self) -> SQLiteRAGStore:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    def has_document_hash(self, content_hash: str) -> bool:
        """Return ``True`` if a document with ``content_hash`` is already stored."""
        row = self._conn.execute(
            "SELECT 1 FROM documents WHERE content_hash = ? LIMIT 1;",
            (content_hash,),
        ).fetchone()
        return row is not None

    def add_document(self, document: Document, chunks: list[Chunk]) -> bool:
        """Insert a document and its chunks atomically.

        Returns ``True`` if inserted, or ``False`` if skipped as an exact
        duplicate (matching ``content_hash``).
        """
        if document.approval_status != "approved":
            raise ValueError(
                f"Refusing to store unapproved document '{document.title}' "
                f"(status={document.approval_status!r})."
            )
        if self.has_document_hash(document.content_hash):
            return False

        with self._conn:
            self._conn.execute(
                """
                INSERT INTO documents (
                    doc_id, title, source, source_url, doc_type, language,
                    license_name, approval_status, content_hash, created_at,
                    ingested_at, extra_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    document.doc_id,
                    document.title,
                    document.source,
                    document.source_url,
                    document.doc_type,
                    document.language,
                    document.license_name,
                    document.approval_status,
                    document.content_hash,
                    document.created_at,
                    document.ingested_at,
                    json.dumps(document.extra, ensure_ascii=False),
                ),
            )
            for chunk in chunks:
                self._conn.execute(
                    """
                    INSERT INTO chunks (
                        chunk_id, doc_id, chunk_index, text, char_start, char_end,
                        title, source, source_url, license_name, language, doc_type,
                        metadata_json
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                    """,
                    (
                        chunk.chunk_id,
                        chunk.doc_id,
                        chunk.chunk_index,
                        chunk.text,
                        chunk.char_start,
                        chunk.char_end,
                        chunk.title,
                        chunk.source,
                        chunk.source_url,
                        chunk.license_name,
                        chunk.language,
                        chunk.doc_type,
                        json.dumps(chunk.metadata, ensure_ascii=False),
                    ),
                )
                self._conn.execute(
                    "INSERT INTO chunks_fts (chunk_id, title, text) VALUES (?, ?, ?);",
                    (chunk.chunk_id, chunk.title, chunk.text),
                )

        return True

    def count_documents(self) -> int:
        row = self._conn.execute("SELECT COUNT(*) FROM documents;").fetchone()
        return int(row[0])

    def count_chunks(self) -> int:
        row = self._conn.execute("SELECT COUNT(*) FROM chunks;").fetchone()
        return int(row[0])

    def search_fts(
        self,
        query: str,
        top_k: int = 3,
        language: str | None = None,
    ) -> list[RetrievalResult]:
        """Search indexed chunks using FTS5 BM25 ranking (higher score = better match)."""
        if top_k < 1:
            raise ValueError(f"top_k must be >= 1, got {top_k}.")

        safe_query = _build_safe_fts_query(query)
        if not safe_query:
            return []

        params: list[Any] = [safe_query]
        language_clause = ""
        if language is not None:
            language_clause = "AND c.language = ?"
            params.append(language)
        params.append(top_k)

        sql = f"""
            SELECT
                c.chunk_id,
                c.doc_id,
                c.chunk_index,
                c.text,
                c.title,
                c.source,
                c.source_url,
                c.license_name,
                c.language,
                c.doc_type,
                c.metadata_json,
                bm25(chunks_fts, 0.0, 1.5, 1.0) AS rank_score
            FROM chunks_fts
            JOIN chunks AS c ON c.chunk_id = chunks_fts.chunk_id
            WHERE chunks_fts MATCH ?
            {language_clause}
            ORDER BY rank_score ASC, c.chunk_index ASC
            LIMIT ?;
        """
        rows = self._conn.execute(sql, tuple(params)).fetchall()

        results: list[RetrievalResult] = []
        for row in rows:
            # SQLite bm25() is lower/more-negative for better matches; negate so higher is better.
            score = -float(row["rank_score"])
            results.append(
                RetrievalResult(
                    chunk_id=row["chunk_id"],
                    doc_id=row["doc_id"],
                    chunk_index=int(row["chunk_index"]),
                    text=row["text"],
                    score=score,
                    title=row["title"],
                    source=row["source"],
                    source_url=row["source_url"],
                    license_name=row["license_name"],
                    language=row["language"],
                    doc_type=row["doc_type"],
                    metadata=json.loads(row["metadata_json"]),
                )
            )
        return results
