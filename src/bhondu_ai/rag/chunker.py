"""Boundary-aware overlapping text chunker for Bhondu AI's RAG pipeline."""

from __future__ import annotations

from bhondu_ai.rag.schema import Chunk, Document


def chunk_document(
    document: Document,
    chunk_size: int = 300,
    overlap: int = 50,
) -> list[Chunk]:
    """Split ``document.content`` into bounded, overlapping ``Chunk`` objects.

    Prefers paragraph (``\\n\\n``), line (``\\n``), sentence, and whitespace
    boundaries when practical, while guaranteeing every chunk has length
    ``<= chunk_size`` and retains source metadata.
    """
    if chunk_size < 1:
        raise ValueError(f"chunk_size must be >= 1, got {chunk_size}.")
    if overlap < 0:
        raise ValueError(f"overlap must be >= 0, got {overlap}.")
    if overlap >= chunk_size:
        raise ValueError(
            f"overlap ({overlap}) must be strictly less than chunk_size ({chunk_size})."
        )

    text = document.content
    if not text or not text.strip():
        return []

    total_len = len(text)
    chunks: list[Chunk] = []
    start = 0
    chunk_index = 0

    while start < total_len:
        target_end = min(start + chunk_size, total_len)
        end = target_end

        if target_end < total_len:
            window = text[start:target_end]
            # Prefer paragraph boundary, then newline, then sentence, then space.
            split_pos = -1
            for sep in ("\n\n", "\n", "। ", ". ", "? ", "! ", " "):
                candidate = window.rfind(sep)
                if candidate > overlap and candidate + len(sep) <= chunk_size:
                    split_pos = candidate + (len(sep) if sep != "\n\n" else 0)
                    break
            if split_pos != -1:
                end = start + split_pos

        slice_text = text[start:end].strip()
        if slice_text:
            chunks.append(
                Chunk(
                    chunk_id=f"{document.doc_id}_c{chunk_index}",
                    doc_id=document.doc_id,
                    chunk_index=chunk_index,
                    text=slice_text,
                    char_start=start,
                    char_end=end,
                    title=document.title,
                    source=document.source,
                    license_name=document.license_name,
                    language=document.language,
                    doc_type=document.doc_type,
                    source_url=document.source_url,
                    metadata=dict(document.extra),
                )
            )
            chunk_index += 1

        if end >= total_len:
            break

        next_start = end - overlap
        if next_start <= start:
            next_start = start + max(1, chunk_size - overlap)
        start = next_start

    return chunks
