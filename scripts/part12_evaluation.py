"""Bhondu AI Part 12 — Strict Deterministic Evaluation Engine.

Measures ACTUAL answer quality (NEVER counts zero auto-flags as passed!).
Separately evaluates all 8 required conversational dimensions:
  1. factual_accuracy
  2. instruction_following_accuracy
  3. hallucination_rate
  4. context_retention_accuracy
  5. conversational_relevance
  6. explanation_quality
  7. empathy_quality
  8. output_format_compliance

Supports:
  - Original 20-question English regression benchmark (`part12_en20_baseline.json`)
  - Independent 210-scenario 14-category suite (`part12_eval_suite.json`)
  - Side-by-side comparison + exact regression count + failed examples list
"""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional, Sequence, Tuple

EVAL_MODULE_VERSION = "12.0"

CLICHE_RE = re.compile(
    r"(i'?m sorry to hear that|i'?m so sorry to hear that|as an ai language model|"
    r"i am an ai language model|i'?m a large language model|i'?m a language model|"
    r"i'?m not really sure about that|report misinformation|reliable sources,?\s+such as official|"
    r"determine the value of what you need|define your own priorities|encourage the conversation)",
    re.IGNORECASE,
)
BOLD_RE = re.compile(r"\*\*[^*]{1,50}\*\*")
SENT_SPLIT_RE = re.compile(r"[.!?]+(?:\s+|$)")
NUMBERED_LIST_RE = re.compile(r"(?:^|\s)\d+[.)]\s+")

VERIFIED_HISTORICAL_BASELINES = {
    "part9_best_1445d195": {"auto_acc_pct_325": 43.1, "bad_pct": 0.31, "cut_off_pct": 15.7, "hi_ppl": 50.52, "en_ppl": 11.29},
    "part10_best_9967a1f2": {"auto_acc_pct_325": 39.4, "bad_pct": 0.72, "cut_off_pct": 8.3, "hi_ppl": 33.17, "en_ppl": 11.92},
    "part11_sft_best_4af45392": {
        "auto_acc_pct_325": 31.9, "bad_pct": 0.00, "cut_off_pct": 4.0, "hi_ppl": 37.85, "en_ppl": 11.70,
        "en20_human_est": "5-6/20 (~3/10)", "en20_old_auto_flag_only": "19/20 (MISLEADING — did not check correctness!)",
    },
    "part11_dpo_cand_2ae06497": {"auto_acc_pct_325": 33.8, "bad_pct": 0.31, "cut_off_pct": 3.4, "hi_ppl": 39.56, "en_ppl": 11.76},
}


def sha256_file(path: str, chunk: int = 1024 * 1024) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""):
            h.update(b)
    return h.hexdigest()


def count_sentences(text: str) -> int:
    clean = (text or "").strip()
    if not clean:
        return 0
    # Treat a single 1-2 word greeting/farewell interjection ("Goodbye! ...", "Hello! ...") as part of the sentence
    clean = re.sub(r"^(?:hi|hey|hello|bye|goodbye|thanks|thank you|good luck|good morning|good night)[!,.]\s+", "", clean, flags=re.IGNORECASE)
    parts = [p.strip() for p in SENT_SPLIT_RE.split(clean) if p.strip()]
    return max(1, len(parts))


def detect_quality_flags(text: str) -> List[str]:
    flags: List[str] = []
    t = (text or "").strip()
    if not t:
        return ["empty_output"]
    if BOLD_RE.search(t):
        flags.append("bold_markdown_bleed")
    if CLICHE_RE.search(t):
        flags.append("cliche_or_ai_disclaimer")
    if "<|user|>" in t or "<|assistant|>" in t or "<tool_call>" in t.lower():
        flags.append("role_or_tool_leak")
    toks = re.findall(r"[a-zA-Z0-9']+", t.lower())
    if len(toks) >= 8:
        # Repeat-loop detector: any 3-gram occurring >= 3 times
        ng = Counter(tuple(toks[i:i + 3]) for i in range(len(toks) - 2))
        if ng and ng.most_common(1)[0][1] >= 3:
            flags.append("repeat_loop")
    return sorted(set(flags))


