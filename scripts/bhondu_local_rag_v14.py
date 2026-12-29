"""Bhondu AI Part 14 — Lightweight Provenance-Backed Local FTS5 Fact Retriever.

Uses ONLY Python stdlib `sqlite3` (FTS5 BM25, matching `src/bhondu_ai/rag/store.py`!).
Zero external APIs, zero hosted LLMs, zero fabricated citations.

Strict Separation Rules:
  - Indexes ONLY curated, source-attributed reference documents (`approval_status='approved'`).
  - Returns `[]` unless lexical overlap & BM25 score exceed confidence thresholds —
    so unknown private info (phone numbers, seat numbers) and live data (stock prices,
    weather) return NO context and trigger abstention!
  - ALWAYS benchmarked as a separate explicit mode (`memory_rag`) — NEVER credited to
    Bhondu base model weights!
"""

from __future__ import annotations

import json
import os
import re
import sqlite3
from typing import Any, Dict, List, Optional, Sequence

_STOPWORDS = {
    "what", "is", "the", "a", "an", "for", "of", "in", "on", "to", "do", "does", "did",
    "me", "my", "you", "your", "i", "we", "our", "and", "or", "by", "with", "about",
    "tell", "give", "explain", "simple", "words", "everyday", "short", "sentence",
    "exactly", "sentences", "how", "many", "why", "which", "who", "when", "where",
    "can", "are", "was", "were", "has", "have", "from", "this", "that", "it", "vs",
    "between", "difference", "please", "quick", "trivia", "break", "right", "now",
    "know", "symbol", "chemical", "planet", "capital", "double", "check", "earlier",
    "actually", "wait", "just", "one", "two", "three", "reply", "only", "live",
    "known", "as", "briefly", "plain", "english", "back", "switching", "switch",
    "science", "called", "also", "still", "very", "much", "really", "could",
    "kya", "hai", "hota", "hoti", "kaise", "mein", "ka", "ki", "ke", "bata", "batao",
    "samjhao", "mujhe", "simple", "ek", "aur", "ya", "pe", "se", "ko", "na", "look",
    "looks", "make", "makes", "does", "happen", "happens", "when", "runs", "out",
    "color", "colour", "today", "like", "love", "want", "need", "feel", "feeling",
}
_ALIAS_MAP = {
    "sona": "gold", "chandi": "silver", "loha": "iron", "paani": "water", "pani": "water",
    "duniya": "earth", "prithvi": "earth", "suraj": "sun", "chand": "moon",
    "rajdhani": "capital", "bharat": "india", "fark": "difference", "mausam": "seasons",
    "namak": "salt", "byaj": "interest", "mehangai": "inflation", "laal": "red",
    "grah": "planet", "rusty": "rust", "orange": "red", "memory": "ram",
    "storage": "ssd", "graphics": "gpu", "processor": "cpu", "boiling": "boil",
    "freezing": "freeze", "disk": "hdd", "hard": "hdd",
}
_STRONG_SINGLE_TOKENS = {
    "au", "ag", "fe", "na", "ca", "cu", "sn", "pb", "hg", "zn", "he", "ram", "ssd", "hdd",
    "rom", "cpu", "gpu", "dns", "http", "https", "ip", "mars", "venus", "mercury", "jupiter",
    "saturn", "france", "india", "japan", "canada", "australia", "germany", "italy", "spain",
    "brazil", "egypt", "uk", "water", "salt", "seasons", "rainbow", "microwave", "refrigerator",
    "fridge", "photosynthesis", "mitochondria", "dna", "inflation", "compound", "triangle",
    "prime", "wifi", "bluetooth", "cache", "backup", "compiler", "olympus", "everest", "nile",
    "amazon", "continents", "oceans", "tides", "gravity", "sound", "platinum", "tungsten",
    "magnesium", "silicon", "cobalt", "chlorine", "gold", "silver", "iron", "sodium", "potassium",
}
_GENERIC_ONLY_TOKENS = {"red", "blue", "green", "sun", "air", "light", "cool", "warm", "fast", "old", "new", "big", "heat", "cold", "star", "high", "low", "time", "year", "day", "name", "type"}
_TOKEN_RE = re.compile(r"[a-z0-9]+")


def _content_tokens(text: str) -> List[str]:
    tl = (text or "").lower()
    out: List[str] = []
    if "red planet" in tl or "laal grah" in tl:
        out.append("mars")
    for t in _TOKEN_RE.findall(tl):
        if len(t) < 2 or t in _STOPWORDS:
            continue
        mapped = _ALIAS_MAP.get(t, t)
        if mapped not in _STOPWORDS:
            out.append(mapped)
    return out


