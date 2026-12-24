"""Metadata validator for Project Gutenberg candidate book manifests.

Checks book-level provenance, status enums, URLs, SHA-256 format, duplicate IDs,
and India Copyright Act, 1957 (Section 22: life + 60 years from the calendar
year following author's death) before allowing commercial approval.
"""

from __future__ import annotations

import argparse
import json
import re
from collections.abc import Sequence
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

SCHEMA_VERSION = 1

VALID_COPYRIGHT_STATUSES: frozenset[str] = frozenset(
    {
        "candidate",
        "metadata_verified",
        "human_legal_review_required",
        "approved_for_commercial_training",
    }
)
VALID_ACQUISITION_STATUSES: frozenset[str] = frozenset(
    {
        "not_downloaded",
        "downloaded",
        "cleaned",
        "rejected",
    }
)
VALID_METADATA_VERIFICATION_STATUSES: frozenset[str] = frozenset(
    {
        "unverified",
        "verified",
        "conflicting",
    }
)
REQUIRED_BOOK_FIELDS: tuple[str, ...] = (
    "gutenberg_id",
    "title",
    "author",
    "author_death_year",
    "original_publication_year",
    "translator_or_editor",
    "source_url",
    "copyright_review_status",
    "acquisition_status",
    "content_sha256",
    "metadata_verification_status",
    "metadata_sources",
    "verification_notes",
)
_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


def india_section22_public_domain_year(author_death_year: int) -> int:
    """First calendar year a work enters PD in India under Section 22 (life + 60)."""
    # 60 years counted from Jan 1 following death year -> PD begins on death_year + 61.
    return author_death_year + 61


def validate_book_entry(
    entry: dict[str, Any],
    reference_year: int = 2026,
    require_approved: bool = False,
) -> None:
    """Validate a single Project Gutenberg candidate book record."""
    if not isinstance(entry, dict):
        raise ValueError(f"Expected dict for book entry, got {type(entry).__name__}.")
    missing = [f for f in REQUIRED_BOOK_FIELDS if f not in entry]
    if missing:
        raise ValueError(f"Book entry missing required fields: {missing}.")

    gid = entry["gutenberg_id"]
    if isinstance(gid, bool) or not isinstance(gid, int) or gid < 1:
        raise ValueError(f"gutenberg_id must be a positive int, got {gid!r}.")

    for field in ("title", "author", "source_url"):
        val = entry[field]
        if not isinstance(val, str) or not val.strip():
            raise ValueError(f"Book {gid} field '{field}' must be a non-empty string.")

    parsed = urlparse(entry["source_url"])
    if parsed.scheme != "https" or not parsed.netloc.endswith("gutenberg.org"):
        raise ValueError(
            f"Book {gid} source_url must be an https://...gutenberg.org URL, "
            f"got {entry['source_url']!r}."
        )

    death_year = entry["author_death_year"]
    pub_year = entry["original_publication_year"]
    if isinstance(death_year, bool) or not isinstance(death_year, int):
        raise ValueError(f"Book {gid} author_death_year must be an int, got {death_year!r}.")
    if isinstance(pub_year, bool) or not isinstance(pub_year, int):
        raise ValueError(
            f"Book {gid} original_publication_year must be an int, got {pub_year!r}."
        )
    if pub_year > reference_year:
        raise ValueError(
            f"Book {gid} original_publication_year ({pub_year}) cannot exceed {reference_year}."
        )

    translator = entry["translator_or_editor"]
    if translator is not None and (not isinstance(translator, str) or not translator.strip()):
        raise ValueError(f"Book {gid} translator_or_editor must be a non-empty str or null.")

    c_status = entry["copyright_review_status"]
    if c_status not in VALID_COPYRIGHT_STATUSES:
        raise ValueError(
            f"Book {gid} invalid copyright_review_status={c_status!r}. "
            f"Must be one of {sorted(VALID_COPYRIGHT_STATUSES)}."
        )

    a_status = entry["acquisition_status"]
    if a_status not in VALID_ACQUISITION_STATUSES:
        raise ValueError(
            f"Book {gid} invalid acquisition_status={a_status!r}. "
            f"Must be one of {sorted(VALID_ACQUISITION_STATUSES)}."
        )

    sha = entry["content_sha256"]
    if sha is not None and (not isinstance(sha, str) or not _SHA256_RE.match(sha)):
        raise ValueError(f"Book {gid} content_sha256 must be 64 lowercase hex chars or null.")

    mv_status = entry["metadata_verification_status"]
    if mv_status not in VALID_METADATA_VERIFICATION_STATUSES:
        raise ValueError(
            f"Book {gid} invalid metadata_verification_status={mv_status!r}. "
            f"Must be one of {sorted(VALID_METADATA_VERIFICATION_STATUSES)}."
        )

    sources = entry["metadata_sources"]
    if not isinstance(sources, list):
        raise ValueError(f"Book {gid} metadata_sources must be a list of URLs.")
    for src in sources:
        if not isinstance(src, str):
            raise ValueError(f"Book {gid} metadata_sources entries must be strings.")
        sp = urlparse(src)
        if sp.scheme not in ("http", "https") or not sp.netloc:
            raise ValueError(f"Book {gid} has invalid metadata source URL: {src!r}.")
    if mv_status == "verified" and len(sources) == 0:
        raise ValueError(
            f"Book {gid} marked metadata_verification_status='verified' must list >= 1 source."
        )

    notes = entry["verification_notes"]
    if not isinstance(notes, str) or not notes.strip():
        raise ValueError(f"Book {gid} verification_notes must be a non-empty string.")

    if require_approved:
        if c_status != "approved_for_commercial_training":
            raise ValueError(
                f"Book {gid} ({entry['title']}) is not approved for commercial training "
                f"(status={c_status!r})."
            )
        pd_year = india_section22_public_domain_year(death_year)
        if reference_year < pd_year:
            raise ValueError(
                f"Book {gid} ({entry['title']}) is NOT yet public domain in India under "
                f"Section 22 (death_year={death_year}, PD starts {pd_year}, "
                f"reference_year={reference_year})."
            )


