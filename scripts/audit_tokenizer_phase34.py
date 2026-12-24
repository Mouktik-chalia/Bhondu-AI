"""Phase 34 tokenizer readiness audit against the staged English + Hinglish corpus.

Measures (WITHOUT modifying or retraining the tokenizer):
  - Active vocabulary size and special token IDs
  - Unknown token (UNK=257) frequency
  - Average characters per token
  - Average tokens per record
  - Per-language efficiency (english, roman_hinglish, mixed)
  - UTF-8 round-trip correctness
  - Context-length compatibility (256, 512, 1024, 2048)
  - Comparison against the prior Phase 31 tokenizer audit

Exports:
  - data/audits/hinglish/phase34/tokenizer_readiness_v4.json
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from bhondu_ai.tokenizer import BPETokenizer

_SPECIAL_IDS = {"pad": 256, "unk": 257, "bos": 258, "eos": 259}
_CONTEXT_WINDOWS = (256, 512, 1024, 2048)


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def audit_tokenizer(
    tokenizer_path: Path,
    split_files: Sequence[Path],
    previous_audit_path: Path | None = None,
) -> dict[str, Any]:
    tok = BPETokenizer.load(str(tokenizer_path))
    vocab_size = tok.get_vocab_size()
    unk_id = _SPECIAL_IDS["unk"]

    records: list[dict[str, Any]] = []
    for p in split_files:
        if p.is_file():
            records.extend(_read_jsonl(p))

    total_chars = 0
    total_tokens = 0
    unk_tokens = 0
    roundtrip_ok = 0
    roundtrip_fail = 0
    token_lengths: list[int] = []
    by_lang: dict[str, dict[str, int]] = defaultdict(
        lambda: {"records": 0, "chars": 0, "tokens": 0, "unk_tokens": 0, "roundtrip_ok": 0}
    )

    for rec in records:
        text = str(rec.get("text", ""))
        lang = str(rec.get("language_class", "unknown"))
        ids = tok.encode(text)
        decoded = tok.decode(ids)

        n_chars = len(text)
        n_toks = len(ids)
        n_unk = sum(1 for tid in ids if tid == unk_id)
        ok = decoded == text

        total_chars += n_chars
        total_tokens += n_toks
        unk_tokens += n_unk
        token_lengths.append(n_toks)
        if ok:
            roundtrip_ok += 1
        else:
            roundtrip_fail += 1

        bucket = by_lang[lang]
        bucket["records"] += 1
        bucket["chars"] += n_chars
        bucket["tokens"] += n_toks
        bucket["unk_tokens"] += n_unk
        if ok:
            bucket["roundtrip_ok"] += 1

    lang_metrics: dict[str, dict[str, Any]] = {}
    for lang, b in sorted(by_lang.items()):
        lang_metrics[lang] = {
            "records": b["records"],
            "chars": b["chars"],
            "tokens": b["tokens"],
            "unk_tokens": b["unk_tokens"],
            "unk_rate": round(b["unk_tokens"] / b["tokens"], 6) if b["tokens"] else 0.0,
            "avg_chars_per_token": round(b["chars"] / b["tokens"], 4) if b["tokens"] else 0.0,
            "avg_tokens_per_record": round(b["tokens"] / b["records"], 2) if b["records"] else 0.0,
            "roundtrip_ok_pct": (
                round((b["roundtrip_ok"] / b["records"]) * 100.0, 2) if b["records"] else 0.0
            ),
        }

    ctx_compat: dict[str, dict[str, Any]] = {}
    n_recs = len(token_lengths)
    for ctx in _CONTEXT_WINDOWS:
        fit = sum(1 for tl in token_lengths if tl <= ctx)
        ctx_compat[str(ctx)] = {
            "records_fitting": fit,
            "fit_pct": round((fit / n_recs) * 100.0, 2) if n_recs else 0.0,
            "records_exceeding": n_recs - fit,
        }

    prev_active_vocab = None
    if previous_audit_path and previous_audit_path.is_file():
        prev = json.loads(previous_audit_path.read_text(encoding="utf-8"))
        prev_active_vocab = prev.get("active_vocab_size")

    avg_cpt = round(total_chars / total_tokens, 4) if total_tokens else 0.0
    # Honest vocabulary recommendation grounded in observed byte-level BPE compression:
    # Current 501 active tokens yields ~1.1-1.3 chars/token (near raw bytes).
    # For a ~111k-word staged bilingual corpus scaling to a few million words on T4,
    # 8,000 tokens is recommended initially (matching model configs), avoiding sparse
    # unused embeddings that would happen at 32k+.
    return {
        "schema_version": 4,
        "tokenizer_path": str(tokenizer_path).replace("\\", "/"),
        "tokenizer_modified": False,
        "active_vocab_size": vocab_size,
        "previous_audit_active_vocab_size": prev_active_vocab,
        "target_vocab_size": 8000,
        "special_token_ids": _SPECIAL_IDS,
        "total_records_audited": n_recs,
        "total_chars": total_chars,
        "total_tokens": total_tokens,
        "unk_token_count": unk_tokens,
        "unk_token_rate": round(unk_tokens / total_tokens, 6) if total_tokens else 0.0,
        "avg_chars_per_token": avg_cpt,
        "avg_tokens_per_record": round(total_tokens / n_recs, 2) if n_recs else 0.0,
        "max_tokens_in_record": max(token_lengths, default=0),
        "roundtrip_ok_count": roundtrip_ok,
        "roundtrip_fail_count": roundtrip_fail,
        "roundtrip_ok_pct": round((roundtrip_ok / n_recs) * 100.0, 2) if n_recs else 0.0,
        "by_language_group": lang_metrics,
        "context_length_compatibility": ctx_compat,
        "recommended_future_vocab_size": 8000,
        "recommendation_rationale": (
            f"Current tokenizer has only {vocab_size} active tokens ({avg_cpt} chars/token, "
            "near raw byte-level). Retraining to 8,000 tokens on the approved bilingual corpus "
            "improves compression substantially while keeping the embedding table compact for "
            "Colab T4 training and matching existing model YAML configs."
        ),
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit tokenizer against staged bilingual corpus.")
    parser.add_argument(
        "--tokenizer",
        type=Path,
        default=Path("data/tokenizer/tokenizer.json"),
    )
    parser.add_argument(
        "--splits-dir",
        type=Path,
        default=Path("data/processed/bilingual_balanced_staging_v4"),
    )
    parser.add_argument(
        "--previous-audit",
        type=Path,
        default=Path("data/audits/hinglish/tokenizer_readiness.json"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/audits/hinglish/phase34/tokenizer_readiness_v4.json"),
    )
    args = parser.parse_args(argv)

    split_files = [
        args.splits_dir / "train.jsonl",
        args.splits_dir / "val.jsonl",
        args.splits_dir / "test.jsonl",
    ]
    report = audit_tokenizer(args.tokenizer, split_files, args.previous_audit)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"Tokenizer Audit | vocab={report['active_vocab_size']} | "
        f"records={report['total_records_audited']} | "
        f"avg_chars_per_tok={report['avg_chars_per_token']} | "
        f"unk={report['unk_token_count']} | "
        f"roundtrip_ok={report['roundtrip_ok_pct']}%"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
