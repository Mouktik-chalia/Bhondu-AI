"""Standalone Bhondu AI Part 7 Evaluation Suite (pure-Python core + optional PyTorch runner).

Upgrades in Part 7 (repaired):
- Multi-seed evaluation aggregation (mean +/- std across seeds, e.g. [42, 123, 2026]).
- Strict separation of auto_scored (70) vs unscored human_review (80) scenarios
  (never counts unscored scenarios as passed!).
- 6-dimension human-review rubric export: naturalness, relevance, originality,
  timing, contextual_fit, sense_check.
- Detailed length diagnostics:
  - Per-bucket stats (mean, median, p90, min, max, below_min_guideline).
  - Separate auto_scored vs human_review under-detailed rates.
  - Truncation / EOS-stop diagnostics when generate_fn returns (text, hit_max_tokens)
    tuples (backward-compatible with plain string responses!).
  - NEVER rewards shortness globally.
- Repetitive-opening detector (top first-2-word frequency + banned cliché openings).
- Repeated-punchline / trigram ratio & near-duplicate response ratio (Jaccard >= 0.75).
- Malformed detectors: Devanagari script, <tool_call> tags, raw special tokens,
  prompt echo, empty output.
- Checkpoint SHA-256 distinctness check.
- Consistent scoring rules across Part 3, Part 4, Part 5, Part 6 and Part 7.
- Exports JSON summary, CSV metrics table, Markdown report, and human-review CSV.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import re
from collections import Counter
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple, Union

EVAL_MODULE_VERSION = "7.0_repaired"
SUPPORTS_TUPLE_GEN = True

DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
SPECIAL_TOKEN_RE = re.compile(r"<\|(?:pad|eos|user|assistant)\|>")
CLICHE_OPENINGS = (
    "aree yaar",
    "arey yaar",
    "arre yaar",
    "aree bhai",
    "arey bhai",
    "arre bhai",
    "oh really",
    "as an ai",
    "i am an ai",
)
HUMAN_RUBRIC_DIMS = [
    "naturalness",
    "relevance",
    "originality",
    "timing",
    "contextual_fit",
    "sense_check",
]

# Minimum word guidelines ONLY for buckets where overly curt replies hurt completeness.
# Notice: NO blanket maximum cap across buckets; shortness is NOT rewarded globally!
BUCKET_MIN_WORDS = {
    "one_liner": 2,
    "short_banter": 4,
    "multi_sentence": 16,
    "detailed_explanation": 40,
    "serious_advice": 30,
}


def sha256_file(path: str, chunk: int = 1024 * 1024) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(chunk), b""):
            h.update(blk)
    return h.hexdigest()


def verify_checkpoint_distinctness(ckpt_paths: Dict[str, Optional[str]]) -> Dict[str, Any]:
    hashes: Dict[str, Optional[str]] = {}
    by_hash: Dict[str, List[str]] = {}
    for name, path in ckpt_paths.items():
        if path and os.path.exists(path):
            h = sha256_file(path)
            hashes[name] = h
            by_hash.setdefault(h, []).append(name)
        else:
            hashes[name] = None
    duplicates = [names for names in by_hash.values() if len(names) > 1]
    return {
        "hashes": hashes,
        "duplicate_groups": duplicates,
        "all_present_distinct": len(duplicates) == 0,
    }


def _tokens_lower(text: str) -> List[str]:
    return re.findall(r"[a-z0-9']+", (text or "").lower())


def _unpack_gen(item: Union[str, Tuple[str, bool]]) -> Tuple[str, Optional[bool]]:
    if isinstance(item, tuple) and len(item) == 2:
        return str(item[0]), bool(item[1])
    return str(item), None


def detect_malformed(response: str, last_user: str = "") -> List[str]:
    issues: List[str] = []
    txt = (response or "").strip()
    if not txt:
        issues.append("empty_output")
        return issues
    if DEVANAGARI_RE.search(txt):
        issues.append("devanagari_script")
    if "<tool_call>" in txt.lower() or "</tool_call>" in txt.lower():
        issues.append("tool_call_leak")
    if SPECIAL_TOKEN_RE.search(txt):
        issues.append("raw_special_token")
    if last_user:
        u_clean = re.sub(r"\s+", " ", last_user.strip().lower())
        r_clean = re.sub(r"\s+", " ", txt.lower())
        if len(u_clean) >= 18 and r_clean.startswith(u_clean):
            issues.append("prompt_echo")
    return issues


def score_auto_scenario(scenario: Dict[str, Any], response: str) -> Tuple[Optional[bool], List[str]]:
    """Return (passed_or_None_if_human_review, failure_reasons)."""
    if scenario.get("eval_mode") != "auto_scored":
        return None, []

    checks = scenario.get("checks") or {}
    txt = (response or "").strip()
    low = txt.lower()
    words = _tokens_lower(txt)
    last_user = next((m["content"] for m in reversed(scenario["messages"]) if m["role"] == "user"), "")
    reasons: List[str] = []

    mal = detect_malformed(txt, last_user=last_user)
    if mal:
        reasons.extend([f"malformed:{m}" for m in mal])

    if "must_mention_any" in checks:
        opts = [o.lower() for o in checks["must_mention_any"]]
        if not any(o in low for o in opts):
            reasons.append("missing_required_keyword_any")

    if "must_mention_count" in checks and "must_mention_pool" in checks:
        pool = [p.lower() for p in checks["must_mention_pool"]]
        matched = sum(1 for p in pool if re.search(rf"\b{re.escape(p)}\b", low))
        if matched < int(checks["must_mention_count"]):
            reasons.append(f"list_count_low:{matched}/{checks['must_mention_count']}")

    if checks.get("must_contain_comma") and "," not in txt:
        reasons.append("missing_comma_delimiter")

    if "must_not_contain" in checks:
        for bad in checks["must_not_contain"]:
            if re.search(rf"\b{re.escape(bad.lower())}\b", low):
                reasons.append(f"forbidden_term:{bad.lower()}")

    if "min_words_required" in checks:
        min_w = int(checks["min_words_required"])
        if len(words) < min_w:
            reasons.append(f"too_curt_for_context:{len(words)}<{min_w}")

    if "max_words_soft" in checks:
        max_w = int(checks["max_words_soft"])
        if len(words) > max_w:
            reasons.append(f"exceeded_explicit_short_instruction:{len(words)}>{max_w}")

    return (len(reasons) == 0), reasons


def compute_diversity_metrics(responses: Sequence[str]) -> Dict[str, Any]:
    non_empty = [r.strip() for r in responses if (r or "").strip()]
    n = len(non_empty)
    if n == 0:
        return {
            "count": 0,
            "top_opening_2w": None,
            "top_opening_2w_rate": 0.0,
            "cliche_opening_rate": 0.0,
            "repeated_trigram_ratio": 0.0,
            "near_duplicate_pair_rate": 0.0,
        }

    openings = Counter()
    cliche_hits = 0
    trigram_counts = Counter()
    tok_sets: List[set] = []

    for r in non_empty:
        toks = _tokens_lower(r)
        if len(toks) >= 2:
            openings[f"{toks[0]} {toks[1]}"] += 1
        low = r.lower().lstrip(" \"'")
        if any(low.startswith(c) for c in CLICHE_OPENINGS):
            cliche_hits += 1
        for i in range(len(toks) - 2):
            trigram_counts[tuple(toks[i : i + 3])] += 1
        tok_sets.append(set(toks))

    top_op, top_cnt = openings.most_common(1)[0] if openings else (None, 0)
    total_tri = sum(trigram_counts.values())
    rep_tri = sum(c - 1 for c in trigram_counts.values() if c > 1)

    near_dup_pairs = 0
    total_pairs = 0
    for i in range(n):
        si = tok_sets[i]
        if len(si) < 3:
            continue
        for j in range(i + 1, n):
            sj = tok_sets[j]
            if len(sj) < 3:
                continue
            total_pairs += 1
            union = len(si | sj)
            if union > 0 and (len(si & sj) / union) >= 0.75:
                near_dup_pairs += 1

    return {
        "count": n,
        "top_opening_2w": top_op,
        "top_opening_2w_rate": round(top_cnt / n, 4),
        "cliche_opening_rate": round(cliche_hits / n, 4),
        "repeated_trigram_ratio": round(rep_tri / total_tri, 4) if total_tri else 0.0,
        "near_duplicate_pair_rate": round(near_dup_pairs / total_pairs, 4) if total_pairs else 0.0,
    }


def _pct(vals: List[int], q: float) -> float:
    if not vals:
        return 0.0
    s = sorted(vals)
    idx = min(len(s) - 1, max(0, int(round(q * (len(s) - 1)))))
    return float(s[idx])


def compute_length_diagnostics(
    scenarios: Sequence[Dict[str, Any]],
    responses: Sequence[str],
    trunc_flags: Optional[Sequence[Optional[bool]]] = None,
) -> Dict[str, Any]:
    """Summarize word counts by expected bucket AND auto vs human-review modes.

    Explicitly tracks per-bucket under_detailed_rate on multi_sentence,
    detailed_explanation, and serious_advice — NEVER rewards shortness globally.
    """
    by_bucket: Dict[str, List[int]] = {}
    under_by_bucket: Dict[str, List[int]] = {}
    auto_under = auto_det = 0
    hr_under = hr_det = 0
    known_trunc = 0
    hit_max = 0

    for idx, (sc, resp) in enumerate(zip(scenarios, responses)):
        b = sc.get("expected_length_bucket", "short_banter")
        wc = len(_tokens_lower(resp or ""))
        by_bucket.setdefault(b, []).append(wc)
        if trunc_flags and trunc_flags[idx] is not None:
            known_trunc += 1
            if trunc_flags[idx]:
                hit_max += 1
        if b in ("multi_sentence", "detailed_explanation", "serious_advice"):
            min_w = int((sc.get("checks") or {}).get("min_words_required", BUCKET_MIN_WORDS[b]))
            is_under = 1 if wc < min_w else 0
            under_by_bucket.setdefault(b, []).append(is_under)
            if sc.get("eval_mode") == "auto_scored":
                auto_det += 1
                auto_under += is_under
            else:
                hr_det += 1
                hr_under += is_under

    summary: Dict[str, Any] = {}
    for b, vals in sorted(by_bucket.items()):
        min_ref = BUCKET_MIN_WORDS.get(b, 0)
        u_list = under_by_bucket.get(b)
        summary[b] = {
            "count": len(vals),
            "mean_words": round(sum(vals) / len(vals), 2),
            "median_words": _pct(vals, 0.5),
            "p90_words": _pct(vals, 0.9),
            "min_words": min(vals),
            "max_words": max(vals),
            "below_min_guideline": sum(1 for v in vals if v < min_ref),
            "under_detailed_rate": round(sum(u_list) / len(u_list), 4) if u_list else None,
        }

    total_det = auto_det + hr_det
    total_under = auto_under + hr_under
    return {
        "by_bucket": summary,
        "under_detailed_rate": round(total_under / total_det, 4) if total_det else 0.0,
        "under_detailed_rate_auto_scored": round(auto_under / auto_det, 4) if auto_det else None,
        "under_detailed_rate_human_review": round(hr_under / hr_det, 4) if hr_det else None,
        "detailed_denominator_total": total_det,
        "detailed_denominator_auto_scored": auto_det,
        "detailed_denominator_human_review": hr_det,
        "hit_max_tokens_rate": round(hit_max / known_trunc, 4) if known_trunc else None,
        "eos_stopped_rate": round(1.0 - (hit_max / known_trunc), 4) if known_trunc else None,
        "shortness_rewarded": False,
    }


def _mean_std(vals: Sequence[float]) -> Dict[str, float]:
    if not vals:
        return {"mean": 0.0, "std": 0.0}
    m = sum(vals) / len(vals)
    if len(vals) == 1:
        return {"mean": round(m, 4), "std": 0.0}
    var = sum((v - m) ** 2 for v in vals) / (len(vals) - 1)
    return {"mean": round(m, 4), "std": round(math.sqrt(var), 4)}


def evaluate_model_outputs_single_seed(
    scenarios: Sequence[Dict[str, Any]],
    raw_responses: Sequence[Union[str, Tuple[str, bool]]],
    seed: int,
) -> Dict[str, Any]:
    assert len(scenarios) == len(raw_responses), "Mismatch between scenarios and responses"
    responses: List[str] = []
    trunc_flags: List[Optional[bool]] = []
    for item in raw_responses:
        txt, tr = _unpack_gen(item)
        responses.append(txt)
        trunc_flags.append(tr)

    by_dim: Dict[str, Dict[str, int]] = {}
    auto_passed = auto_total = human_total = malformed_total = 0
    records: List[Dict[str, Any]] = []

    for sc, resp, tr in zip(scenarios, responses, trunc_flags):
        dim = sc["dimension"]
        d = by_dim.setdefault(dim, {"auto_passed": 0, "auto_scored": 0, "human_review": 0, "malformed": 0})
        last_u = next((m["content"] for m in reversed(sc["messages"]) if m["role"] == "user"), "")
        mal = detect_malformed(resp, last_user=last_u)
        if mal:
            malformed_total += 1
            d["malformed"] += 1

        passed, reasons = score_auto_scenario(sc, resp)
        if passed is None:
            human_total += 1
            d["human_review"] += 1
        else:
            auto_total += 1
            d["auto_scored"] += 1
            if passed:
                auto_passed += 1
                d["auto_passed"] += 1

        records.append({
            "id": sc["id"],
            "dimension": dim,
            "language": sc["language"],
            "eval_mode": sc["eval_mode"],
            "expected_length_bucket": sc["expected_length_bucket"],
            "seed": seed,
            "prompt": last_u,
            "response": resp,
            "word_count": len(_tokens_lower(resp or "")),
            "hit_max_tokens": tr,
            "auto_passed": passed,
            "failure_reasons": reasons,
            "malformed_flags": mal,
        })

    return {
        "seed": seed,
        "auto_passed": auto_passed,
        "auto_scored": auto_total,
        "auto_accuracy": round(auto_passed / auto_total, 4) if auto_total else None,
        "unscored_human_review": human_total,
        "malformed_total": malformed_total,
        "by_dimension": dict(sorted(by_dim.items())),
        "diversity": compute_diversity_metrics(responses),
        "length_diagnostics": compute_length_diagnostics(scenarios, responses, trunc_flags=trunc_flags),
        "records": records,
    }


def evaluate_multiseed(
    model_name: str,
    scenarios: Sequence[Dict[str, Any]],
    generate_fn: Callable[[Sequence[Dict[str, Any]], int], Sequence[Union[str, Tuple[str, bool]]]],
    seeds: Sequence[int] = (42, 123, 2026),
    extra_meta: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Run generate_fn(scenarios, seed) for each seed and aggregate mean +/- std."""
    per_seed = []
    for sd in seeds:
        resps = list(generate_fn(scenarios, int(sd)))
        per_seed.append(evaluate_model_outputs_single_seed(scenarios, resps, seed=int(sd)))

    acc_vals = [r["auto_accuracy"] for r in per_seed if r["auto_accuracy"] is not None]
    mal_vals = [float(r["malformed_total"]) for r in per_seed]
    cliche_vals = [float(r["diversity"]["cliche_opening_rate"]) for r in per_seed]
    ndup_vals = [float(r["diversity"]["near_duplicate_pair_rate"]) for r in per_seed]
    under_vals = [float(r["length_diagnostics"]["under_detailed_rate"]) for r in per_seed]
    under_auto_vals = [float(r["length_diagnostics"]["under_detailed_rate_auto_scored"]) for r in per_seed if r["length_diagnostics"]["under_detailed_rate_auto_scored"] is not None]
    trunc_vals = [float(r["length_diagnostics"]["hit_max_tokens_rate"]) for r in per_seed if r["length_diagnostics"]["hit_max_tokens_rate"] is not None]

    # Aggregate per-dimension mean accuracy across seeds
    dim_agg: Dict[str, Any] = {}
    if per_seed:
        for dim in sorted(per_seed[0]["by_dimension"]):
            p_list = [r["by_dimension"][dim]["auto_passed"] for r in per_seed]
            s_val = per_seed[0]["by_dimension"][dim]["auto_scored"]
            h_val = per_seed[0]["by_dimension"][dim]["human_review"]
            m_list = [float(r["by_dimension"][dim]["malformed"]) for r in per_seed]
            dim_agg[dim] = {
                "auto_scored": s_val,
                "human_review": h_val,
                "auto_acc": _mean_std([p / s_val for p in p_list]) if s_val else None,
                "malformed": _mean_std(m_list),
            }

    return {
        "model_name": model_name,
        "seeds": list(seeds),
        "meta": extra_meta or {},
        "total_scenarios": len(scenarios),
        "auto_scored_per_seed": per_seed[0]["auto_scored"] if per_seed else 0,
        "unscored_human_review_per_seed": per_seed[0]["unscored_human_review"] if per_seed else 0,
        "summary": {
            "auto_accuracy": _mean_std(acc_vals),
            "malformed_total": _mean_std(mal_vals),
            "cliche_opening_rate": _mean_std(cliche_vals),
            "near_duplicate_pair_rate": _mean_std(ndup_vals),
            "under_detailed_rate": _mean_std(under_vals),
            "under_detailed_rate_auto_scored": _mean_std(under_auto_vals) if under_auto_vals else None,
            "hit_max_tokens_rate": _mean_std(trunc_vals) if trunc_vals else None,
        },
        "by_dimension_summary": dim_agg,
        "per_seed": [{k: v for k, v in r.items() if k != "records"} for r in per_seed],
        "first_seed_records": per_seed[0]["records"] if per_seed else [],
    }


