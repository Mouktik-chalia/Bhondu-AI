"""Controlled HTTPS downloader for the 3 selected Project Gutenberg books.

Strict allowlist:
  - 11   : Alice's Adventures in Wonderland
  - 84   : Frankenstein; Or, The Modern Prometheus
  - 1342 : Pride and Prejudice

Preserves raw downloaded text verbatim (headers/footers NOT stripped yet) and
marks every record ``copyright_review_status: human_legal_review_required`` and
``approved_for_training: false``.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import ssl
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

USER_AGENT = "BhonduAI-ResearchDownloader/0.1 (controlled educational acquisition)"

# Explicit allowlist mapping Gutenberg ID -> (safe filename, official UTF-8 text URL).
ALLOWED_BOOKS: dict[int, dict[str, str]] = {
    11: {
        "title": "Alice's Adventures in Wonderland",
        "filename": "pg11_alice_in_wonderland.txt",
        "page_url": "https://www.gutenberg.org/ebooks/11",
        "download_url": "https://www.gutenberg.org/ebooks/11.txt.utf-8",
    },
    84: {
        "title": "Frankenstein; Or, The Modern Prometheus",
        "filename": "pg84_frankenstein.txt",
        "page_url": "https://www.gutenberg.org/ebooks/84",
        "download_url": "https://www.gutenberg.org/ebooks/84.txt.utf-8",
    },
    1342: {
        "title": "Pride and Prejudice",
        "filename": "pg1342_pride_and_prejudice.txt",
        "page_url": "https://www.gutenberg.org/ebooks/1342",
        "download_url": "https://www.gutenberg.org/ebooks/1342.txt.utf-8",
    },
}


@dataclass
class AcquisitionRecord:
    """Metadata written to ``data/raw/gutenberg/acquisition_manifest.json``."""

    gutenberg_id: int
    title: str
    filename: str
    page_url: str
    source_url: str
    size_bytes: int
    sha256: str
    retrieved_at: str
    acquisition_status: str = "downloaded"
    copyright_review_status: str = "human_legal_review_required"
    approved_for_training: bool = False


def compute_sha256_bytes(data: bytes) -> str:
    """Compute SHA-256 hex digest for raw bytes."""
    return hashlib.sha256(data).hexdigest()


def _validate_https_gutenberg_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.netloc.endswith("gutenberg.org"):
        raise ValueError(f"Only https://...gutenberg.org URLs are allowed, got {url!r}.")


def build_ssl_context() -> ssl.SSLContext:
    """Create a verified SSL context backed by Certifi's CA bundle."""
    try:
        import certifi
    except ImportError as exc:
        raise ImportError(
            "SSL certificate verification requires the 'certifi' package. "
            "Install it with: pip install certifi"
        ) from exc

    ctx = ssl.create_default_context(cafile=certifi.where())
    ctx.check_hostname = True
    ctx.verify_mode = ssl.CERT_REQUIRED
    return ctx


def _default_fetcher(url: str, timeout: float, max_bytes: int) -> bytes:
    """Download bytes over HTTPS with Certifi SSL verification, timeout, and size cap."""
    _validate_https_gutenberg_url(url)
    ssl_context = build_ssl_context()
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    chunks: list[bytes] = []
    total = 0
    with urllib.request.urlopen(req, timeout=timeout, context=ssl_context) as resp:
        final_url = resp.geturl()
        _validate_https_gutenberg_url(final_url)
        status = getattr(resp, "status", 200)
        if status != 200:
            raise urllib.error.HTTPError(url, status, f"HTTP {status}", resp.headers, None)
        while True:
            chunk = resp.read(65536)
            if not chunk:
                break
            total += len(chunk)
            if total > max_bytes:
                raise ValueError(
                    f"Download exceeded max_bytes limit ({max_bytes:,} bytes) for {url}."
                )
            chunks.append(chunk)
    return b"".join(chunks)


# Original 3 validated books must never be overwritten.
PROTECTED_BOOK_IDS: frozenset[int] = frozenset({11, 84, 1342})


