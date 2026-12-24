"""Phase 46: OpenStax CC-BY-4.0 English corpus acquisition pilot (dry-run by default).

Strict rules:
- Research and dry-run only unless a book has explicit human approval AND --execute is passed.
- Never downloads textbooks during report generation.
- Never fabricates word counts or assumes identical licensing across every component.
- Labels OpenStax material as licensed third-party human-authored pretraining text,
  kept strictly separate from synthetic Hinglish SFT data.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import re
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
OPENSTAX_LICENSE_URL = "https://openstax.org/license"
_ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_STRIP_BLOCK_RE = re.compile(
    r"<(script|style|figure|aside|nav|footer|header)\b[^>]*>.*?</\1>",
    flags=re.IGNORECASE | re.DOTALL,
)
_IMG_RE = re.compile(r"<img\b[^>]*>", flags=re.IGNORECASE)
_TAG_RE = re.compile(r"<[^>]+>")
_SPACE_RE = re.compile(r"\s+")


class OpenStaxGateError(PermissionError):
    """Raised when an OpenStax book fails explicit per-book approval gates."""


def get_openstax_pilot_candidates() -> list[dict[str, Any]]:
    """Return the 3 pilot OpenStax English textbook candidates (all unapproved & disabled)."""
    return [
        {
            "book_id": "openstax_intro_python",
            "title": "Introduction to Python Programming",
            "source_url": "https://openstax.org/details/books/introduction-python-programming",
            "license_url": OPENSTAX_LICENSE_URL,
            "license_name": "CC-BY-4.0",
            "edition_info": (
                "Verify exact current edition/revision on OpenStax page before approval."
            ),
            "edition_verified": False,
            "origin_type": "licensed_third_party",
            "authoring_type": "human_authored",
            "dataset_stream": "pretraining_text",
            "attribution_text": (
                "Credit OpenStax, 'Introduction to Python Programming', Rice University, "
                "licensed under CC BY 4.0 (https://openstax.org/license)."
            ),
            "third_party_exclusions": [
                "Third-party figures, screenshots, and images marked with non-CC-BY credits",
                "Trademarked logos/branding (OpenStax/Rice University)",
                "External linked websites and third-party sidebars",
            ],
            "estimated_words": None,
            "estimated_words_note": "Unverified prior to download (do not fabricate estimates).",
            "why_useful_for_bhondu": (
                "Clear, structured English programming explanations, examples, and step-by-step "
                "problem solving aligned with Bhondu AI's tech/coding capabilities."
            ),
            "approval_status": "PENDING_SOURCE_REVIEW",
            "download_enabled": False,
            "reviewer_id": "",
            "approval_date": "",
        },
        {
            "book_id": "openstax_university_physics_v1",
            "title": "University Physics Volume 1",
            "source_url": "https://openstax.org/details/books/university-physics-volume-1",
            "license_url": OPENSTAX_LICENSE_URL,
            "license_name": "CC-BY-4.0",
            "edition_info": (
                "Verify exact current edition/revision on OpenStax page before approval."
            ),
            "edition_verified": False,
            "origin_type": "licensed_third_party",
            "authoring_type": "human_authored",
            "dataset_stream": "pretraining_text",
            "attribution_text": (
                "Credit OpenStax, 'University Physics Volume 1', Rice University, "
                "licensed under CC BY 4.0 (https://openstax.org/license)."
            ),
            "third_party_exclusions": [
                "Third-party photographs, diagrams, and figures with separate credits",
                "Trademarked logos/branding",
                "Separately credited quotes, simulations, or external links",
            ],
            "estimated_words": None,
            "estimated_words_note": "Unverified prior to download (do not fabricate estimates).",
            "why_useful_for_bhondu": (
                "High-quality scientific reasoning, cause-and-effect explanations, and "
                "mathematical prose supporting general factual reliability."
            ),
            "approval_status": "PENDING_SOURCE_REVIEW",
            "download_enabled": False,
            "reviewer_id": "",
            "approval_date": "",
        },
        {
            "book_id": "openstax_psychology_2e",
            "title": "Psychology 2e",
            "source_url": "https://openstax.org/details/books/psychology-2e",
            "license_url": OPENSTAX_LICENSE_URL,
            "license_name": "CC-BY-4.0",
            "edition_info": (
                "2e (verify exact revision hash/date on OpenStax page before approval)."
            ),
            "edition_verified": False,
            "origin_type": "licensed_third_party",
            "authoring_type": "human_authored",
            "dataset_stream": "pretraining_text",
            "attribution_text": (
                "Credit OpenStax, 'Psychology 2e', Rice University, "
                "licensed under CC BY 4.0 (https://openstax.org/license)."
            ),
            "third_party_exclusions": [
                "Third-party images, figures, and clinical illustrations with separate credits",
                "Separately copyrighted excerpts or case-study media",
                "Trademarked logos/branding",
            ],
            "estimated_words": None,
            "estimated_words_note": "Unverified prior to download (do not fabricate estimates).",
            "why_useful_for_bhondu": (
                "Accessible, everyday explanatory English covering human behavior, learning, "
                "communication, and practical concepts."
            ),
            "approval_status": "PENDING_SOURCE_REVIEW",
            "download_enabled": False,
            "reviewer_id": "",
            "approval_date": "",
        },
    ]


def check_openstax_book_gate(book: dict[str, Any], *, execute: bool = False) -> dict[str, Any]:
    """Validate explicit per-book approval before allowing any download."""
    bid = str(book.get("book_id", "<unknown>"))
    reasons: list[str] = []
    if book.get("approval_status") != "APPROVED":
        reasons.append(f"approval_status={book.get('approval_status')!r} (must be 'APPROVED')")
    if book.get("download_enabled") is not True:
        reasons.append("download_enabled is not True")
    if book.get("license_name") != "CC-BY-4.0":
        reasons.append(f"license_name={book.get('license_name')!r} (must be 'CC-BY-4.0')")
    if not str(book.get("source_url", "")).startswith("https://"):
        reasons.append("source_url must use https://")
    if book.get("edition_verified") is not True:
        reasons.append("edition_verified is not True")
    if not str(book.get("attribution_text", "")).strip():
        reasons.append("missing attribution_text")
    if not book.get("third_party_exclusions"):
        reasons.append("missing third_party_exclusions")
    if not str(book.get("reviewer_id", "")).strip():
        reasons.append("missing reviewer_id")
    if not _ISO_DATE_RE.match(str(book.get("approval_date", "")).strip()):
        reasons.append("invalid or missing approval_date (YYYY-MM-DD)")

    if reasons:
        return {"book_id": bid, "allowed": False, "mode": "blocked", "reasons": reasons}
    if not execute:
        return {
            "book_id": bid,
            "allowed": False,
            "mode": "dry_run",
            "reasons": ["Pass --execute explicitly to download approved books."],
        }
    return {"book_id": bid, "allowed": True, "mode": "execute", "reasons": []}


def extract_openstax_text(raw_html: str) -> str:
    """Extract clean text from OpenStax HTML while stripping figures, images, and sidebars."""
    stripped = _STRIP_BLOCK_RE.sub("\n", raw_html)
    stripped = _IMG_RE.sub("", stripped)
    # Preserve basic block separation for headings and paragraphs
    stripped = re.sub(r"</?(?:h[1-6]|p|li|br|div|section)\b[^>]*>", "\n", stripped, flags=re.I)
    text = html.unescape(_TAG_RE.sub(" ", stripped))
    lines = [_SPACE_RE.sub(" ", ln).strip() for ln in text.splitlines()]
    return "\n".join(ln for ln in lines if ln).strip()


def validate_cleaned_openstax(
    raw_bytes: bytes,
    cleaned_text: str,
    *,
    book: dict[str, Any],
) -> dict[str, Any]:
    """Compute immutable raw/cleaned SHA-256 checksums and provenance metadata."""
    raw_sha = hashlib.sha256(raw_bytes).hexdigest()
    cleaned_bytes = cleaned_text.encode("utf-8")
    cleaned_sha = hashlib.sha256(cleaned_bytes).hexdigest()
    words = len(cleaned_text.split())
    ratio = round(len(cleaned_bytes) / len(raw_bytes), 4) if raw_bytes else 0.0
    suspicious_deletion = len(raw_bytes) > 0 and words == 0

    return {
        "book_id": book["book_id"],
        "origin_type": "licensed_third_party",
        "authoring_type": "human_authored",
        "dataset_stream": "pretraining_text",
        "separate_from_hinglish_sft": True,
        "license_name": book["license_name"],
        "attribution_text": book["attribution_text"],
        "source_url": book["source_url"],
        "raw_bytes": len(raw_bytes),
        "raw_sha256": raw_sha,
        "cleaned_bytes": len(cleaned_bytes),
        "cleaned_sha256": cleaned_sha,
        "cleaned_word_count": words,
        "byte_retention_ratio": ratio,
        "suspicious_deletion": suspicious_deletion,
    }


def generate_phase46_reports(root: Path = ROOT) -> tuple[Path, Path]:
    """Write Phase 46 OpenStax pilot candidates JSON and per-book approval CSV checklist."""
    books = get_openstax_pilot_candidates()
    gate_checks = [check_openstax_book_gate(b, execute=False) for b in books]

    out_dir = root / "reports/phase46"
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "openstax_candidates.json"
    csv_path = out_dir / "openstax_approval_checklist.csv"

    payload = {
        "schema_version": 46,
        "generated_at": datetime.now(UTC).isoformat(),
        "downloads_executed": False,
        "downloads_enabled_default": False,
        "official_license_url": OPENSTAX_LICENSE_URL,
        "dataset_separation_policy": (
            "OpenStax content is labeled origin_type='licensed_third_party', "
            "authoring_type='human_authored', dataset_stream='pretraining_text'. "
            "Never mix directly with synthetic Hinglish SFT data."
        ),
        "summary": {
            "candidate_books": len(books),
            "approved_books": sum(1 for b in books if b["approval_status"] == "APPROVED"),
            "pending_books": sum(1 for b in books if b["approval_status"] != "APPROVED"),
        },
        "gate_checks_dry_run": gate_checks,
        "books": books,
    }
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    fieldnames = [
        "book_id",
        "title",
        "license_name",
        "source_url",
        "edition_verified",
        "origin_type",
        "dataset_stream",
        "estimated_words",
        "approval_status",
        "download_enabled",
        "reviewer_id",
        "approval_date",
        "third_party_exclusions",
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for b in books:
            writer.writerow(
                {
                    "book_id": b["book_id"],
                    "title": b["title"],
                    "license_name": b["license_name"],
                    "source_url": b["source_url"],
                    "edition_verified": b["edition_verified"],
                    "origin_type": b["origin_type"],
                    "dataset_stream": b["dataset_stream"],
                    "estimated_words": b["estimated_words"] or "UNVERIFIED_PRIOR_TO_DOWNLOAD",
                    "approval_status": b["approval_status"],
                    "download_enabled": b["download_enabled"],
                    "reviewer_id": b["reviewer_id"],
                    "approval_date": b["approval_date"],
                    "third_party_exclusions": "; ".join(b["third_party_exclusions"]),
                }
            )
    return json_path, csv_path


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="OpenStax CC-BY-4.0 acquisition pilot CLI.")
    parser.add_argument(
        "--download-approved",
        action="store_true",
        help="Check approved books for download (dry-run unless --execute is also set).",
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Explicitly allow network download for APPROVED books only (not enabled in Phase 46).",
    )
    args = parser.parse_args(argv)

    if not args.download_approved:
        json_path, csv_path = generate_phase46_reports(ROOT)
        print(f"Generated {json_path}")
        print(f"Generated {csv_path}")
        return 0

    books = get_openstax_pilot_candidates()
    allowed = 0
    for book in books:
        res = check_openstax_book_gate(book, execute=args.execute)
        print(json.dumps(res, ensure_ascii=False))
        if res["allowed"]:
            allowed += 1
    if allowed == 0:
        print("0 books passed explicit approval gate. Nothing downloaded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