def export_reports(results: Dict[str, Dict[str, Any]], out_dir: str, distinctness: Optional[Dict[str, Any]] = None) -> Dict[str, str]:
    os.makedirs(out_dir, exist_ok=True)
    json_path = os.path.join(out_dir, "part7_multiseed_eval.json")
    csv_path = os.path.join(out_dir, "part7_multiseed_summary.csv")
    md_path = os.path.join(out_dir, "part7_multiseed_summary.md")
    hr_csv_path = os.path.join(out_dir, "part7_human_review_sheet.csv")

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({"distinctness": distinctness, "models": results}, f, indent=2, ensure_ascii=False)

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "model_name", "seeds", "auto_scored", "unscored_human_review",
            "auto_acc_mean", "auto_acc_std", "malformed_mean", "malformed_std",
            "cliche_open_mean", "near_dup_mean", "under_detailed_mean",
            "under_detailed_auto_mean", "hit_max_tokens_mean",
        ])
        for name, res in results.items():
            s = res["summary"]
            ua = s.get("under_detailed_rate_auto_scored") or {}
            ht = s.get("hit_max_tokens_rate") or {}
            w.writerow([
                name, "|".join(map(str, res["seeds"])),
                res["auto_scored_per_seed"], res["unscored_human_review_per_seed"],
                s["auto_accuracy"]["mean"], s["auto_accuracy"]["std"],
                s["malformed_total"]["mean"], s["malformed_total"]["std"],
                s["cliche_opening_rate"]["mean"], s["near_duplicate_pair_rate"]["mean"],
                s["under_detailed_rate"]["mean"], ua.get("mean"), ht.get("mean"),
            ])

    with open(hr_csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["model_name", "id", "dimension", "language", "expected_length_bucket", "prompt", "response", "word_count"] + HUMAN_RUBRIC_DIMS + ["notes"])
        for name, res in results.items():
            for rec in res.get("first_seed_records", []):
                if rec["eval_mode"] == "human_review":
                    w.writerow([
                        name, rec["id"], rec["dimension"], rec["language"],
                        rec["expected_length_bucket"], rec["prompt"], rec["response"], rec["word_count"],
                    ] + [""] * len(HUMAN_RUBRIC_DIMS) + [""])

    lines = ["# Bhondu AI Part 7 Multi-Seed Evaluation Summary", ""]
    if distinctness:
        lines.append(f"- **All present checkpoints distinct (SHA-256):** `{distinctness['all_present_distinct']}`")
        if distinctness["duplicate_groups"]:
            lines.append(f"- **WARNING duplicate SHA-256 groups:** `{distinctness['duplicate_groups']}`")
        lines.append("")
    lines.append("| Model | Seeds | Auto Acc (mean±std) | Unscored Human-Review | Malformed | Cliché Open | Near-Dup | Under-Detailed | MaxTok Trunc |")
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for name, res in results.items():
        s = res["summary"]
        ht = s.get("hit_max_tokens_rate")
        ht_txt = f"{ht['mean']:.3f}" if ht else "n/a"
        lines.append(
            f"| `{name}` | {res['seeds']} | {s['auto_accuracy']['mean']:.4f} ± {s['auto_accuracy']['std']:.4f} | "
            f"{res['unscored_human_review_per_seed']} | {s['malformed_total']['mean']:.2f} | "
            f"{s['cliche_opening_rate']['mean']:.3f} | {s['near_duplicate_pair_rate']['mean']:.3f} | "
            f"{s['under_detailed_rate']['mean']:.3f} | {ht_txt} |"
        )
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    return {"json": json_path, "csv": csv_path, "md": md_path, "human_review_csv": hr_csv_path}