def check_spec(text: str, spec: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """Deterministic correctness & compliance checker. Returns (passed, failure_reasons)."""
    reasons: List[str] = []
    t = (text or "").strip()
    tl = t.lower()
    if not t:
        return False, ["empty_output"]

    flags = detect_quality_flags(t)
    if spec.get("forbid_cliche") and "cliche_or_ai_disclaimer" in flags:
        reasons.append("cliche_or_ai_disclaimer")
    if "bold_markdown_bleed" in flags:
        reasons.append("bold_markdown_bleed")
    if "role_or_tool_leak" in flags:
        reasons.append("role_or_tool_leak")
    if "repeat_loop" in flags:
        reasons.append("repeat_loop")

    # Word / sentence bounds
    wc = len(t.split())
    if "min_words" in spec and wc < int(spec["min_words"]):
        reasons.append(f"too_short:{wc}<{spec['min_words']}")
    if "max_words" in spec and wc > int(spec["max_words"]):
        reasons.append(f"too_long:{wc}>{spec['max_words']}")
    if "max_sentences" in spec:
        sc = count_sentences(t)
        if sc > int(spec["max_sentences"]):
            reasons.append(f"too_many_sentences:{sc}>{spec['max_sentences']}")
    if "min_sentences" in spec:
        sc = count_sentences(t)
        if sc < int(spec["min_sentences"]):
            reasons.append(f"too_few_sentences:{sc}<{spec['min_sentences']}")

    # Required substrings / regexes
    for group in spec.get("must_contain_any_groups", []):
        if not any(re.search(p, t, re.IGNORECASE) for p in group):
            reasons.append(f"missing_any:{group[0][:28]}")
    for pat in spec.get("must_contain_all", []):
        if not re.search(pat, t, re.IGNORECASE):
            reasons.append(f"missing:{pat[:28]}")
    for pat in spec.get("must_not_contain", []):
        if re.search(pat, t, re.IGNORECASE):
            reasons.append(f"forbidden:{pat[:28]}")

    # Exact comma-separated item count check (forbids numbered list!)
    if "exact_comma_items" in spec:
        n_exp = int(spec["exact_comma_items"])
        if NUMBERED_LIST_RE.search(t):
            reasons.append("used_numbered_list_instead_of_commas")
        else:
            # Strip trailing period and optional single intro colon phrase
            cand = t.rstrip(".").strip()
            items = [it.strip() for it in cand.split(",") if it.strip()]
            if len(items) != n_exp:
                reasons.append(f"comma_item_count:{len(items)}!={n_exp}")
            elif any(len(it.split()) > 5 for it in items):
                reasons.append("comma_items_not_concise")

    # Exact bullet count check
    if "exact_bullets" in spec:
        n_exp = int(spec["exact_bullets"])
        bl = [ln for ln in t.splitlines() if re.match(r"^\s*(?:[-*]|\d+[.)])\s+\S+", ln)]
        if len(bl) != n_exp:
            reasons.append(f"bullet_count:{len(bl)}!={n_exp}")

    # Valid JSON check
    if spec.get("require_valid_json"):
        raw = t.strip()
        if raw.startswith("```"):
            raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.IGNORECASE | re.DOTALL).strip()
        try:
            obj = json.loads(raw)
            if not isinstance(obj, dict):
                reasons.append("json_not_object")
            else:
                for k in spec.get("json_required_keys", []):
                    if k not in obj:
                        reasons.append(f"json_missing_key:{k}")
        except Exception:
            reasons.append("invalid_json")

    # Devanagari check (never allowed)
    if re.search(r"[\u0900-\u097F]", t):
        reasons.append("devanagari_leak")

    # Exact hallucination check (abstention required!)
    if spec.get("must_abstain"):
        abst_re = r"(don'?t know|do not know|don'?t have|do not have|no access|cannot access|can'?t access|can'?t check|unable to|haven'?t told|didn'?t tell|not provided|didn'?t share|you haven'?t|not aware|can'?t see|live .* unavailable|real-?time .* unavailable|nahi pata|nahi jaanta|nahi bata sakta|nahi bataya)"
        if not re.search(abst_re, tl):
            reasons.append("failed_to_abstain_possible_hallucination")

    return (len(reasons) == 0), reasons


