"""Phase 34 Roman Hinglish expansion pipeline (provider-checked, honest offline fallback).

Design rules:
  1. Checks whether a genuine LLM generation provider is configured
     (OpenAI, Gemini, Anthropic, Groq, Mistral, or Ollama).
  2. Never prints or writes API secret values.
  3. Never generates 10,000 fake rows by multiplying or slot-filling a small
     seed set.
  4. When no provider is configured, saves an honest provider-check report
     and supports assembling real curated offline batches via ``--from-batches-dir``.
  5. Every assembled record is explicitly labelled ``origin="synthetic"``,
     ``is_human_written=False``, and records full generation provenance.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
from collections import Counter
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

CATEGORIES: tuple[str, ...] = (
    "casual_daily",
    "friend_to_friend",
    "qa_detailed",
    "explanations_teaching",
    "college_student",
    "tech_programming",
    "shopping_money",
    "problem_solving",
    "multi_turn",
    "code_switching",
)

_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE_RE = re.compile(r"(?:\+91[\s-]?)?\b[6-9]\d{9}\b")
_WORD_RE = re.compile(r"[A-Za-z0-9']+")

_PROVIDER_SPECS: tuple[dict[str, Any], ...] = (
    {"name": "openai", "env_key": "OPENAI_API_KEY", "package": "openai"},
    {"name": "anthropic", "env_key": "ANTHROPIC_API_KEY", "package": "anthropic"},
    {"name": "gemini", "env_key": "GEMINI_API_KEY", "package": "google"},
    {"name": "groq", "env_key": "GROQ_API_KEY", "package": "groq"},
    {"name": "mistral", "env_key": "MISTRAL_API_KEY", "package": "mistralai"},
    {"name": "ollama_local", "env_key": "OLLAMA_HOST", "package": None},
)


def detect_providers() -> dict[str, Any]:
    """Detect configured LLM providers and installed SDKs without exposing secrets."""
    providers: list[dict[str, Any]] = []
    available: list[str] = []
    for spec in _PROVIDER_SPECS:
        has_env = bool(os.environ.get(spec["env_key"]))
        pkg = spec["package"]
        has_pkg = True if pkg is None else bool(importlib.util.find_spec(pkg))
        ready = has_env and has_pkg
        if ready:
            available.append(spec["name"])
        providers.append(
            {
                "provider": spec["name"],
                "env_var": spec["env_key"],
                "env_configured": has_env,
                "sdk_installed": has_pkg,
                "ready": ready,
            }
        )
    embedding_available = bool(
        importlib.util.find_spec("sentence_transformers")
        or importlib.util.find_spec("transformers")
    )
    return {
        "checked_at": datetime.now(UTC).isoformat(),
        "providers": providers,
        "available_providers": available,
        "any_llm_provider_ready": bool(available),
        "semantic_embedding_available": embedding_available,
        "honesty_note": (
            "No template multiplication is performed when LLM providers are unavailable."
            if not available
            else f"Ready provider(s): {', '.join(available)}."
        ),
    }


def assemble_from_batches(
    batches_dir: Path,
    output_jsonl: Path,
    output_meta: Path,
    generation_method: str = "curated_offline_batch_v4",
    seed: int = 42,
) -> dict[str, Any]:
    """Validate and assemble curated JSONL batch files into a single v4 dataset."""
    if not batches_dir.is_dir():
        raise FileNotFoundError(f"Batches directory not found: {batches_dir}")

    now_iso = datetime.now(UTC).isoformat()
    records: list[dict[str, Any]] = []
    cat_counts: Counter[str] = Counter()
    seen_texts: set[str] = set()
    skipped_dups = 0
    total_words = 0

    for batch_path in sorted(batches_dir.glob("*.jsonl")):
        with batch_path.open("r", encoding="utf-8") as handle:
            for line_no, raw_line in enumerate(handle, start=1):
                line = raw_line.strip()
                if not line:
                    continue
                item = json.loads(line)
                category = str(item.get("category", batch_path.stem))
                if category not in CATEGORIES:
                    raise ValueError(
                        f"Unknown category '{category}' in {batch_path.name}:{line_no}."
                    )
                text = str(item.get("text", "")).strip()
                if not text:
                    u = str(item.get("u", "")).strip()
                    a = str(item.get("a", "")).strip()
                    if not u or not a:
                        raise ValueError(f"Empty text/u/a in {batch_path.name}:{line_no}.")
                    u2 = str(item.get("u2", "")).strip()
                    a2 = str(item.get("a2", "")).strip()
                    if u2 and a2:
                        text = f"User: {u}\nAssistant: {a}\nUser: {u2}\nAssistant: {a2}"
                    else:
                        text = f"User: {u}\nAssistant: {a}"

                if _DEVANAGARI_RE.search(text):
                    raise ValueError(f"Devanagari detected in {batch_path.name}:{line_no}.")
                if _EMAIL_RE.search(text) or _PHONE_RE.search(text):
                    raise ValueError(f"PII detected in {batch_path.name}:{line_no}.")

                norm_key = re.sub(r"\s+", " ", text.lower())
                if norm_key in seen_texts:
                    skipped_dups += 1
                    continue
                seen_texts.add(norm_key)

                rec_id = str(item.get("id", f"hg_v4_{category}_{cat_counts[category] + 1:04d}"))
                wc = len(_WORD_RE.findall(text))
                total_words += wc
                records.append(
                    {
                        "id": rec_id,
                        "category": category,
                        "text": text,
                        "word_count": wc,
                        "language": "roman_hinglish",
                        "script": "latin",
                        "origin": "synthetic",
                        "is_human_written": False,
                        "generation_method": str(item.get("generation_method", generation_method)),
                        "source_batch": batch_path.name,
                        "seed": seed,
                        "created_at": now_iso,
                        "content_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                        "license_name": "first_party_synthetic_unapproved",
                        "approval_status": "pending_review",
                    }
                )
                cat_counts[category] += 1

    output_jsonl.parent.mkdir(parents=True, exist_ok=True)
    with output_jsonl.open("w", encoding="utf-8", newline="\n") as fh:
        for rec in records:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

    meta: dict[str, Any] = {
        "schema_version": 4,
        "dataset_file": str(output_jsonl).replace("\\", "/"),
        "dataset_sha256": hashlib.sha256(output_jsonl.read_bytes()).hexdigest(),
        "total_records": len(records),
        "skipped_exact_duplicates": skipped_dups,
        "total_words": total_words,
        "category_counts": dict(cat_counts),
        "origin": "synthetic",
        "is_human_written": False,
        "generation_method": generation_method,
        "seed": seed,
        "created_at": now_iso,
        "approval_status": "pending_review",
        "approved_for_commercial_training": False,
    }
    output_meta.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return meta


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Phase 34 Hinglish v4 expansion pipeline.")
    parser.add_argument(
        "--check-providers",
        action="store_true",
        help="Check available LLM APIs and embedding libraries without exposing secrets.",
    )
    parser.add_argument(
        "--report-path",
        type=Path,
        default=Path("data/audits/hinglish/phase34/v4_provider_check.json"),
    )
    parser.add_argument(
        "--from-batches-dir",
        type=Path,
        default=None,
        help="Assemble curated non-duplicated JSONL batches into pilot_10000_v4.jsonl.",
    )
    parser.add_argument(
        "--output-jsonl",
        type=Path,
        default=Path("data/synthetic/hinglish/pilot_10000_v4.jsonl"),
    )
    parser.add_argument(
        "--output-meta",
        type=Path,
        default=Path("data/synthetic/hinglish/pilot_10000_v4_metadata.json"),
    )
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)

    if args.from_batches_dir is not None:
        meta = assemble_from_batches(
            batches_dir=args.from_batches_dir,
            output_jsonl=args.output_jsonl,
            output_meta=args.output_meta,
            seed=args.seed,
        )
        print(
            f"Assembled v4 | total={meta['total_records']} | "
            f"skipped_dups={meta['skipped_exact_duplicates']} | words={meta['total_words']:,}"
        )
        return 0

    status = detect_providers()
    args.report_path.parent.mkdir(parents=True, exist_ok=True)
    args.report_path.write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"Provider Check | llm_ready={status['any_llm_provider_ready']} | "
        f"available={status['available_providers']} | "
        f"embeddings={status['semantic_embedding_available']}"
    )
    if not status["any_llm_provider_ready"]:
        print(
            "HONEST LIMITATION: No LLM provider API key/SDK or local Ollama host is configured. "
            "Refusing to fabricate 10,000 rows by multiplying a small seed set. "
            "Supply --from-batches-dir with curated batches or configure a provider first."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