def _slugify_title(title: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")
    return slug[:48] or "book"


def load_allowlist_from_manifest(manifest_path: Path) -> dict[int, dict[str, str]]:
    """Build a safe download allowlist dict from a candidate manifest JSON file."""
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Allowlist manifest not found: {manifest_path}")
    payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    books = payload.get("books", [])
    if not isinstance(books, list) or not books:
        raise ValueError(f"Allowlist manifest has no 'books' list: {manifest_path}")

    allowlist: dict[int, dict[str, str]] = {}
    for entry in books:
        gid = entry.get("gutenberg_id")
        title = entry.get("title")
        if isinstance(gid, bool) or not isinstance(gid, int) or gid < 1:
            raise ValueError(f"Invalid gutenberg_id in allowlist: {gid!r}")
        if not isinstance(title, str) or not title.strip():
            raise ValueError(f"Invalid title for gutenberg_id {gid}: {title!r}")
        allowlist[gid] = {
            "title": title.strip(),
            "filename": f"pg{gid}_{_slugify_title(title)}.txt",
            "page_url": f"https://www.gutenberg.org/ebooks/{gid}",
            "download_url": f"https://www.gutenberg.org/ebooks/{gid}.txt.utf-8",
        }
    return allowlist


def download_book(
    gutenberg_id: int,
    output_dir: Path,
    timeout: float = 20.0,
    retries: int = 3,
    max_bytes: int = 5 * 1024 * 1024,
    fetcher: Callable[[str, float, int], bytes] = _default_fetcher,
    skip_existing: bool = True,
    allowlist: dict[int, dict[str, str]] | None = None,
) -> tuple[AcquisitionRecord, bool]:
    """Download one allowlisted Gutenberg book safely.

    Returns ``(record, downloaded_now)``. Raises clear errors for disallowed IDs,
    oversized responses, HTTP failures, or invalid UTF-8 payloads. Existing
    files (and the original 3 protected books) are never overwritten.
    """
    active_allowlist = ALLOWED_BOOKS if allowlist is None else allowlist
    if isinstance(gutenberg_id, bool) or gutenberg_id not in active_allowlist:
        raise ValueError(
            f"Gutenberg ID {gutenberg_id!r} is not in allowlist {sorted(active_allowlist)}."
        )
    if max_bytes < 1:
        raise ValueError(f"max_bytes must be >= 1, got {max_bytes}.")
    if retries < 1:
        raise ValueError(f"retries must be >= 1, got {retries}.")

    spec = active_allowlist[gutenberg_id]
    _validate_https_gutenberg_url(spec["download_url"])

    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / spec["filename"]

    # Never overwrite existing files or the 3 protected baseline books.
    if target.is_file() and (skip_existing or gutenberg_id in PROTECTED_BOOK_IDS):
        existing_bytes = target.read_bytes()
        existing_bytes.decode("utf-8")
        record = AcquisitionRecord(
            gutenberg_id=gutenberg_id,
            title=spec["title"],
            filename=spec["filename"],
            page_url=spec["page_url"],
            source_url=spec["download_url"],
            size_bytes=len(existing_bytes),
            sha256=compute_sha256_bytes(existing_bytes),
            retrieved_at=datetime.now(UTC).isoformat(),
        )
        return record, False

    last_error: Exception | None = None
    data: bytes | None = None
    for attempt in range(1, retries + 1):
        try:
            data = fetcher(spec["download_url"], timeout, max_bytes)
            break
        except (ValueError, UnicodeDecodeError):
            # Do not retry deterministic policy/size/decoding errors.
            raise
        except Exception as exc:
            last_error = exc
            if attempt < retries:
                time.sleep(min(2.0 * attempt, 5.0))

    if data is None:
        raise RuntimeError(
            f"Failed to download Gutenberg ID {gutenberg_id} after {retries} attempt(s): "
            f"{last_error}"
        ) from last_error

    if len(data) > max_bytes:
        raise ValueError(
            f"Download exceeded max_bytes limit ({max_bytes:,} bytes) for ID {gutenberg_id}."
        )
    if len(data) == 0:
        raise ValueError(f"Downloaded empty payload for Gutenberg ID {gutenberg_id}.")

    # Strict UTF-8 decoding validation without stripping headers/footers.
    data.decode("utf-8")

    target.write_bytes(data)
    record = AcquisitionRecord(
        gutenberg_id=gutenberg_id,
        title=spec["title"],
        filename=spec["filename"],
        page_url=spec["page_url"],
        source_url=spec["download_url"],
        size_bytes=len(data),
        sha256=compute_sha256_bytes(data),
        retrieved_at=datetime.now(UTC).isoformat(),
    )
    return record, True


def save_acquisition_manifest(
    records: Sequence[AcquisitionRecord],
    manifest_path: Path,
) -> Path:
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    payload: dict[str, Any] = {
        "schema_version": 1,
        "source": "Project Gutenberg (official HTTPS)",
        "note": (
            "Raw downloads only (headers/footers NOT stripped). "
            "No book is approved for commercial training or added to data/manifest.json."
        ),
        "books": [asdict(rec) for rec in records],
    }
    manifest_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest_path


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Download the 3 allowlisted Project Gutenberg books into data/raw/gutenberg/."
    )
    parser.add_argument(
        "--ids",
        nargs="+",
        type=int,
        default=sorted(ALLOWED_BOOKS),
        help="Allowlisted Gutenberg IDs to download (default: 11 84 1342).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/raw/gutenberg"),
        help="Target directory for raw .txt files and acquisition_manifest.json.",
    )
    parser.add_argument("--timeout", type=float, default=20.0, help="HTTP timeout in seconds.")
    parser.add_argument("--retries", type=int, default=3, help="Max retry attempts per book.")
    parser.add_argument(
        "--allowlist-manifest",
        type=Path,
        default=None,
        help="Optional candidate manifest JSON to build a multi-book allowlist.",
    )
    parser.add_argument(
        "--max-bytes",
        type=int,
        default=5 * 1024 * 1024,
        help="Maximum allowed download size per file in bytes (default: 5 MB).",
    )
    args = parser.parse_args(argv)
    active_allowlist = (
        load_allowlist_from_manifest(args.allowlist_manifest)
        if args.allowlist_manifest is not None
        else ALLOWED_BOOKS
    )

    records: list[AcquisitionRecord] = []
    for gid in args.ids:
        rec, downloaded = download_book(
            gutenberg_id=gid,
            output_dir=args.output_dir,
            timeout=args.timeout,
            retries=args.retries,
            max_bytes=args.max_bytes,
            allowlist=active_allowlist,
        )
        status = "downloaded" if downloaded else "skipped_existing"
        print(
            f"[{status}] id={rec.gutenberg_id} | file={rec.filename} | "
            f"bytes={rec.size_bytes:,} | sha256={rec.sha256}"
        )
        records.append(rec)

    manifest_path = save_acquisition_manifest(
        records,
        args.output_dir / "acquisition_manifest.json",
    )
    print(f"Saved acquisition manifest to {manifest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