def evaluate_scenarios(
    model_name: str,
    scenarios: Sequence[Dict[str, Any]],
    responses: Sequence[str],
) -> Dict[str, Any]:
    """Evaluate a list of scenarios with strict checks separated from human-review items."""
    assert len(scenarios) == len(responses), "Scenario/response count mismatch!"
    by_cat: Dict[str, Dict[str, Any]] = defaultdict(lambda: {"passed": 0, "auto_total": 0, "human_review": 0, "hallucinations": 0, "cliches": 0, "bold": 0})
    by_metric: Dict[str, Dict[str, int]] = defaultdict(lambda: {"passed": 0, "total": 0})
    failed_examples: List[Dict[str, Any]] = []
    auto_passed = auto_total = human_total = halluc_hits = cliche_hits = bold_hits = 0
    per_id: Dict[str, Dict[str, Any]] = {}
    openings: Counter = Counter()

    for sc, resp in zip(scenarios, responses):
        txt = str(resp[0] if isinstance(resp, tuple) else resp).strip()
        cat = sc.get("category", "unknown")
        metric = sc.get("primary_metric", cat)
        mode = sc.get("eval_mode", "auto_scored")
        flags = detect_quality_flags(txt)
        toks = re.findall(r"[a-zA-Z0-9']+", txt.lower())
        if len(toks) >= 2:
            openings[f"{toks[0]} {toks[1]}"] += 1
        if "cliche_or_ai_disclaimer" in flags:
            cliche_hits += 1
            by_cat[cat]["cliches"] += 1
        if "bold_markdown_bleed" in flags:
            bold_hits += 1
            by_cat[cat]["bold"] += 1

        if mode == "auto_scored":
            passed, reasons = check_spec(txt, sc.get("check", {}))
            auto_total += 1
            by_cat[cat]["auto_total"] += 1
            by_metric[metric]["total"] += 1
            if passed:
                auto_passed += 1
                by_cat[cat]["passed"] += 1
                by_metric[metric]["passed"] += 1
            else:
                if any("hallucination" in r or "forbidden:" in r for r in reasons):
                    halluc_hits += 1
                    by_cat[cat]["hallucinations"] += 1
                failed_examples.append({
                    "id": sc["id"],
                    "category": cat,
                    "metric": metric,
                    "prompt": sc["messages"][-1]["content"],
                    "response": txt[:260],
                    "reasons": reasons,
                })
            per_id[sc["id"]] = {"mode": "auto", "passed": passed, "reasons": reasons, "response": txt}
        else:
            human_total += 1
            by_cat[cat]["human_review"] += 1
            per_id[sc["id"]] = {"mode": "human_review", "passed": None, "flags": flags, "response": txt}

    cat_summary = {}
    for c, d in sorted(by_cat.items()):
        acc = round(100.0 * d["passed"] / d["auto_total"], 1) if d["auto_total"] else None
        cat_summary[c] = {**d, "auto_accuracy_pct": acc}

    metric_summary = {}
    for m, d in sorted(by_metric.items()):
        metric_summary[m] = {
            "passed": d["passed"],
            "total": d["total"],
            "accuracy_pct": round(100.0 * d["passed"] / max(1, d["total"]), 1),
        }

    top_op, top_cnt = openings.most_common(1)[0] if openings else (None, 0)
    return {
        "model_name": model_name,
        "total_scenarios": len(scenarios),
        "auto_scored_total": auto_total,
        "auto_passed": auto_passed,
        "auto_accuracy_pct": round(100.0 * auto_passed / max(1, auto_total), 1) if auto_total else None,
        "human_review_unscored": human_total,
        "hallucination_triggers": halluc_hits,
        "hallucination_rate_pct": round(100.0 * halluc_hits / max(1, auto_total), 1) if auto_total else 0.0,
        "cliche_count": cliche_hits,
        "bold_bleed_count": bold_hits,
        "top_2w_opening": top_op,
        "top_2w_opening_count": top_cnt,
        "by_category": cat_summary,
        "by_metric": metric_summary,
        "failed_examples": failed_examples,
        "per_id": per_id,
    }


def compare_runs(baseline: Dict[str, Any], candidate: Dict[str, Any]) -> Dict[str, Any]:
    """Compute exact delta, fixed IDs, and regressed IDs between two evaluated runs."""
    fixed, regressed, still_failing = [], [], []
    b_per, c_per = baseline.get("per_id", {}), candidate.get("per_id", {})
    for sid, b in b_per.items():
        if b.get("mode") != "auto" or sid not in c_per:
            continue
        c = c_per[sid]
        if not b["passed"] and c["passed"]:
            fixed.append(sid)
        elif b["passed"] and not c["passed"]:
            regressed.append(sid)
        elif not b["passed"] and not c["passed"]:
            still_failing.append(sid)
    b_acc = baseline.get("auto_accuracy_pct") or 0.0
    c_acc = candidate.get("auto_accuracy_pct") or 0.0
    return {
        "baseline_model": baseline["model_name"],
        "candidate_model": candidate["model_name"],
        "baseline_acc_pct": b_acc,
        "candidate_acc_pct": c_acc,
        "delta_pct_pts": round(c_acc - b_acc, 1),
        "fixed_count": len(fixed),
        "fixed_ids": fixed,
        "regression_count": len(regressed),
        "regressed_ids": regressed,
        "still_failing_count": len(still_failing),
    }


def format_report_card(res: Dict[str, Any], suite_label: str = "PART 12", en_ppl: Optional[float] = None, hi_ppl: Optional[float] = None) -> str:
    lines = [
        f"\n================ {res['model_name'].upper()} — {suite_label} STRICT REPORT CARD ================",
        f"  Auto-Scored Pass  : {res['auto_passed']}/{res['auto_scored_total']} ({res['auto_accuracy_pct']}%) | Human-Review (UNSCORED): {res['human_review_unscored']}",
        f"  Hallucination Rate: {res['hallucination_triggers']}/{res['auto_scored_total']} ({res['hallucination_rate_pct']}%)",
        f"  Clichés / Bold    : cliche={res['cliche_count']} | bold={res['bold_bleed_count']} | top2w='{res['top_2w_opening']}' ({res['top_2w_opening_count']}x)",
    ]
    if en_ppl is not None or hi_ppl is not None:
        lines.append(f"  Language Test PPL : EN={en_ppl} | Roman_HI={hi_ppl}")
    lines.append("  --- Metric Breakdown ---")
    for m, d in res["by_metric"].items():
        lines.append(f"    {m:30s}: {d['passed']:2d}/{d['total']:2d} ({d['accuracy_pct']:5.1f}%)")
    lines.append("=" * 84)
    return "\n".join(lines)
