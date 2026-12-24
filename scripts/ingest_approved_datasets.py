"""License-gated, resumable dataset acquisition and ingestion pipeline (Phase 37).

Safety & legal gates:
  1. Dry-run by default: NO network requests or writes unless ``--execute``.
  2. Explicit license approval gate: refuses any dataset unless ALL are true:
       - ``approval_status == "approved"``
       - ``commercial_use_permitted is True``
       - ``source_rights_verified is True``
       - ``ai_training_status in ("permitted", "not_restricted")``
  3. HTTPS-only downloads with certifi CA verification, timeouts, and size cap.
  4. Resumable downloads via HTTP ``Range`` when a partial ``.part`` file exists.
  5. SHA-256 verification and immutable raw storage per dataset under
     ``data/raw/approved/<dataset_id>/``.
  6. Never automatically approves any dataset or modifies ``data/manifest.json``.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import ssl
import urllib.error
import urllib.request
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

USER_AGENT = "BhonduAI-CorpusIngest/1.0 (+https://github.com/Mouktik-chalia/Bhondu-AI)"
DEFAULT_MAX_BYTES = 500 * 1024 * 1024  # 500 MB safety cap


class LicenseGateError(PermissionError):
    """Raised when a dataset fails the explicit commercial license approval gate."""


def check_license_gate(entry: dict[str, Any]) -> None:
    """Validate that a dataset entry has explicit commercial + source-level approval."""
    ds_id = str(entry.get("dataset_id", "<unknown>"))
    reasons: list[str] = []

    if entry.get("approval_status") != "approved":
        reasons.append(f"approval_status={entry.get('approval_status')!r} (must be 'approved')")
    if entry.get("commercial_use_permitted") is not True:
        reasons.append("commercial_use_permitted is not True")
    if entry.get("source_rights_verified") is not True:
        reasons.append("source_rights_verified is not True (repo badge alone is insufficient)")
    if entry.get("ai_training_status") not in ("permitted", "not_restricted"):
        reasons.append(f"ai_training_status={entry.get('ai_training_status')!r}")
    if not str(entry.get("license_name", "")).strip():
        reasons.append("missing license_name")
    if not str(entry.get("source_url", "")).startswith("https://"):
        reasons.append("source_url must use https://")

    if reasons:
        raise LicenseGateError(
            f"Dataset '{ds_id}' blocked by license gate: " + "; ".join(reasons)
        )


def _ssl_context() -> ssl.SSLContext:
    try:
        import certifi

        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return ssl.create_default_context()


def compute_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_resumable(
    url: str,
    dest_path: Path,
    *,
    expected_sha256: str | None = None,
    max_bytes: int = DEFAULT_MAX_BYTES,
    timeout_sec: float = 60.0,
) -> dict[str, Any]:
    """Download an HTTPS file with Range resume, size limit, and SHA-256 verification."""
    if not url.startswith("https://"):
        raise ValueError(f"Only HTTPS URLs are allowed, got: {url}")

    dest_path.parent.mkdir(parents=True, exist_ok=True)
    if dest_path.is_file():
        actual = compute_sha256(dest_path)
        if expected_sha256 and actual.lower() != expected_sha256.lower():
            raise ValueError(
                f"Existing file checksum mismatch for {dest_path}: {actual} != {expected_sha256}"
            )
        return {
            "status": "already_exists",
            "path": str(dest_path).replace("\\", "/"),
            "bytes": dest_path.stat().st_size,
            "sha256": actual,
        }

    part_path = dest_path.with_suffix(dest_path.suffix + ".part")
    existing_bytes = part_path.stat().st_size if part_path.is_file() else 0
    headers = {"User-Agent": USER_AGENT}
    if existing_bytes > 0:
        headers["Range"] = f"bytes={existing_bytes}-"

    req = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout_sec, context=_ssl_context()) as resp:
            final_url = resp.geturl()
            if not final_url.startswith("https://"):
                raise ValueError(f"Redirected to non-HTTPS URL: {final_url}")
            status_code = getattr(resp, "status", 200)
            append = existing_bytes > 0 and status_code == 206
            mode = "ab" if append else "wb"
            total_written = existing_bytes if append else 0

            with part_path.open(mode) as fh:
                while True:
                    chunk = resp.read(256 * 1024)
                    if not chunk:
                        break
                    total_written += len(chunk)
                    if total_written > max_bytes:
                        raise ValueError(f"Download exceeded max_bytes limit ({max_bytes}).")
                    fh.write(chunk)
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"HTTP {exc.code} downloading {url}") from exc

    actual_sha = compute_sha256(part_path)
    if expected_sha256 and actual_sha.lower() != expected_sha256.lower():
        raise ValueError(
            f"Downloaded SHA-256 mismatch for {url}: {actual_sha} != {expected_sha256}"
        )

    part_path.replace(dest_path)
    return {
        "status": "downloaded",
        "path": str(dest_path).replace("\\", "/"),
        "bytes": dest_path.stat().st_size,
        "sha256": actual_sha,
        "retrieved_at": datetime.now(UTC).isoformat(),
    }


def ingest_manifest_entry(
    entry: dict[str, Any],
    output_root: Path = Path("data/raw/approved"),
    *,
    execute: bool = False,
    max_bytes: int = DEFAULT_MAX_BYTES,
) -> dict[str, Any]:
    """Validate license gate and either dry-run or download/record an approved dataset."""
    check_license_gate(entry)
    ds_id = str(entry["dataset_id"])
    filename = str(entry.get("filename", f"{ds_id}.jsonl"))
    dest = output_root / ds_id / filename

    if not execute:
        return {
            "mode": "dry_run",
            "dataset_id": ds_id,
            "destination": str(dest).replace("\\", "/"),
            "source_url": entry["source_url"],
            "license_name": entry["license_name"],
            "downloaded": False,
        }

    dl_meta = download_resumable(
        str(entry["source_url"]),
        dest,
        expected_sha256=entry.get("expected_sha256"),
        max_bytes=max_bytes,
    )
    prov_path = output_root / ds_id / "provenance.json"
    provenance = {
        "dataset_id": ds_id,
        "source_url": entry["source_url"],
        "license_name": entry["license_name"],
        "attribution": entry.get("attribution", ""),
        "share_alike": bool(entry.get("share_alike", False)),
        "commercial_use_permitted": True,
        "source_rights_verified": True,
        "download": dl_meta,
    }
    prov_path.write_text(json.dumps(provenance, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"mode": "execute", **provenance}


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="License-gated dataset ingestion pipeline.")
    parser.add_argument(
        "--spec",
        type=Path,
        required=True,
        help="Path to JSON file containing a dataset spec dict (or list of specs).",
    )
    parser.add_argument("--output-root", type=Path, default=Path("data/raw/approved"))
    parser.add_argument("--max-bytes", type=int, default=DEFAULT_MAX_BYTES)
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Actually download approved datasets (default is dry-run).",
    )
    args = parser.parse_args(argv)

    raw = json.loads(args.spec.read_text(encoding="utf-8"))
    entries = raw if isinstance(raw, list) else [raw]
    for entry in entries:
        res = ingest_manifest_entry(
            entry,
            output_root=args.output_root,
            execute=args.execute,
            max_bytes=args.max_bytes,
        )
        print(json.dumps(res, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
