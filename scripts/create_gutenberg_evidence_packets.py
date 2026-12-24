"""Generate separate legal evidence packets for all 23 Gutenberg books (Phase 39).

Outputs one JSON + one Markdown packet per book under:
  ``data/reviews/phase39/gutenberg_evidence_packets/``

Every packet stays ``PENDING_LEGAL_REVIEW`` — NEVER marks a book commercially
approved based on publication date or Project Gutenberg US public-domain status.
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def _load_validation_map(paths: Sequence[Path]) -> dict[int, dict[str, Any]]:
    mapping: dict[int, dict[str, Any]] = {}
    for p in paths:
        if not p.is_file():
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        for key in ("books", "results"):
            items = data.get(key)
            if isinstance(items, list):
                for item in items:
                    gid = item.get("gutenberg_id")
                    if gid is not None:
                        mapping[int(gid)] = item
    return mapping


def _build_packet_md(packet: dict[str, Any]) -> str:
    checklist_lines = "\n".join(
        f"- [ ] {item}" for item in packet["india_copyright_checklist"]
    )
    missing_lines = "\n".join(f"- {item}" for item in packet["missing_evidence"])
    return (
        f"# Legal Evidence Packet — Gutenberg ID {packet['gutenberg_id']}: {packet['title']}\n\n"
        f"**Status:** `{packet['approval_status']}`  \n"
        f"**Commercial Approval:** `false` (requires qualified human legal decision)\n\n"
        f"## 1. Bibliographic & Provenance Metadata\n"
        f"- **Author:** {packet['author']}\n"
        f"- **Author Death Year:** {packet['author_death_year'] or 'UNVERIFIED'}\n"
        f"- **Original Publication Year:** {packet['original_publication_year'] or 'UNVERIFIED'}\n"
        f"- **Translation / Editor Status:** {packet['translation_status']}\n"
        f"- **Source URL:** {packet['source_url']}\n"
        f"- **Raw File SHA-256:** `{packet['sha256']}`\n"
        f"- **Cleaned Word Count:** {packet['cleaned_word_count']:,}\n"
        f"- **Edition / Verification Notes:** {packet['edition_info'] or 'None recorded'}\n\n"
        f"## 2. Existing Cleaning / Validation Audit\n"
        f"```json\n{json.dumps(packet['cleaning_audit'], ensure_ascii=False, indent=2)}\n```\n\n"
        f"## 3. India-Specific Copyright Review Checklist (Copyright Act, 1957)\n"
        f"{checklist_lines}\n\n"
        f"## 4. Missing Evidence & Unresolved Rights Questions\n"
        f"{missing_lines}\n\n"
        f"## 5. Human Legal Decision (Leave Blank Until Reviewed)\n"
        f"- **Reviewer ID:** \n"
        f"- **Decision Date (YYYY-MM-DD):** \n"
        f"- **Final Legal Decision:** `PENDING`\n"
        f"- **Decision Reason:** \n"
    )


def create_evidence_packets(
    gutenberg_ledger: Path = Path("data/reviews/phase38/gutenberg_legal_review_ledger.jsonl"),
    output_dir: Path = Path("data/reviews/phase39/gutenberg_evidence_packets"),
) -> dict[str, Any]:
    val_map = _load_validation_map(
        [
            Path("data/audits/gutenberg/validation_summary.json"),
            Path("data/audits/gutenberg/expansion/validation_summary.json"),
        ]
    )
    now_iso = datetime.now(UTC).isoformat()
    output_dir.mkdir(parents=True, exist_ok=True)
    count = 0

    with gutenberg_ledger.open("r", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            book = json.loads(line)
            gid = int(book["gutenberg_id"])
            val_entry = val_map.get(gid, {})

            missing: list[str] = [
                "Formal confirmation of public-domain status in India (not just US).",
                "Verification that no modern copyrighted introduction, notes, or illustrations "
                "remain in the acquired edition.",
            ]
            if not book.get("author_death_year"):
                missing.append("Verified author death year required.")
            if not book.get("original_publication_year"):
                missing.append("Verified original publication year required.")

            packet: dict[str, Any] = {
                "schema_version": 39,
                "generated_at": now_iso,
                "gutenberg_id": gid,
                "pool": book.get("pool", ""),
                "title": book.get("title", ""),
                "author": book.get("author", "UNKNOWN"),
                "author_death_year": book.get("author_death_year", ""),
                "original_publication_year": book.get("original_publication_year", ""),
                "translation_status": book.get("translation_status", ""),
                "edition_info": book.get("edition_info", ""),
                "source_url": book.get("source_url", ""),
                "sha256": book.get("sha256", ""),
                "cleaned_word_count": int(book.get("cleaned_word_count", 0)),
                "cleaning_audit": {
                    "validation_found": bool(val_entry),
                    "overall_passed": val_entry.get("overall_passed"),
                    "word_retention_pct": val_entry.get("word_retention_pct"),
                    "boilerplate_removed": val_entry.get("boilerplate_remaining"),
                },
                "india_copyright_checklist": [
                    "Confirm author death year + 60 years elapsed under Indian Copyright Act 1957.",
                    "Confirm no separate translator/editor copyright subsists in this edition.",
                    "Confirm Project Gutenberg trademarks/headers removed from training copy.",
                    "Confirm no jurisdiction-specific commercial AI training restriction applies.",
                ],
                "missing_evidence": missing,
                "approval_status": "PENDING_LEGAL_REVIEW",
                "final_legal_decision": "PENDING",
                "approved_for_commercial_training": False,
                "reviewer_id": "",
                "decision_date": "",
                "decision_reason": "",
            }

            stem = f"gutenberg_{gid:05d}"
            (output_dir / f"{stem}.json").write_text(
                json.dumps(packet, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            (output_dir / f"{stem}.md").write_text(_build_packet_md(packet), encoding="utf-8")
            count += 1

    index = {
        "schema_version": 39,
        "generated_at": now_iso,
        "packets_created": count,
        "all_pending_legal_review": True,
        "approved_books": 0,
        "output_dir": str(output_dir).replace("\\", "/"),
    }
    (output_dir / "index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return index


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Create Gutenberg legal evidence packets.")
    parser.add_argument(
        "--ledger",
        type=Path,
        default=Path("data/reviews/phase38/gutenberg_legal_review_ledger.jsonl"),
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/reviews/phase39/gutenberg_evidence_packets"),
    )
    args = parser.parse_args(argv)

    idx = create_evidence_packets(args.ledger, args.output_dir)
    print(
        f"Evidence Packets | created={idx['packets_created']} | "
        f"approved={idx['approved_books']} | all_pending=True"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
