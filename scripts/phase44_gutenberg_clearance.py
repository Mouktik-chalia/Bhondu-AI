"""Phase 44: Evidence-based Indian copyright legal clearance dossier & sign-off ledger.

Strict rules:
- Read-only on raw/cleaned Gutenberg books and Phase 38/39 review logs.
- Never downloads new books or modifies existing Hinglish decisions.
- Never automatically approves any book for commercial training.
- Separates automated heuristic evidence checks from human legal decisions.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
from collections.abc import Sequence
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_GUTENBERG_LEDGER = ROOT / "data/reviews/phase38/gutenberg_legal_review_ledger.jsonl"
DEFAULT_LEGAL_DECISIONS_LOG = ROOT / "data/reviews/phase44/gutenberg_legal_decisions_log.jsonl"
INDIA_CODE_COPYRIGHT_ACT_URL = "https://www.indiacode.nic.in/handle/123456789/1367"
GUTENBERG_POLICY_URL = "https://www.gutenberg.org/policy/permission.html"

VALID_LEGAL_DECISIONS: frozenset[str] = frozenset({"APPROVE", "REJECT", "NEEDS_LEGAL_REVIEW"})
_ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

_PSEUDONYM_NOTES: dict[int, str] = {
    11: "Pen name 'Lewis Carroll' = Charles Lutwidge Dodgson (1832-1898).",
    74: "Pen name 'Mark Twain' = Samuel Langhorne Clemens (1835-1910).",
    76: "Pen name 'Mark Twain' = Samuel Langhorne Clemens (1835-1910).",
    84: "Originally published anonymously in 1818; revised edition 1831 (Mary Shelley, 1797-1851).",
    768: "Historically published under pseudonym 'Ellis Bell' (Emily Brontë, 1818-1848).",
    1260: "Historically published under pseudonym 'Currer Bell' (Charlotte Brontë, 1816-1855).",
}

_ILLUSTRATION_OR_EDITION_FLAGS: dict[int, str] = {
    11: "Verify no third-party/modern illustrations or modern editorial notes remain.",
    23: "Check for modern editorial preface/introduction inside cleaned text.",
    46: "Check for illustration captions or later editorial notes.",
    76: "Check edition notes; dialect/historical sensitivity review recommended.",
    236: "Check for illustration captions or later editorial annotations.",
}

_EDITORIAL_MARKER_RE = re.compile(
    r"\b(preface|introduction|illustrations?|illustrated by|translated by|translator|"
    r"annotated|annotation|edited by|editor's note|copyright)\b",
    flags=re.IGNORECASE,
)


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    with path.open("r", encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def compute_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def compute_india_sec22_pd_year(author_death_year: int | None) -> int | None:
    """Return earliest calendar year a single-author work may enter PD under Sec. 22.

    Indian Copyright Act, 1957, Section 22: term subsists until 60 years from the
    beginning of the calendar year next following the year in which the author dies.
    """
    if author_death_year is None or author_death_year <= 0:
        return None
    return author_death_year + 61


def _find_book_files(root: Path, gid: int) -> tuple[list[Path], list[Path]]:
    raw_dir = root / "data/raw/gutenberg"
    clean_dir = root / "data/processed/gutenberg"
    raw_matches: list[Path] = []
    clean_matches: list[Path] = []
    pat = re.compile(rf"(?:^|[^0-9])pg?0*{gid}(?:[^0-9]|$)", flags=re.IGNORECASE)
    if raw_dir.is_dir():
        raw_matches = sorted(
            p for p in raw_dir.rglob("*.txt") if p.is_file() and pat.search(p.name)
        )
    if clean_dir.is_dir():
        clean_matches = sorted(
            p for p in clean_dir.rglob("*.txt") if p.is_file() and pat.search(p.name)
        )
    return raw_matches, clean_matches


def build_book_evidence_dossier(
    entry: dict[str, Any],
    *,
    root: Path = ROOT,
    today_year: int | None = None,
) -> dict[str, Any]:
    """Build a read-only legal evidence dossier for a single Gutenberg book."""
    yr = today_year if today_year is not None else date.today().year
    gid = int(entry["gutenberg_id"])
    death_year = entry.get("author_death_year")
    death_year_int = int(death_year) if isinstance(death_year, int) else None
    pub_year = entry.get("original_publication_year")
    pub_year_int = int(pub_year) if isinstance(pub_year, int) else None
    pd_year = compute_india_sec22_pd_year(death_year_int)
    potentially_pd = pd_year is not None and yr >= pd_year

    raw_files, clean_files = _find_book_files(root, gid)
    recorded_sha = str(entry.get("sha256", "")).strip().lower()
    raw_sha_verified: bool | None = None
    actual_raw_sha: str | None = None
    if raw_files:
        actual_raw_sha = compute_sha256(raw_files[0]).lower()
        raw_sha_verified = bool(recorded_sha and actual_raw_sha == recorded_sha)
    clean_sha: str | None = compute_sha256(clean_files[0]).lower() if clean_files else None

    editorial_hits: list[str] = []
    if clean_files:
        sample = clean_files[0].read_text(encoding="utf-8", errors="replace")[:12000]
        editorial_hits = sorted({m.group(0).lower() for m in _EDITORIAL_MARKER_RE.finditer(sample)})

    missing_evidence: list[str] = [
        "Specific source edition year/publisher inside Project Gutenberg eBook header not yet "
        "verified by human legal reviewer.",
        "Confirmation that no post-1965 editorial notes, preface, annotations, or third-party "
        "illustrations/captions are present in the cleaned text.",
        "Formal human legal reviewer sign-off (indian_copyright_review, edition_specific_rights, "
        "final_legal_decision).",
    ]
    if death_year_int is None:
        missing_evidence.insert(0, "Author death year missing.")
    if pub_year_int is None:
        missing_evidence.insert(0, "Original publication year missing.")
    if not raw_files:
        missing_evidence.append("Raw Gutenberg file not located on disk for SHA-256 verification.")
    if raw_sha_verified is False:
        missing_evidence.append("Raw file SHA-256 does not match Phase 38 ledger record.")

    notes: list[str] = []
    if gid in _PSEUDONYM_NOTES:
        notes.append(_PSEUDONYM_NOTES[gid])
    if gid in _ILLUSTRATION_OR_EDITION_FLAGS:
        notes.append(_ILLUSTRATION_OR_EDITION_FLAGS[gid])

    return {
        "gutenberg_id": gid,
        "pool": str(entry.get("pool", "")),
        "title": str(entry.get("title", "")),
        "author": str(entry.get("author", "")),
        "author_death_year": death_year_int,
        "original_publication_year": pub_year_int,
        "gutenberg_ebook_url": f"https://www.gutenberg.org/ebooks/{gid}",
        "source_url": str(entry.get("source_url", "")),
        "gutenberg_policy_url": GUTENBERG_POLICY_URL,
        "india_copyright_act_url": INDIA_CODE_COPYRIGHT_ACT_URL,
        "recorded_sha256": recorded_sha,
        "raw_file_found": bool(raw_files),
        "raw_file_path": str(raw_files[0].relative_to(root)).replace("\\", "/")
        if raw_files
        else None,
        "raw_sha256_actual": actual_raw_sha,
        "raw_sha256_matches_ledger": raw_sha_verified,
        "cleaned_file_found": bool(clean_files),
        "cleaned_file_path": str(clean_files[0].relative_to(root)).replace("\\", "/")
        if clean_files
        else None,
        "cleaned_sha256_actual": clean_sha,
        "cleaned_word_count": int(entry.get("cleaned_word_count", 0)),
        "translation_status": str(entry.get("translation_status", "")),
        "edition_info": str(entry.get("edition_info", "")),
        "editorial_markers_in_opening_12k_chars": editorial_hits,
        "special_flags": notes,
        "indian_copyright_analysis": {
            "statute": "Indian Copyright Act, 1957 — Section 22 (life + 60 years)",
            "author_death_year": death_year_int,
            "earliest_pd_year_if_single_known_author": pd_year,
            "potentially_pd_in_india_as_of_year": potentially_pd,
            "us_pd_distinct_from_india_pd": True,
            "caveat": (
                "Preliminary arithmetic only. Does not clear modern editions, prefaces, "
                "annotations, illustrations, translations, or pseudonym/co-author issues."
            ),
        },
        "missing_evidence": missing_evidence,
        "automated_suggested_decision": "NEEDS_LEGAL_REVIEW",
        "human_legal_decision": "PENDING",
        "approval_status": "PENDING_LEGAL_REVIEW",
        "confidence_limitations": (
            "Bibliographic dates are drawn from the existing Phase 38 ledger and must be "
            "independently verified against primary authoritative records by a human reviewer."
        ),
    }


def record_gutenberg_legal_decision(
    *,
    decisions_log: Path,
    valid_gutenberg_ids: set[int],
    gutenberg_id: int,
    decision: str,
    reviewer_id: str,
    decision_date: str,
    decision_reason: str,
    evidence_checked: Sequence[str],
    commercial_training_permitted: bool,
) -> dict[str, Any]:
    """Validate and append an immutable human legal decision to the Phase 44 ledger."""
    if gutenberg_id not in valid_gutenberg_ids:
        raise ValueError(f"Unknown gutenberg_id {gutenberg_id}; not in the 23-book ledger.")
    norm_dec = decision.strip().upper()
    if norm_dec not in VALID_LEGAL_DECISIONS:
        raise ValueError(
            f"Invalid legal decision {decision!r}. Allowed: {sorted(VALID_LEGAL_DECISIONS)}."
        )
    rid = reviewer_id.strip()
    ddate = decision_date.strip()
    reason = decision_reason.strip()
    checked = [str(item).strip() for item in evidence_checked if str(item).strip()]
    if not rid:
        raise ValueError("reviewer_id is required.")
    if not _ISO_DATE_RE.match(ddate):
        raise ValueError(f"decision_date must be ISO YYYY-MM-DD, got {ddate!r}.")
    if not reason:
        raise ValueError("decision_reason is required.")
    if not checked:
        raise ValueError("evidence_checked must contain at least one verified evidence item.")
    if not isinstance(commercial_training_permitted, bool):
        raise ValueError("commercial_training_permitted must be a boolean.")
    if norm_dec == "APPROVE" and not commercial_training_permitted:
        raise ValueError("APPROVE requires commercial_training_permitted=True.")
    if norm_dec != "APPROVE" and commercial_training_permitted:
        raise ValueError(f"{norm_dec} cannot set commercial_training_permitted=True.")

    existing = {int(r["gutenberg_id"]) for r in _read_jsonl(decisions_log) if "gutenberg_id" in r}
    if gutenberg_id in existing:
        raise FileExistsError(
            f"Gutenberg ID {gutenberg_id} already has a logged legal decision in {decisions_log}."
        )

    approval_status = (
        "APPROVED_FOR_COMMERCIAL_TRAINING"
        if norm_dec == "APPROVE"
        else ("REJECTED" if norm_dec == "REJECT" else "PENDING_LEGAL_REVIEW")
    )
    entry = {
        "gutenberg_id": int(gutenberg_id),
        "decision": norm_dec,
        "approval_status": approval_status,
        "commercial_training_permitted": commercial_training_permitted,
        "reviewer_id": rid,
        "decision_date": ddate,
        "decision_reason": reason,
        "evidence_checked": checked,
        "logged_at": datetime.now(UTC).isoformat(),
    }
    decisions_log.parent.mkdir(parents=True, exist_ok=True)
    with decisions_log.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def validate_gutenberg_legal_ledger(
    dossiers: Sequence[dict[str, Any]],
    decisions_log: Path,
) -> dict[str, Any]:
    """Validate all 23 dossiers and confirm no book is approved without a human decision."""
    valid_ids = {int(d["gutenberg_id"]) for d in dossiers}
    decisions = _read_jsonl(decisions_log)
    approved_with_human = 0
    invalid_entries: list[str] = []
    seen_ids: set[int] = set()
    duplicates: list[int] = []

    for idx, row in enumerate(decisions, start=1):
        gid = row.get("gutenberg_id")
        if gid in seen_ids:
            duplicates.append(int(gid))
            continue
        if isinstance(gid, int):
            seen_ids.add(gid)
        errs: list[str] = []
        if not isinstance(gid, int) or gid not in valid_ids:
            errs.append("unknown gutenberg_id")
        if row.get("decision") not in VALID_LEGAL_DECISIONS:
            errs.append("invalid decision")
        if not str(row.get("reviewer_id", "")).strip():
            errs.append("missing reviewer_id")
        if not _ISO_DATE_RE.match(str(row.get("decision_date", "")).strip()):
            errs.append("invalid decision_date")
        if not str(row.get("decision_reason", "")).strip():
            errs.append("missing decision_reason")
        if not isinstance(row.get("evidence_checked"), list) or not row.get("evidence_checked"):
            errs.append("missing evidence_checked")
        if (
            row.get("decision") == "APPROVE"
            and row.get("commercial_training_permitted") is not True
        ):
            errs.append("APPROVE without commercial_training_permitted=True")
        if errs:
            invalid_entries.append(f"line {idx}: {', '.join(errs)}")
        elif row.get("decision") == "APPROVE":
            approved_with_human += 1

    return {
        "total_books": len(dossiers),
        "human_decisions_logged": len(seen_ids),
        "legally_approved_books": approved_with_human,
        "pending_legal_review_books": len(dossiers) - len(seen_ids),
        "duplicate_decisions": duplicates,
        "invalid_entries": invalid_entries,
        "valid": len(duplicates) == 0 and len(invalid_entries) == 0,
    }


def generate_phase44_reports(
    *,
    root: Path = ROOT,
    ledger_path: Path | None = None,
    decisions_log: Path | None = None,
) -> dict[str, Any]:
    lpath = ledger_path or (root / "data/reviews/phase38/gutenberg_legal_review_ledger.jsonl")
    dlog = decisions_log or (root / "data/reviews/phase44/gutenberg_legal_decisions_log.jsonl")
    rows = _read_jsonl(lpath)
    dossiers = [build_book_evidence_dossier(row, root=root) for row in rows]
    validation = validate_gutenberg_legal_ledger(dossiers, dlog)

    complete_biblio = sum(
        1
        for d in dossiers
        if d["author_death_year"] is not None
        and d["original_publication_year"] is not None
        and d["raw_sha256_matches_ledger"] is True
    )
    potentially_pd_count = sum(
        1 for d in dossiers if d["indian_copyright_analysis"]["potentially_pd_in_india_as_of_year"]
    )
    sha_verified_count = sum(1 for d in dossiers if d["raw_sha256_matches_ledger"] is True)
    sha_mismatch_ids = [
        d["gutenberg_id"] for d in dossiers if d["raw_sha256_matches_ledger"] is False
    ]
    missing_raw_ids = [d["gutenberg_id"] for d in dossiers if not d["raw_file_found"]]

    out_dir = root / "reports/phase44"
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "gutenberg_legal_evidence.json"
    csv_path = out_dir / "gutenberg_legal_checklist.csv"

    payload = {
        "schema_version": 44,
        "generated_at": datetime.now(UTC).isoformat(),
        "audit_only_no_auto_approvals": True,
        "authoritative_references": {
            "india_code_copyright_act_1957": INDIA_CODE_COPYRIGHT_ACT_URL,
            "project_gutenberg_policy": GUTENBERG_POLICY_URL,
        },
        "summary": {
            "total_books": len(dossiers),
            "total_cleaned_words": sum(d["cleaned_word_count"] for d in dossiers),
            "books_with_core_biblio_and_sha_verified": complete_biblio,
            "raw_sha256_verified_count": sha_verified_count,
            "raw_sha256_mismatch_ids": sha_mismatch_ids,
            "missing_raw_file_ids": missing_raw_ids,
            "potentially_pd_in_india_arithmetic_only": potentially_pd_count,
            "books_requiring_additional_evidence": len(dossiers),
            "legally_cleared_for_commercial_training": validation["legally_approved_books"],
        },
        "ledger_validation": validation,
        "books": dossiers,
    }
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    fieldnames = [
        "gutenberg_id",
        "pool",
        "title",
        "author",
        "author_death_year",
        "original_publication_year",
        "earliest_india_pd_year_sec22",
        "potentially_pd_india",
        "cleaned_word_count",
        "raw_file_found",
        "raw_sha256_matches_ledger",
        "cleaned_file_found",
        "editorial_markers",
        "automated_suggested_decision",
        "human_legal_decision",
        "approval_status",
        "gutenberg_ebook_url",
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for d in dossiers:
            writer.writerow(
                {
                    "gutenberg_id": d["gutenberg_id"],
                    "pool": d["pool"],
                    "title": d["title"],
                    "author": d["author"],
                    "author_death_year": d["author_death_year"],
                    "original_publication_year": d["original_publication_year"],
                    "earliest_india_pd_year_sec22": d["indian_copyright_analysis"][
                        "earliest_pd_year_if_single_known_author"
                    ],
                    "potentially_pd_india": d["indian_copyright_analysis"][
                        "potentially_pd_in_india_as_of_year"
                    ],
                    "cleaned_word_count": d["cleaned_word_count"],
                    "raw_file_found": d["raw_file_found"],
                    "raw_sha256_matches_ledger": d["raw_sha256_matches_ledger"],
                    "cleaned_file_found": d["cleaned_file_found"],
                    "editorial_markers": "; ".join(d["editorial_markers_in_opening_12k_chars"]),
                    "automated_suggested_decision": d["automated_suggested_decision"],
                    "human_legal_decision": d["human_legal_decision"],
                    "approval_status": d["approval_status"],
                    "gutenberg_ebook_url": d["gutenberg_ebook_url"],
                }
            )
    return {"payload": payload, "json_path": json_path, "csv_path": csv_path}


def main() -> int:
    result = generate_phase44_reports(root=ROOT)
    s = result["payload"]["summary"]
    print(
        f"Phase 44 complete | books={s['total_books']} | "
        f"words={s['total_cleaned_words']} | "
        f"sha_verified={s['raw_sha256_verified_count']} | "
        f"sha_mismatches={s['raw_sha256_mismatch_ids']} | "
        f"missing_raw={s['missing_raw_file_ids']} | "
        f"potentially_pd_india={s['potentially_pd_in_india_arithmetic_only']} | "
        f"legally_cleared={s['legally_cleared_for_commercial_training']}"
    )
    print(f"JSON: {result['json_path']}")
    print(f"CSV : {result['csv_path']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