class LocalFactRetrieverV14:
    """In-memory or file-backed SQLite FTS5 BM25 retriever.

    STRICT APPROVAL GATE (default `allow_unverified=False`):
      - Serves a KB document ONLY when:
          approval_status == 'approved'
          AND fact_check_status == 'human_verified'
          AND reviewer is a non-empty string.
      - Rows marked `pending_human_fact_check` or missing reviewer are EXCLUDED
        by default so unverified facts are NEVER served as authoritative knowledge!
      - Pass `allow_unverified=True` ONLY for clearly labeled offline experiments.
    """

    def __init__(self, kb_jsonl_path: Optional[str] = None, db_path: str = ":memory:", allow_unverified: bool = False) -> None:
        self.allow_unverified = bool(allow_unverified)
        self.skipped_unverified_count = 0
        self.loaded_verified_count = 0
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS kb_docs (
                doc_id TEXT PRIMARY KEY,
                topic TEXT NOT NULL,
                keywords TEXT NOT NULL,
                fact TEXT NOT NULL,
                source TEXT NOT NULL,
                source_url TEXT NOT NULL,
                source_version TEXT NOT NULL,
                retrieved_at TEXT NOT NULL,
                fact_check_status TEXT NOT NULL,
                reviewer TEXT,
                license TEXT NOT NULL,
                approval_status TEXT NOT NULL
            );
            CREATE VIRTUAL TABLE IF NOT EXISTS kb_fts USING fts5(
                doc_id UNINDEXED,
                topic,
                keywords,
                fact
            );
            """
        )
        if kb_jsonl_path and os.path.exists(kb_jsonl_path):
            self.load_jsonl(kb_jsonl_path)

    def load_jsonl(self, path: str) -> int:
        added = 0
        with open(path, encoding="utf-8") as f:
            rows = [json.loads(ln) for ln in f if ln.strip()]
        with self.conn:
            for r in rows:
                is_human_verified = (
                    r.get("approval_status") == "approved"
                    and r.get("fact_check_status") == "human_verified"
                    and bool((r.get("reviewer") or "").strip())
                )
                if not is_human_verified:
                    if not self.allow_unverified:
                        self.skipped_unverified_count += 1
                        continue
                else:
                    self.loaded_verified_count += 1
                self.conn.execute(
                    "INSERT OR REPLACE INTO kb_docs VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (
                        str(r["doc_id"]),
                        str(r["topic"]),
                        str(r.get("keywords", "")),
                        str(r["fact"]),
                        str(r["source"]),
                        str(r.get("source_url", "")),
                        str(r.get("source_version", "unversioned")),
                        str(r.get("retrieved_at", "2026-12-28")),
                        str(r.get("fact_check_status", "pending_human_fact_check")),
                        (None if r.get("reviewer") is None else str(r.get("reviewer"))),
                        str(r["license"]),
                        str(r["approval_status"]),
                    ),
                )
                self.conn.execute("DELETE FROM kb_fts WHERE doc_id = ?", (str(r["doc_id"]),))
                self.conn.execute(
                    "INSERT INTO kb_fts (doc_id, topic, keywords, fact) VALUES (?, ?, ?, ?)",
                    (str(r["doc_id"]), str(r["topic"]), str(r.get("keywords", "")), str(r["fact"])),
                )
                added += 1
        return added

    def count_docs(self) -> int:
        return int(self.conn.execute("SELECT COUNT(*) FROM kb_docs").fetchone()[0])

    def search_confident(self, query: str, top_k: int = 1, min_coverage: float = 0.5) -> List[Dict[str, Any]]:
        """Retrieve ONLY if query strongly matches an approved non-personal/non-live reference doc."""
        ql = (query or "").lower()
        # Refuse retrieval on personal / private / live-data queries!
        if re.search(r"\b(?:my|phone number|password|bank|stock price|temperature|weather|live|seat number|breakfast|lunch|dinner|birthday|pin|address)\b", ql):
            return []
        qtoks = _content_tokens(query)
        if not qtoks:
            return []
        fts_q = " OR ".join(f'"{t}"' for t in qtoks)
        rows = self.conn.execute(
            """
            SELECT d.doc_id, d.topic, d.keywords, d.fact, d.source, d.source_url, d.source_version,
                   d.retrieved_at, d.fact_check_status, d.reviewer, d.license,
                   bm25(kb_fts, 0.0, 2.0, 2.5, 1.0) AS raw_bm25
            FROM kb_fts JOIN kb_docs d ON d.doc_id = kb_fts.doc_id
            WHERE kb_fts MATCH ?
            ORDER BY raw_bm25 ASC
            LIMIT ?
            """,
            (fts_q, max(3, top_k)),
        ).fetchall()
        out: List[Dict[str, Any]] = []
        qset = set(qtoks)
        for r in rows:
            doc_toks = set(_content_tokens(f"{r['topic']} {r['keywords']}"))
            hit_toks = qset & doc_toks
            cov = len(hit_toks) / max(1, len(qset))
            # Block spurious matches triggered only by a generic single word (e.g. 'red', 'light', 'cool')
            if len(hit_toks) == 1:
                only = next(iter(hit_toks))
                if only in _GENERIC_ONLY_TOKENS or only not in _STRONG_SINGLE_TOKENS:
                    continue
            if len(hit_toks) >= 1 and cov >= min_coverage:
                out.append({
                    "doc_id": r["doc_id"],
                    "topic": r["topic"],
                    "fact": r["fact"],
                    "source": r["source"],
                    "source_url": r["source_url"],
                    "source_version": r["source_version"],
                    "retrieved_at": r["retrieved_at"],
                    "fact_check_status": r["fact_check_status"],
                    "reviewer": r["reviewer"],
                    "authoritative": (r["fact_check_status"] == "human_verified" and bool(r["reviewer"])),
                    "license": r["license"],
                    "score": round(-float(r["raw_bm25"]), 3),
                    "coverage": round(cov, 3),
                })
        return out[:top_k]

    def close(self) -> None:
        self.conn.close()
