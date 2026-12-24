"""Read-only document ingestion with provenance validation for Bhondu AI RAG.

Supports TXT, Markdown, plain-text transcripts, and optional PDF loading (when
``pypdf`` is installed). Rejects documents with missing or unapproved metadata.
"""

from __future__ import annotations

from pathlib import Path

from bhondu_ai.rag.cleaner import clean_text, clean_transcript_text
from bhondu_ai.rag.schema import (
    Document,
    DocumentMetadata,
    compute_content_hash,
    make_doc_id,
    utc_now_iso,
)

_EXT_TO_DOC_TYPE: dict[str, str] = {
    ".txt": "txt",
    ".md": "md",
    ".markdown": "md",
    ".srt": "transcript",
    ".vtt": "transcript",
    ".transcript": "transcript",
    ".pdf": "pdf",
}


def _read_pdf_text(path: Path) -> str:
    """Extract text from a PDF using optional dependency ``pypdf``."""
    try:
        from pypdf import PdfReader  # type: ignore[import-not-found]
    except ImportError as exc:
        raise ImportError(
            "PDF ingestion requires the optional 'pypdf' package. "
            "Install it with: pip install pypdf"
        ) from exc

    reader = PdfReader(str(path))
    pages: list[str] = []
    for page in reader.pages:
        extracted = page.extract_text() or ""
        if extracted.strip():
            pages.append(extracted)
    return "\n\n".join(pages)


def build_document_from_text(
    text: str,
    metadata: DocumentMetadata,
    require_approved: bool = True,
) -> Document:
    """Clean raw text, validate provenance, and construct a ``Document``."""
    metadata.validate(require_approved=require_approved)

    cleaned = (
        clean_transcript_text(text)
        if metadata.doc_type == "transcript"
        else clean_text(text)
    )
    if not cleaned:
        raise ValueError(f"Document '{metadata.title}' is empty after cleaning.")

    content_hash = compute_content_hash(cleaned)
    now = utc_now_iso()
    return Document(
        doc_id=make_doc_id(content_hash),
        title=metadata.title.strip(),
        source=metadata.source.strip(),
        content=cleaned,
        license_name=metadata.license_name.strip(),
        approval_status=metadata.approval_status,
        language=metadata.language.strip(),
        doc_type=metadata.doc_type,
        content_hash=content_hash,
        created_at=metadata.created_at or now,
        ingested_at=now,
        source_url=metadata.source_url,
        extra=dict(metadata.extra),
    )


def ingest_file(
    file_path: str | Path,
    metadata: DocumentMetadata,
    require_approved: bool = True,
    encoding: str = "utf-8",
) -> Document:
    """Read a local TXT, Markdown, transcript, or optional PDF file read-only."""
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Document file not found: {path}")

    inferred_type = _EXT_TO_DOC_TYPE.get(path.suffix.lower())
    if inferred_type is None:
        raise ValueError(
            f"Unsupported file extension {path.suffix!r} for {path}. "
            f"Supported: {sorted(_EXT_TO_DOC_TYPE)}."
        )

    metadata.validate(require_approved=require_approved)

    if inferred_type == "pdf" or metadata.doc_type == "pdf":
        raw_text = _read_pdf_text(path)
    else:
        raw_text = path.read_text(encoding=encoding)

    return build_document_from_text(
        text=raw_text,
        metadata=metadata,
        require_approved=require_approved,
    )
