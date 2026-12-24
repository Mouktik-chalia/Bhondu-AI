"""Resumable, budget-controlled Roman Hinglish batch generator (Phase 35).

Default mode is DRY-RUN: zero API calls are made unless ``--execute`` is
explicitly passed. Cloud providers additionally require ``--max-budget-usd``
when pricing metadata is provided.

Saves each successful batch separately under:
  ``data/synthetic/hinglish/batches/phase35/<category>_batch_<NNNN>.jsonl``
and updates ``checkpoint.json`` after every batch so completed batches are
never lost on failure.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from bhondu_ai.data_generation.providers import (
    DEFAULT_MODELS,
    BaseGenerationProvider,
    BudgetExceededError,
    GenerationConfig,
    MalformedResponseError,
    ProviderError,
    get_provider,
    parse_json_payload,
)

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

_SYSTEM_PROMPT = (
    "You are generating original, natural, everyday English and Roman-script Hinglish "
    "conversations for training a general-purpose chatbot. "
    "Rules: (1) Roman/Latin script ONLY — zero Devanagari. "
    "(2) Mix English and conversational Hindi naturally; English-only or Hinglish-heavy "
    "items are welcome where natural. (3) Varied sentence lengths (short, medium, long) "
    "and structures; avoid repeating templates or fillers. "
    "(4) No personal data, emails, phone numbers, or copied internet chats. "
    "(5) Return ONLY a valid JSON array of objects."
)


def _build_user_prompt(category: str, batch_size: int, batch_index: int) -> str:
    if category == "multi_turn":
        schema = '{"u":"...","a":"...","u2":"...","a2":"..."}'
    else:
        schema = '{"u":"...","a":"..."}'
    return (
        f"Generate exactly {batch_size} diverse, original conversation records for category "
        f"'{category}' (batch #{batch_index}). Return a JSON array where each element matches "
        f"{schema}. Make every item distinct in topic, phrasing, and length."
    )


def _normalize_key(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def _validate_and_wrap(
    item: Any,
    *,
    category: str,
    record_id: str,
    provider: str,
    model: str,
    settings: dict[str, Any],
    seen_keys: set[str],
    now_iso: str,
) -> dict[str, Any] | None:
    if not isinstance(item, dict):
        return None
    u = str(item.get("u", "")).strip()
    a = str(item.get("a", "")).strip()
    if not u or not a:
        return None

    if category == "multi_turn":
        u2 = str(item.get("u2", "")).strip()
        a2 = str(item.get("a2", "")).strip()
        if not u2 or not a2:
            return None
        text = f"User: {u}\nAssistant: {a}\nUser: {u2}\nAssistant: {a2}"
        turns = [
            {"role": "user", "content": u},
            {"role": "assistant", "content": a},
            {"role": "user", "content": u2},
            {"role": "assistant", "content": a2},
        ]
        turn_count = 2
    else:
        text = f"User: {u}\nAssistant: {a}"
        turns = [
            {"role": "user", "content": u},
            {"role": "assistant", "content": a},
        ]
        turn_count = 1

    if _DEVANAGARI_RE.search(text):
        return None
    if _EMAIL_RE.search(text) or _PHONE_RE.search(text):
        return None

    norm = _normalize_key(text)
    if norm in seen_keys:
        return None
    seen_keys.add(norm)

    return {
        "id": record_id,
        "category": category,
        "user": u,
        "assistant": a,
        "turns": turns,
        "text": text,
        "turn_count": turn_count,
        "word_count": len(_WORD_RE.findall(text)),
        "language": "roman_hinglish",
        "script": "latin",
        "origin": "synthetic",
        "is_human_written": False,
        "generation_method": "model_assisted_phase35",
        "provider": provider,
        "model": model,
        "generation_settings": settings,
        "created_at": now_iso,
        "content_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        "license_name": "first_party_synthetic_unapproved",
        "approval_status": "pending_review",
    }


def _load_checkpoint(path: Path) -> dict[str, Any]:
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    return {
        "schema_version": 5,
        "completed_batches": [],
        "failed_batches": [],
        "category_counts": {},
        "total_records": 0,
        "requests_made": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "estimated_cost_usd": 0.0,
        "updated_at": None,
    }


def _save_checkpoint(path: Path, ckpt: dict[str, Any]) -> None:
    ckpt["updated_at"] = datetime.now(UTC).isoformat()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(ckpt, ensure_ascii=False, indent=2), encoding="utf-8")


def _load_existing_keys(batches_dir: Path) -> set[str]:
    keys: set[str] = set()
    if not batches_dir.is_dir():
        return keys
    for p in sorted(batches_dir.glob("*.jsonl")):
        if p.name == "failed_batches.jsonl":
            continue
        with p.open("r", encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                rec = json.loads(line)
                if "text" in rec:
                    keys.add(_normalize_key(str(rec["text"])))
    return keys


def run_generation(
    *,
    provider: BaseGenerationProvider,
    batches_dir: Path,
    per_category: int = 1000,
    batch_size: int = 25,
    max_requests: int = 10,
    max_budget_usd: float | None = None,
    resume: bool = True,
    execute: bool = False,
) -> dict[str, Any]:
    """Run dry-run planning or resumable batch generation for Phase 35."""
    if batch_size < 1:
        raise ValueError("batch_size must be >= 1.")
    if per_category < 1:
        raise ValueError("per_category must be >= 1.")
    if max_requests < 1:
        raise ValueError("max_requests must be >= 1.")

    batches_per_cat = (per_category + batch_size - 1) // batch_size
    total_planned_batches = batches_per_cat * len(CATEGORIES)

    if not execute:
        return {
            "mode": "dry_run",
            "provider": provider.provider_name,
            "model": provider.config.model,
            "provider_configured": provider.is_configured(),
            "categories": list(CATEGORIES),
            "per_category_target": per_category,
            "total_target_records": per_category * len(CATEGORIES),
            "batch_size": batch_size,
            "total_planned_batches": total_planned_batches,
            "max_requests_limit": max_requests,
            "max_budget_usd": max_budget_usd,
            "api_calls_made": 0,
            "batches_dir": str(batches_dir).replace("\\", "/"),
        }

    if provider.provider_name not in ("ollama", "offline_mock") and max_budget_usd is None:
        raise BudgetExceededError(
            "Explicit --max-budget-usd is required when executing cloud provider generation."
        )

    batches_dir.mkdir(parents=True, exist_ok=True)
    ckpt_path = batches_dir / "checkpoint.json"
    failed_log = batches_dir / "failed_batches.jsonl"
    ckpt = _load_checkpoint(ckpt_path) if resume else _load_checkpoint(Path("__none__"))
    completed = set(ckpt.get("completed_batches", []))
    cat_counts: Counter[str] = Counter(ckpt.get("category_counts", {}))
    seen_keys = _load_existing_keys(batches_dir) if resume else set()

    run_requests = 0
    run_records = 0

    for category in CATEGORIES:
        for batch_idx in range(1, batches_per_cat + 1):
            batch_id = f"{category}_batch_{batch_idx:04d}"
            if batch_id in completed:
                continue
            if run_requests >= max_requests:
                break
            if (
                max_budget_usd is not None
                and float(ckpt.get("estimated_cost_usd", 0.0)) >= max_budget_usd
            ):
                raise BudgetExceededError(
                    f"Budget limit ${max_budget_usd:.4f} reached; stopping safely after "
                    f"{ckpt['total_records']} saved records."
                )

            now_iso = datetime.now(UTC).isoformat()
            user_prompt = _build_user_prompt(category, batch_size, batch_idx)
            run_requests += 1
            ckpt["requests_made"] = int(ckpt.get("requests_made", 0)) + 1

            try:
                result = provider.generate(_SYSTEM_PROMPT, user_prompt)
                payload = parse_json_payload(result.raw_text)
                if not isinstance(payload, list):
                    raise MalformedResponseError("Expected JSON array from provider.")
            except (ProviderError, MalformedResponseError) as exc:
                entry = {
                    "batch_id": batch_id,
                    "category": category,
                    "error": str(exc),
                    "timestamp": now_iso,
                }
                ckpt.setdefault("failed_batches", []).append(batch_id)
                with failed_log.open("a", encoding="utf-8", newline="\n") as fh:
                    fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
                _save_checkpoint(ckpt_path, ckpt)
                continue

            accepted_batch: list[dict[str, Any]] = []
            for item in payload:
                next_idx = cat_counts[category] + 1
                rid = f"hg_v5_{category}_{next_idx:04d}"
                wrapped = _validate_and_wrap(
                    item,
                    category=category,
                    record_id=rid,
                    provider=result.provider,
                    model=result.model,
                    settings=result.settings,
                    seen_keys=seen_keys,
                    now_iso=result.timestamp,
                )
                if wrapped is not None:
                    accepted_batch.append(wrapped)
                    cat_counts[category] += 1

            batch_file = batches_dir / f"{batch_id}.jsonl"
            with batch_file.open("w", encoding="utf-8", newline="\n") as fh:
                for row in accepted_batch:
                    fh.write(json.dumps(row, ensure_ascii=False) + "\n")

            ckpt["input_tokens"] = int(ckpt.get("input_tokens", 0)) + result.input_tokens
            ckpt["output_tokens"] = int(ckpt.get("output_tokens", 0)) + result.output_tokens
            if result.estimated_cost_usd is not None:
                ckpt["estimated_cost_usd"] = round(
                    float(ckpt.get("estimated_cost_usd", 0.0)) + result.estimated_cost_usd, 6
                )
            ckpt.setdefault("completed_batches", []).append(batch_id)
            ckpt["category_counts"] = dict(cat_counts)
            ckpt["total_records"] = int(ckpt.get("total_records", 0)) + len(accepted_batch)
            completed.add(batch_id)
            run_records += len(accepted_batch)
            _save_checkpoint(ckpt_path, ckpt)

        if run_requests >= max_requests:
            break

    return {
        "mode": "execute",
        "provider": provider.provider_name,
        "model": provider.config.model,
        "requests_this_run": run_requests,
        "records_saved_this_run": run_records,
        "checkpoint": ckpt,
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Phase 35 resumable Hinglish batch generator.")
    parser.add_argument(
        "--provider",
        choices=tuple(sorted(DEFAULT_MODELS)),
        default="gemini",
    )
    parser.add_argument("--model", type=str, default=None)
    parser.add_argument("--per-category", type=int, default=1000)
    parser.add_argument("--batch-size", type=int, default=25)
    parser.add_argument("--max-requests", type=int, default=10)
    parser.add_argument("--max-budget-usd", type=float, default=None)
    parser.add_argument("--input-cost-per-1m", type=float, default=None)
    parser.add_argument("--output-cost-per-1m", type=float, default=None)
    parser.add_argument(
        "--batches-dir",
        type=Path,
        default=Path("data/synthetic/hinglish/batches/phase35"),
    )
    parser.add_argument("--no-resume", action="store_true")
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Actually invoke the configured provider (default is dry-run).",
    )
    parser.add_argument(
        "--output-plan",
        type=Path,
        default=Path("data/audits/hinglish/phase35/generation_dry_run.json"),
    )
    args = parser.parse_args(argv)

    model = args.model or DEFAULT_MODELS[args.provider]
    cfg = GenerationConfig(
        model=model,
        input_cost_per_1m=args.input_cost_per_1m,
        output_cost_per_1m=args.output_cost_per_1m,
    )
    provider = get_provider(args.provider, cfg)
    summary = run_generation(
        provider=provider,
        batches_dir=args.batches_dir,
        per_category=args.per_category,
        batch_size=args.batch_size,
        max_requests=args.max_requests,
        max_budget_usd=args.max_budget_usd,
        resume=not args.no_resume,
        execute=args.execute,
    )
    if summary["mode"] == "dry_run":
        args.output_plan.parent.mkdir(parents=True, exist_ok=True)
        args.output_plan.write_text(
            json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(
            f"DRY-RUN | provider={summary['provider']} | model={summary['model']} | "
            f"configured={summary['provider_configured']} | "
            f"target={summary['total_target_records']} | "
            f"batches={summary['total_planned_batches']} | api_calls=0"
        )
    else:
        print(
            f"EXECUTE | provider={summary['provider']} | requests={summary['requests_this_run']} | "
            f"saved={summary['records_saved_this_run']} | "
            f"total={summary['checkpoint']['total_records']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
