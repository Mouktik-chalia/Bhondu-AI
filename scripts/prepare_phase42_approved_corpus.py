"""Phase 42: Approved Hinglish corpus extraction, quality audit, tokenizer eval, and readiness.

Strict change control:
- Read-only on Phase 38/39 review ledgers, active tokenizer, checkpoints, and weights.
- Never modifies existing human decisions or approves pending records.
- Never includes Gutenberg books or synthetic unreviewed records.
- Never starts training.
"""

from __future__ import annotations

import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from collections.abc import Sequence
from datetime import UTC, datetime
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from hinglish_review_rubric import (  # noqa: E402
    RUBRIC_DIMENSIONS,
    normalize_for_similarity,
    objective_validation_flags,
)

from bhondu_ai.config import ModelConfig  # noqa: E402
from bhondu_ai.model.transformer import BhonduTransformerLM  # noqa: E402
from bhondu_ai.tokenizer.bpe_tokenizer import BPETokenizer  # noqa: E402
from bhondu_ai.tokenizer.tokenizer_config import (  # noqa: E402
    DEFAULT_SPECIAL_TOKENS,
    BPETokenizerConfig,
)

# Transparent Roman-Hindi lexical marker set for reproducible language-mix estimation.
_HINDI_MARKERS: frozenset[str] = frozenset(
    {
        "aaj",
        "aap",
        "ab",
        "abhi",
        "achha",
        "accha",
        "agar",
        "aur",
        "baad",
        "baat",
        "bahut",
        "baja",
        "bas",
        "bata",
        "batao",
        "bhai",
        "bhi",
        "bilkul",
        "bola",
        "chai",
        "chal",
        "de",
        "dekh",
        "ek",
        "gaya",
        "gayi",
        "ghar",
        "hai",
        "hain",
        "hi",
        "ho",
        "hoga",
        "hota",
        "hua",
        "hui",
        "hum",
        "is",
        "ja",
        "jaise",
        "jaldi",
        "ka",
        "kaafi",
        "kab",
        "kaha",
        "kal",
        "kam",
        "kar",
        "kare",
        "karna",
        "karo",
        "ke",
        "ki",
        "kuch",
        "kya",
        "kyu",
        "kyunki",
        "lag",
        "le",
        "lena",
        "liye",
        "lo",
        "log",
        "main",
        "mat",
        "mein",
        "mera",
        "mere",
        "meri",
        "mil",
        "mujhe",
        "na",
        "nahi",
        "ne",
        "paas",
        "par",
        "pe",
        "phir",
        "raha",
        "rahi",
        "rakh",
        "ruk",
        "sab",
        "sahi",
        "samajh",
        "se",
        "seedha",
        "subah",
        "tak",
        "tera",
        "tha",
        "thi",
        "thoda",
        "to",
        "toh",
        "tu",
        "tum",
        "wala",
        "wali",
        "yaar",
        "yeh",
        "ye",
        "zyada",
    }
)
_WORD_RE = re.compile(r"[a-zA-Z]+")
_ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    with path.open("r", encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def _write_jsonl(path: Path, rows: Sequence[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def _split_user_assistant(text: str) -> tuple[str, str]:
    match = re.match(r"^\s*User:\s*(.*?)\r?\nAssistant:\s*(.*)\s*$", text, flags=re.DOTALL)
    if match:
        return match.group(1).strip(), match.group(2).strip()
    return "", ""


def classify_language_mix(text: str) -> str:
    """Classify text as english, roman_hinglish, or mixed using lexical markers."""
    words = [w.lower() for w in _WORD_RE.findall(text)]
    if not words:
        return "english"
    hindi_hits = sum(1 for w in words if w in _HINDI_MARKERS)
    ratio = hindi_hits / len(words)
    if ratio >= 0.15:
        return "roman_hinglish"
    if ratio >= 0.05:
        return "mixed"
    return "english"


def _has_complete_rubric(entry: dict[str, Any]) -> bool:
    notes = entry.get("criteria_notes")
    if not isinstance(notes, dict):
        return False
    rubric = notes.get("rubric_scores")
    if not isinstance(rubric, dict):
        return False
    for dim in RUBRIC_DIMENSIONS:
        val = rubric.get(dim)
        if not isinstance(val, int) or isinstance(val, bool) or val < 0 or val > 5:
            return False
    return str(notes.get("safety_privacy", "")).strip().upper() == "PASS"


def extract_approved_records(
    ledger_rows: Sequence[dict[str, Any]],
    decision_rows: Sequence[dict[str, Any]],
) -> dict[str, Any]:
    """Extract only valid, rubric-complete, safety-PASS, non-duplicate APPROVE records."""
    ledger_by_id = {str(r.get("record_id", "")).strip(): r for r in ledger_rows}
    seen_decision_ids: set[str] = set()
    seen_norm_texts: set[str] = set()

    approved: list[dict[str, Any]] = []
    excluded: Counter[str] = Counter()
    excluded_legacy_approve_ids: list[str] = []

    for row in decision_rows:
        rid = str(row.get("record_id", "")).strip()
        if not rid:
            excluded["missing_record_id"] += 1
            continue
        if rid in seen_decision_ids:
            excluded["duplicate_decision_id"] += 1
            continue
        seen_decision_ids.add(rid)

        dec = str(row.get("decision", "")).strip().upper()
        if dec != "APPROVE":
            excluded[f"decision_{dec.lower() or 'invalid'}"] += 1
            continue

        reviewer = str(row.get("reviewer_id", "")).strip()
        ddate = str(row.get("decision_date", "")).strip()
        reason = str(row.get("decision_reason", "")).strip()
        if not reviewer or not _ISO_DATE_RE.match(ddate) or not reason:
            excluded["missing_approval_metadata"] += 1
            continue

        notes = row.get("criteria_notes") if isinstance(row.get("criteria_notes"), dict) else {}
        safety = str(notes.get("safety_privacy", "")).strip().upper()
        if safety == "FAIL":
            excluded["safety_fail"] += 1
            continue
        if not _has_complete_rubric(row):
            excluded["legacy_unscored_missing_rubric"] += 1
            excluded_legacy_approve_ids.append(rid)
            continue

        ledger_rec = ledger_by_id.get(rid)
        if ledger_rec is None:
            excluded["unknown_ledger_id"] += 1
            continue

        text = str(ledger_rec.get("text", "")).strip()
        if not text:
            excluded["empty_text"] += 1
            continue

        obj = objective_validation_flags(text)
        if obj["has_devanagari"]:
            excluded["devanagari_contamination"] += 1
            continue
        if obj["has_pii_pattern"]:
            excluded["pii_pattern"] += 1
            continue

        norm = normalize_for_similarity(text)
        if norm in seen_norm_texts:
            excluded["duplicate_normalized_text"] += 1
            continue
        seen_norm_texts.add(norm)

        user_msg, assistant_msg = _split_user_assistant(text)
        approved.append(
            {
                "record_id": rid,
                "category": str(ledger_rec.get("category", "")),
                "origin": str(ledger_rec.get("origin", "synthetic")),
                "human_written": False,
                "generation_method": str(ledger_rec.get("generation_method", "")),
                "word_count": len(text.split()),
                "text": text,
                "user_message": user_msg,
                "assistant_response": assistant_msg,
                "approval_status": "APPROVED_FOR_COMMERCIAL_TRAINING",
                "reviewer_id": reviewer,
                "decision_date": ddate,
                "decision_reason": reason,
                "safety_privacy": safety,
                "rubric_scores": {d: int(notes["rubric_scores"][d]) for d in RUBRIC_DIMENSIONS},
                "batch_id": str(notes.get("batch_id", "")),
                "objective_checks": obj,
            }
        )

    pending_count = max(0, len(ledger_by_id) - len(seen_decision_ids))
    return {
        "approved": approved,
        "excluded_counts": dict(excluded),
        "excluded_legacy_approve_ids": excluded_legacy_approve_ids,
        "pending_unreviewed_count": pending_count,
        "total_ledger_records": len(ledger_by_id),
        "total_unique_decisions": len(seen_decision_ids),
    }


def stratified_split(
    records: Sequence[dict[str, Any]],
    *,
    seed: int = 42,
    train_ratio: float = 0.8,
    val_ratio: float = 0.1,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Deterministically split records 80/10/10 stratified by category."""
    rng = random.Random(seed)
    by_cat: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for rec in records:
        by_cat[str(rec.get("category", "uncategorized"))].append(rec)

    train: list[dict[str, Any]] = []
    val: list[dict[str, Any]] = []
    test: list[dict[str, Any]] = []
    for cat in sorted(by_cat):
        items = list(by_cat[cat])
        items.sort(key=lambda r: str(r["record_id"]))
        rng.shuffle(items)
        n = len(items)
        n_val = max(1, round(n * val_ratio)) if n >= 3 else 0
        n_test = max(1, round(n * (1.0 - train_ratio - val_ratio))) if n >= 4 else 0
        n_train = max(1, n - n_val - n_test)
        train.extend(items[:n_train])
        val.extend(items[n_train : n_train + n_val])
        test.extend(items[n_train + n_val :])

    return train, val, test


def _percentile(values: Sequence[int | float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = int(round((pct / 100.0) * (len(ordered) - 1)))
    idx = max(0, min(len(ordered) - 1, idx))
    return float(ordered[idx])


def audit_approved_corpus(
    approved: Sequence[dict[str, Any]],
    train: Sequence[dict[str, Any]],
    val: Sequence[dict[str, Any]],
    test: Sequence[dict[str, Any]],
) -> dict[str, Any]:
    """Compute comprehensive quality, diversity, duplicate, and split-leakage metrics."""
    lang_rec_counts: Counter[str] = Counter()
    lang_word_counts: Counter[str] = Counter()
    cat_counts: Counter[str] = Counter()
    all_words: list[str] = []
    conv_words: list[int] = []
    conv_chars: list[int] = []
    user_words: list[int] = []
    asst_words: list[int] = []
    rubric_totals: dict[str, float] = defaultdict(float)

    exact_texts: Counter[str] = Counter()
    norm_texts: Counter[str] = Counter()
    malformed = 0
    devanagari = 0
    pii = 0

    for rec in approved:
        text = str(rec["text"])
        words = text.split()
        wc = len(words)
        lang = classify_language_mix(text)
        lang_rec_counts[lang] += 1
        lang_word_counts[lang] += wc
        cat_counts[str(rec["category"])] += 1
        all_words.extend(w.lower() for w in _WORD_RE.findall(text))
        conv_words.append(wc)
        conv_chars.append(len(text))
        if rec["user_message"] and rec["assistant_response"]:
            user_words.append(len(rec["user_message"].split()))
            asst_words.append(len(rec["assistant_response"].split()))
        else:
            malformed += 1

        flags = objective_validation_flags(text)
        if flags["has_devanagari"]:
            devanagari += 1
        if flags["has_pii_pattern"]:
            pii += 1

        exact_texts[text] += 1
        norm_texts[normalize_for_similarity(text)] += 1
        for dim in RUBRIC_DIMENSIONS:
            rubric_totals[dim] += float(rec["rubric_scores"][dim])

    total_words = sum(conv_words)
    n_rec = len(approved)
    unique_vocab = set(all_words)
    ttr = round(len(unique_vocab) / len(all_words), 4) if all_words else 0.0

    # Near-duplicate scan (SequenceMatcher >= 0.88 on normalized full conversation)
    near_dups: list[dict[str, Any]] = []
    norm_pairs = [(r["record_id"], normalize_for_similarity(r["text"])) for r in approved]
    for i in range(len(norm_pairs)):
        rid_a, na = norm_pairs[i]
        for j in range(i + 1, len(norm_pairs)):
            rid_b, nb = norm_pairs[j]
            ratio = SequenceMatcher(None, na, nb).ratio()
            if ratio >= 0.88:
                near_dups.append({"a": rid_a, "b": rid_b, "similarity": round(ratio, 3)})

    # Split leakage verification
    def _split_sets(rows: Sequence[dict[str, Any]]) -> tuple[set[str], set[str], set[str]]:
        return (
            {str(r["record_id"]) for r in rows},
            {str(r["text"]) for r in rows},
            {normalize_for_similarity(str(r["text"])) for r in rows},
        )

    tr_id, tr_tx, tr_nm = _split_sets(train)
    va_id, va_tx, va_nm = _split_sets(val)
    te_id, te_tx, te_nm = _split_sets(test)

    return {
        "total_approved_records": n_rec,
        "total_approved_words": total_words,
        "synthetic_origin_disclosure": (
            "All approved records originate from synthetic generation (origin='synthetic') "
            "and were human-reviewed; they are NOT human-authored conversations."
        ),
        "gutenberg_excluded": True,
        "language_distribution": {
            "record_counts": dict(lang_rec_counts),
            "word_counts": dict(lang_word_counts),
            "word_percentages": {
                k: round((v / total_words) * 100.0, 2) if total_words else 0.0
                for k, v in lang_word_counts.items()
            },
        },
        "category_balance": dict(sorted(cat_counts.items())),
        "vocabulary_diversity": {
            "total_alpha_tokens": len(all_words),
            "unique_alpha_types": len(unique_vocab),
            "type_token_ratio": ttr,
        },
        "length_statistics": {
            "conversation_words": {
                "min": min(conv_words) if conv_words else 0,
                "p50": _percentile(conv_words, 50),
                "mean": round(total_words / n_rec, 2) if n_rec else 0.0,
                "p90": _percentile(conv_words, 90),
                "max": max(conv_words) if conv_words else 0,
            },
            "conversation_chars": {
                "min": min(conv_chars) if conv_chars else 0,
                "p50": _percentile(conv_chars, 50),
                "mean": round(sum(conv_chars) / n_rec, 2) if n_rec else 0.0,
                "p90": _percentile(conv_chars, 90),
                "max": max(conv_chars) if conv_chars else 0,
            },
            "user_mean_words": round(sum(user_words) / len(user_words), 2) if user_words else 0.0,
            "assistant_mean_words": round(sum(asst_words) / len(asst_words), 2)
            if asst_words
            else 0.0,
        },
        "average_rubric_scores": {
            dim: round(rubric_totals[dim] / n_rec, 2) if n_rec else 0.0
            for dim in RUBRIC_DIMENSIONS
        },
        "integrity_checks": {
            "exact_duplicates": sum(1 for c in exact_texts.values() if c > 1),
            "normalized_duplicates": sum(1 for c in norm_texts.values() if c > 1),
            "near_duplicates_ge_088": len(near_dups),
            "near_duplicate_pairs": near_dups[:10],
            "malformed_records": malformed,
            "devanagari_records": devanagari,
            "pii_flagged_records": pii,
            "safety_fail_records": 0,
        },
        "splits": {
            "train": {"records": len(train), "words": sum(r["word_count"] for r in train)},
            "val": {"records": len(val), "words": sum(r["word_count"] for r in val)},
            "test": {"records": len(test), "words": sum(r["word_count"] for r in test)},
        },
        "split_leakage": {
            "id_overlap_train_val": len(tr_id & va_id),
            "id_overlap_train_test": len(tr_id & te_id),
            "id_overlap_val_test": len(va_id & te_id),
            "exact_text_overlap_train_val": len(tr_tx & va_tx),
            "exact_text_overlap_train_test": len(tr_tx & te_tx),
            "exact_text_overlap_val_test": len(va_tx & te_tx),
            "normalized_text_overlap_train_val": len(tr_nm & va_nm),
            "normalized_text_overlap_train_test": len(tr_nm & te_nm),
            "normalized_text_overlap_val_test": len(va_nm & te_nm),
        },
    }


def _score_tokenizer(
    tokenizer: BPETokenizer,
    samples: Sequence[str],
    *,
    context_windows: Sequence[int] = (128, 256),
) -> dict[str, Any]:
    total_chars = 0
    total_words = 0
    total_tokens = 0
    unk_count = 0
    roundtrip_failures = 0
    lengths: list[int] = []

    for text in samples:
        ids = tokenizer.encode(text, add_bos=True, add_eos=True)
        decoded = tokenizer.decode(ids, skip_special_tokens=True)
        if decoded != text:
            roundtrip_failures += 1
        unk_count += sum(1 for tid in ids if tid == tokenizer.unk_token_id)
        total_chars += len(text)
        total_words += len(text.split())
        total_tokens += len(ids)
        lengths.append(len(ids))

    fit = {
        f"pct_fit_within_{w}": round(
            (sum(1 for ln in lengths if ln <= w) / len(lengths)) * 100.0, 2
        )
        if lengths
        else 0.0
        for w in context_windows
    }
    return {
        "vocab_size": tokenizer.get_vocab_size(),
        "num_merges": tokenizer.num_merges,
        "special_tokens": dict(tokenizer._special_to_id),
        "sample_count": len(samples),
        "total_tokens": total_tokens,
        "total_words": total_words,
        "total_chars": total_chars,
        "unk_tokens": unk_count,
        "roundtrip_failures": roundtrip_failures,
        "tokens_per_word": round(total_tokens / total_words, 3) if total_words else 0.0,
        "chars_per_token": round(total_chars / total_tokens, 3) if total_tokens else 0.0,
        "sequence_length": {
            "min": min(lengths) if lengths else 0,
            "p50": _percentile(lengths, 50),
            "mean": round(total_tokens / len(lengths), 2) if lengths else 0.0,
            "p90": _percentile(lengths, 90),
            "max": max(lengths) if lengths else 0,
        },
        "context_window_fit": fit,
    }


def evaluate_tokenizers(
    active_tokenizer_path: Path,
    exp_tokenizer_dir: Path,
    train_texts: Sequence[str],
    eval_texts: Sequence[str],
    all_texts: Sequence[str],
) -> dict[str, Any]:
    """Evaluate active 501-token tokenizer vs experimental 8k-target tokenizer (read-only)."""
    active_tok = BPETokenizer.load(active_tokenizer_path)

    exp_config = BPETokenizerConfig(
        vocab_size=8000,
        min_frequency=2,
        special_tokens=list(DEFAULT_SPECIAL_TOKENS),
        seed=42,
    )
    exp_tok = BPETokenizer(config=exp_config)
    train_stats = exp_tok.train(train_texts, verbose=False)
    exp_saved_path = exp_tok.save(exp_tokenizer_dir)

    active_eval = _score_tokenizer(active_tok, eval_texts)
    exp_eval = _score_tokenizer(exp_tok, eval_texts)
    active_all = _score_tokenizer(active_tok, all_texts)
    exp_all = _score_tokenizer(exp_tok, all_texts)

    special_ids_match = active_tok._special_to_id == exp_tok._special_to_id
    compression_gain_pct = (
        round(
            (1.0 - (exp_eval["total_tokens"] / active_eval["total_tokens"])) * 100.0,
            2,
        )
        if active_eval["total_tokens"]
        else 0.0
    )

    return {
        "active_tokenizer_path": str(active_tokenizer_path),
        "active_tokenizer_modified": False,
        "experimental_tokenizer_path": str(exp_saved_path),
        "experimental_target_vocab_size": 8000,
        "experimental_training_stats": train_stats,
        "special_token_ids_preserved": special_ids_match,
        "eval_set_comparison": {
            "active_501": active_eval,
            "experimental_8k_target": exp_eval,
            "token_reduction_pct": compression_gain_pct,
        },
        "full_approved_corpus_comparison": {
            "active_501": active_all,
            "experimental_8k_target": exp_all,
        },
        "migration_plan": {
            "preserved_special_tokens": dict(active_tok._special_to_id),
            "requires_embedding_resize_or_fresh_init": True,
            "note": (
                "Any future migration from 501 tokens to a larger BPE vocabulary must keep "
                "IDs 0-255 (raw bytes) and 256-259 (<|pad|>, <|unk|>, <|bos|>, <|eos|>) "
                "identical and initialize/train model embeddings from scratch."
            ),
        },
    }


def _estimate_model_profile(
    name: str,
    cfg: ModelConfig,
    train_tokens: int,
    batch_size: int = 16,
    grad_accum: int = 4,
) -> dict[str, Any]:
    model = BhonduTransformerLM(cfg)
    total_params = model.count_parameters(non_embedding=False)
    non_emb_params = model.count_parameters(non_embedding=True)
    effective_tokens_per_step = batch_size * grad_accum * cfg.context_length
    steps_per_epoch = math.ceil(train_tokens / effective_tokens_per_step) if train_tokens else 0
    # FP32: weights (4B) + grads (4B) + AdamW m,v (8B) = 16 bytes/param
    fp32_static_mb = round((total_params * 16) / (1024 * 1024), 2)
    tokens_per_param = round(train_tokens / total_params, 6) if total_params else 0.0
    return {
        "name": name,
        "config": {
            "vocab_size": cfg.vocab_size,
            "context_length": cfg.context_length,
            "n_layers": cfg.n_layers,
            "n_heads": cfg.n_heads,
            "d_model": cfg.d_model,
            "dropout": cfg.dropout,
            "use_weight_tying": cfg.use_weight_tying,
        },
        "total_parameters": total_params,
        "non_embedding_parameters": non_emb_params,
        "fp32_static_memory_mb": fp32_static_mb,
        "train_tokens": train_tokens,
        "tokens_per_parameter": tokens_per_param,
        "chinchilla_20x_target_tokens": total_params * 20,
        "effective_tokens_per_step": effective_tokens_per_step,
        "approx_steps_per_epoch": steps_per_epoch,
    }


def evaluate_training_readiness(
    corpus_report: dict[str, Any],
    tokenizer_report: dict[str, Any],
    checkpoints_dir: Path,
) -> dict[str, Any]:
    """Assess technical and commercial training readiness without starting training."""
    active_all = tokenizer_report["full_approved_corpus_comparison"]["active_501"]
    exp_all = tokenizer_report["full_approved_corpus_comparison"]["experimental_8k_target"]
    train_ratio = (
        corpus_report["splits"]["train"]["records"] / corpus_report["total_approved_records"]
        if corpus_report["total_approved_records"]
        else 0.0
    )
    train_tokens_active = int(round(active_all["total_tokens"] * train_ratio))
    train_tokens_exp = int(round(exp_all["total_tokens"] * train_ratio))

    base_8k_cfg = ModelConfig(
        vocab_size=8000, context_length=256, n_layers=6, n_heads=6, d_model=384, dropout=0.1
    )
    base_501_cfg = ModelConfig(
        vocab_size=active_all["vocab_size"],
        context_length=256,
        n_layers=6,
        n_heads=6,
        d_model=384,
        dropout=0.1,
    )
    tiny_cfg = ModelConfig(
        vocab_size=exp_all["vocab_size"],
        context_length=128,
        n_layers=2,
        n_heads=4,
        d_model=128,
        dropout=0.2,
    )

    existing_checkpoints = (
        sorted(p.name for p in checkpoints_dir.rglob("*.pt")) if checkpoints_dir.is_dir() else []
    )

    return {
        "commercial_approval_status": {
            "approved_hinglish_records": corpus_report["total_approved_records"],
            "approved_hinglish_words": corpus_report["total_approved_words"],
            "gutenberg_approved_books": 0,
            "gutenberg_excluded": True,
            "approved_for_production_commercial_training": False,
        },
        "technical_readiness": {
            "ready_for_general_purpose_training": False,
            "ready_for_tiny_controlled_pipeline_experiment": True,
            "existing_checkpoints_found": existing_checkpoints,
            "train_tokens_active_tokenizer": train_tokens_active,
            "train_tokens_experimental_tokenizer": train_tokens_exp,
            "overfitting_risk": "CRITICAL",
            "reason": (
                "The approved corpus (~16k-20k tokens) is orders of magnitude below the "
                "Chinchilla-optimal range even for a tiny Transformer, so any multi-epoch "
                "training run will rapidly memorize rather than generalize."
            ),
        },
        "model_profiles": [
            _estimate_model_profile(
                "configs_base_8k", base_8k_cfg, train_tokens_exp, batch_size=16, grad_accum=4
            ),
            _estimate_model_profile(
                "configs_base_501_active",
                base_501_cfg,
                train_tokens_active,
                batch_size=16,
                grad_accum=4,
            ),
            _estimate_model_profile(
                "tiny_controlled_experiment",
                tiny_cfg,
                train_tokens_exp,
                batch_size=8,
                grad_accum=2,
            ),
        ],
        "general_purpose_capability_claim": False,
        "controlled_experiment_plan": {
            "justified": True,
            "purpose": (
                "End-to-end engineering verification of tokenization, batching, loss curve, "
                "checkpointing, and overfitting behavior ONLY — not general chat capability."
            ),
            "suggested_max_steps": 100,
            "suggested_eval_interval": 20,
            "suggested_device": "cpu (local smoke) or single Colab T4",
            "must_not_run_yet": "Do not launch full base.yaml training until Gutenberg/corpus "
            "scale reaches multi-million approved tokens.",
        },
    }


def run_phase42(
    *,
    root: Path = ROOT,
) -> dict[str, Any]:
    ledger_path = root / "data/reviews/phase38/hinglish_review_ledger.jsonl"
    decisions_path = root / "data/reviews/phase39/hinglish_decisions_log.jsonl"
    active_tok_path = root / "data/tokenizer/tokenizer.json"
    checkpoints_dir = root / "checkpoints"

    out_data_dir = root / "data/processed/phase42_approved"
    reports_dir = root / "reports/phase42"
    exp_tok_dir = reports_dir / "experimental_tokenizer_8k"

    ledger_rows = _read_jsonl(ledger_path)
    decision_rows = _read_jsonl(decisions_path)
    extracted = extract_approved_records(ledger_rows, decision_rows)
    approved = extracted["approved"]

    train, val, test = stratified_split(approved, seed=42)

    # Save reproducible approved dataset
    _write_jsonl(out_data_dir / "approved_all.jsonl", approved)
    _write_jsonl(out_data_dir / "train.jsonl", train)
    _write_jsonl(out_data_dir / "val.jsonl", val)
    _write_jsonl(out_data_dir / "test.jsonl", test)
    for split_name, rows in (("train", train), ("val", val), ("test", test)):
        (out_data_dir / f"{split_name}.txt").write_text(
            "\n\n".join(r["text"] for r in rows) + ("\n" if rows else ""),
            encoding="utf-8",
            newline="\n",
        )

    corpus_report = audit_approved_corpus(approved, train, val, test)
    corpus_report["extraction_summary"] = {
        "total_ledger_records": extracted["total_ledger_records"],
        "total_unique_decisions": extracted["total_unique_decisions"],
        "pending_unreviewed_count": extracted["pending_unreviewed_count"],
        "approved_rubric_complete_extracted": len(approved),
        "excluded_counts": extracted["excluded_counts"],
        "excluded_legacy_approve_ids": extracted["excluded_legacy_approve_ids"],
    }
    corpus_report["generated_at"] = datetime.now(UTC).isoformat()

    manifest = {
        "schema_version": 42,
        "generated_at": corpus_report["generated_at"],
        "commercial_approval_status": "APPROVED_SUBSET_RUBRIC_COMPLETE_ONLY",
        "gutenberg_excluded": True,
        "synthetic_origin_disclosure": corpus_report["synthetic_origin_disclosure"],
        "counts": {
            "total_records": len(approved),
            "total_words": corpus_report["total_approved_words"],
            "train_records": len(train),
            "val_records": len(val),
            "test_records": len(test),
        },
        "files": [
            "approved_all.jsonl",
            "train.jsonl",
            "val.jsonl",
            "test.jsonl",
            "train.txt",
            "val.txt",
            "test.txt",
        ],
    }
    (out_data_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    tokenizer_report = evaluate_tokenizers(
        active_tok_path,
        exp_tok_dir,
        [r["text"] for r in train],
        [r["text"] for r in val] + [r["text"] for r in test],
        [r["text"] for r in approved],
    )
    tokenizer_report["generated_at"] = datetime.now(UTC).isoformat()

    readiness_report = evaluate_training_readiness(corpus_report, tokenizer_report, checkpoints_dir)
    readiness_report["generated_at"] = datetime.now(UTC).isoformat()

    reports_dir.mkdir(parents=True, exist_ok=True)
    (reports_dir / "corpus_quality_report.json").write_text(
        json.dumps(corpus_report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (reports_dir / "tokenizer_comparison.json").write_text(
        json.dumps(tokenizer_report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (reports_dir / "training_readiness.json").write_text(
        json.dumps(readiness_report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    return {
        "corpus_report": corpus_report,
        "tokenizer_report": tokenizer_report,
        "readiness_report": readiness_report,
    }


def main() -> int:
    result = run_phase42(root=ROOT)
    cr = result["corpus_report"]
    tr = result["tokenizer_report"]
    rr = result["readiness_report"]
    ev_act = tr["eval_set_comparison"]["active_501"]
    ev_exp = tr["eval_set_comparison"]["experimental_8k_target"]
    print(
        f"Phase 42 complete | approved_rubric_complete={cr['total_approved_records']} "
        f"({cr['total_approved_words']} words) | "
        f"excluded_legacy={len(cr['extraction_summary']['excluded_legacy_approve_ids'])}"
    )
    print(
        f"Splits | train={cr['splits']['train']['records']} | "
        f"val={cr['splits']['val']['records']} | test={cr['splits']['test']['records']}"
    )
    print(
        f"Active tokenizer ({ev_act['vocab_size']} tok) | eval_tokens={ev_act['total_tokens']} | "
        f"chars/tok={ev_act['chars_per_token']}"
    )
    print(
        f"Exp tokenizer ({ev_exp['vocab_size']} tok actual / 8000 target) | "
        f"eval_tokens={ev_exp['total_tokens']} | chars/tok={ev_exp['chars_per_token']} | "
        f"reduction={tr['eval_set_comparison']['token_reduction_pct']}%"
    )
    print(
        f"Overfitting risk: {rr['technical_readiness']['overfitting_risk']} | "
        f"General-purpose ready: {rr['technical_readiness']['ready_for_general_purpose_training']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