def validate_gutenberg_manifest(
    path: str | Path,
    reference_year: int = 2026,
    require_approved: bool = False,
) -> dict[str, Any]:
    """Load and validate a Project Gutenberg candidate manifest JSON file."""
    target = Path(path)
    if not target.is_file():
        raise FileNotFoundError(f"Gutenberg manifest not found: {target}")
    payload = json.loads(target.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("Gutenberg manifest root must be a JSON object.")
    if payload.get("schema_version") != SCHEMA_VERSION:
        raise ValueError(
            f"Unsupported schema_version: {payload.get('schema_version')!r} "
            f"(expected {SCHEMA_VERSION})."
        )
    books = payload.get("books")
    if not isinstance(books, list) or len(books) == 0:
        raise ValueError("Gutenberg manifest must contain a non-empty 'books' list.")

    seen_ids: set[int] = set()
    for entry in books:
        validate_book_entry(
            entry,
            reference_year=reference_year,
            require_approved=require_approved,
        )
        gid = entry["gutenberg_id"]
        if gid in seen_ids:
            raise ValueError(f"Duplicate gutenberg_id found: {gid}.")
        seen_ids.add(gid)

    return {
        "total_books": len(books),
        "reference_year": reference_year,
        "approved_count": sum(
            1 for b in books if b["copyright_review_status"] == "approved_for_commercial_training"
        ),
        "needs_review_count": sum(
            1 for b in books if b["copyright_review_status"] == "human_legal_review_required"
        ),
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate Project Gutenberg candidate book manifest metadata."
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path("data/gutenberg_candidates_template.json"),
        help="Path to the candidate manifest JSON file.",
    )
    parser.add_argument(
        "--reference-year",
        type=int,
        default=2026,
        help="Calendar year used for India Copyright Act Section 22 checks (default: 2026).",
    )
    parser.add_argument(
        "--require-approved",
        action="store_true",
        help="Fail unless every entry is approved_for_commercial_training and PD in India.",
    )
    args = parser.parse_args(argv)
    summary = validate_gutenberg_manifest(
        args.manifest,
        reference_year=args.reference_year,
        require_approved=args.require_approved,
    )
    print(
        f"Validated {summary['total_books']} book(s) | "
        f"approved={summary['approved_count']} | "
        f"needs_review={summary['needs_review_count']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
