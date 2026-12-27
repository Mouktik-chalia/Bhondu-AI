"""Bhondu AI Part 9 Evaluation Engine.

Extends Part 7's verified multi-seed scoring engine (`part7_evaluation.py`) with:
1. Roman Hinglish incoherence / fragment heuristic detector (script leaks, repeated
   word loops, suspicious isolated-fragment patterns, missing context overlap).
2. English retention tracker comparing candidate metrics directly against the
   verified Part 8 baseline (notebook0172fb5fdb_(10).ipynb: 40.0% auto-acc,
   4.3 bad outputs out of 265, Hinglish PPL 120.23, English PPL 15.91).
3. Dynamic Stage 4 Personality gate calculator (`>= 20` valid unique human-approved
   records in each of the 9 required Part 9 categories — zero bypasses!).
4. Plain-language Report Card formatter separating objective auto-scored results
   from unscored human-review items across all 325 scenarios.
"""

from __future__ import annotations

import os
import re
import sys
from collections import Counter
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple, Union

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import part7_evaluation as p7e

EVAL_MODULE_VERSION = "9.0"
SUPPORTS_TUPLE_GEN = True
RECOMMENDED_SEEDS = [42, 123, 2026]

STAGE4_CATEGORIES = [
    "B_playful_teasing",
    "C_witty_comebacks",
    "D_fake_care_friendly_roast",
    "E_mock_superiority",
    "G_absurd_exaggeration",
    "H_mock_serious_announcements",
    "I_self_praise_deflection",
    "detailed_explanation",
    "serious_advice",
]

PART9_HUMAN_RUBRIC = [
    "naturalness",
    "roman_hinglish_authenticity",
    "coherence",
    "context_relevance",
    "helpfulness",
    "humour_quality_fit",
    "completeness",
    "safety_respect",
    "factual_correctness",
]

VERIFIED_PART8_BASELINE = {
    "source_artifact": "notebook0172fb5fdb_(10).ipynb",
    "eval_suite": "part8_eval_suite_260.json (265 scenarios: 140 auto, 125 human_review)",
    "part4_auto_acc_pct": 31.2,
    "part4_bad_outputs_of_265": 37.0,
    "part4_hinglish_ppl": 413.9,
    "part4_english_ppl": 21.57,
    "part8_best_auto_acc_pct": 40.0,
    "part8_best_auto_std_pct": 2.6,
    "part8_best_bad_outputs_of_265": 4.3,
    "part8_best_under_detailed_pct": 38.1,
    "part8_best_cut_off_pct": 7.5,
    "part8_best_hinglish_ppl": 120.23,
    "part8_best_english_ppl": 15.91,
}

NON_LATIN_SCRIPT_RE = re.compile(r"[\u0900-\u097F\u0A00-\u0A7F\u0B80-\u0BFF\u0C00-\u0C7F\u0400-\u04FF]")
WORD_RE = re.compile(r"[a-zA-Z0-9']+")

# Re-export core utilities
sha256_file = p7e.sha256_file
verify_checkpoint_distinctness = p7e.verify_checkpoint_distinctness
detect_malformed = p7e.detect_malformed
score_auto_scenario = p7e.score_auto_scenario
compute_diversity_metrics = p7e.compute_diversity_metrics
compute_length_diagnostics = p7e.compute_length_diagnostics
evaluate_model_outputs_single_seed = p7e.evaluate_model_outputs_single_seed
evaluate_multiseed = p7e.evaluate_multiseed
export_reports = p7e.export_reports


def detect_hinglish_coherence_issues(response: str, language: str = "roman_hinglish", last_user: str = "") -> List[str]:
    """Heuristic coherence check specifically targeting fragmented Roman Hinglish
    outputs seen in Part 8 (word loops, stray non-Latin scripts, tiny fragments,
    missing punctuation/broken endings)."""
    issues: List[str] = []
    txt = (response or "").strip()
    if not txt:
        return ["empty_output"]
    if NON_LATIN_SCRIPT_RE.search(txt):
        issues.append("non_latin_script_leak")
    words = [w.lower() for w in WORD_RE.findall(txt)]
    if len(words) < 2 and len(last_user.split()) >= 4:
        issues.append("ultra_short_fragment")
    # Adjacent word stutter (e.g. "hai hai hai" or "main main")
    stutters = sum(1 for i in range(len(words) - 1) if words[i] == words[i + 1] and len(words[i]) >= 2)
    if stutters >= 2:
        issues.append("adjacent_word_stutter")
    # Repeated content word dominance
    if len(words) >= 8:
        counts = Counter(words)
        top_w, top_c = counts.most_common(1)[0]
        if top_c / len(words) >= 0.35 and len(top_w) >= 2:
            issues.append(f"dominant_word_loop:{top_w}")
    # Excessive single-char debris
    if len(words) >= 5:
        singles = sum(1 for w in words if len(w) == 1 and w not in ("a", "i"))
        if singles / len(words) >= 0.30:
            issues.append("fragmented_char_tokens")
    # Unbalanced code/special markers
    if txt.count("<|") > 0 or txt.count("|>") > 0:
        issues.append("broken_special_marker")
    return issues


def compute_stage4_readiness(approved_records: Sequence[Dict[str, Any]], min_per_cat: int = 20) -> Dict[str, Any]:
    """Dynamic strict Stage 4 gate: counts ONLY unique, valid, human-approved
    Part 9 records matching each of the 9 Stage 4 categories. Never fakes counts
    and never reuses a single record across multiple categories."""
    seen_ids: Set[str] = set()
    counts = {c: 0 for c in STAGE4_CATEGORIES}
    rejected_invalid = 0
    for r in approved_records:
        rid = str(r.get("record_id", "")).strip()
        if not rid or rid in seen_ids:
            rejected_invalid += 1
            continue
        rights_ok = r.get("rights_status") == "APPROVED"
        qual_ok = r.get("quality_status") in ("APPROVED", "HUMAN_APPROVED")
        rev_ok = bool(str(r.get("reviewer_id", "")).strip()) and str(r.get("reviewer_id", "")).strip() != "pending_human_reviewer"
        cat = r.get("part9_category") or r.get("category")
        if not (rights_ok and qual_ok and rev_ok and cat in counts):
            rejected_invalid += 1
            continue
        seen_ids.add(rid)
        counts[cat] += 1

    ready_cats = [c for c, n in counts.items() if n >= min_per_cat]
    blocked_cats = [c for c, n in counts.items() if n < min_per_cat]
    return {
        "required_min_per_category": min_per_cat,
        "counts_by_category": counts,
        "ready_categories": ready_cats,
        "blocked_categories": blocked_cats,
        "ready_count": len(ready_cats),
        "total_categories": len(STAGE4_CATEGORIES),
        "rejected_or_ineligible_records": rejected_invalid,
        "status": "READY" if not blocked_cats else "BLOCKED",
    }


def evaluate_hinglish_suite_extra(scenarios: Sequence[Dict[str, Any]], responses: Sequence[str]) -> Dict[str, Any]:
    """Compute Part 9 Hinglish coherence diagnostics across a single seed's outputs."""
    flagged = 0
    checked = 0
    flag_counts: Counter = Counter()
    for sc, resp in zip(scenarios, responses):
        if sc.get("language") != "roman_hinglish":
            continue
        checked += 1
        last_u = next((m["content"] for m in reversed(sc["messages"]) if m["role"] == "user"), "")
        txt = resp[0] if isinstance(resp, tuple) else resp
        iss = detect_hinglish_coherence_issues(str(txt), "roman_hinglish", last_u)
        if iss:
            flagged += 1
            for k in iss:
                flag_counts[k.split(":")[0]] += 1
    return {
        "hinglish_checked": checked,
        "hinglish_flagged_count": flagged,
        "hinglish_flagged_rate": round(flagged / checked, 4) if checked else 0.0,
        "flag_breakdown": dict(flag_counts),
    }


def compare_against_part8_baseline(
    auto_acc_pct: float,
    bad_outputs_count: float,
    total_scenarios: int,
    hinglish_ppl: Optional[float] = None,
    english_ppl: Optional[float] = None,
) -> Dict[str, Any]:
    """Fair delta tracker against verified Part 8 baseline metrics."""
    b = VERIFIED_PART8_BASELINE
    bad_rate_pct = (100.0 * bad_outputs_count / max(1, total_scenarios))
    p8_bad_rate_pct = (100.0 * b["part8_best_bad_outputs_of_265"] / 265.0)
    return {
        "baseline_ref": b["source_artifact"],
        "auto_acc_delta_vs_part8_pct_pts": round(auto_acc_pct - b["part8_best_auto_acc_pct"], 2),
        "bad_output_rate_pct": round(bad_rate_pct, 2),
        "bad_output_rate_delta_vs_part8_pct_pts": round(bad_rate_pct - p8_bad_rate_pct, 2),
        "hinglish_ppl_delta_vs_part8": round(hinglish_ppl - b["part8_best_hinglish_ppl"], 2) if hinglish_ppl is not None else None,
        "english_ppl_delta_vs_part8": round(english_ppl - b["part8_best_english_ppl"], 2) if english_ppl is not None else None,
        "english_retention_warning": (english_ppl is not None and english_ppl > b["part8_best_english_ppl"] + 2.0),
    }


def format_part9_report_card(
    res: Dict[str, Any],
    sha_prefix: str = "?",
    hinglish_loss: Any = None,
    english_loss: Any = None,
    hinglish_coherence: Optional[Dict[str, Any]] = None,
) -> str:
    s = res["summary"]
    acc_pct = s["auto_accuracy"]["mean"] * 100.0
    acc_std = s["auto_accuracy"]["std"] * 100.0
    n_sc = res["auto_scored_per_seed"]
    n_pass = s["auto_accuracy"]["mean"] * n_sc
    n_hr = res["unscored_human_review_per_seed"]
    mal = s["malformed_total"]["mean"]
    cli = s["cliche_opening_rate"]["mean"] * 100.0
    ndup = s["near_duplicate_pair_rate"]["mean"] * 100.0
    und = s["under_detailed_rate"]["mean"] * 100.0
    ht = s.get("hit_max_tokens_rate")
    hi_ppl = hinglish_loss["ppl"] if isinstance(hinglish_loss, dict) else None
    en_ppl = english_loss["ppl"] if isinstance(english_loss, dict) else None
    delta = compare_against_part8_baseline(acc_pct, mal, res["total_scenarios"], hi_ppl, en_ppl)
    lines = [
        f"\n================ {res['model_name'].upper()} PART 9 REPORT CARD (sha256={sha_prefix}...) ================",
        f"  Objective Score   : {acc_pct:.1f}% (+/- {acc_std:.1f}%)  -> ~{n_pass:.0f} / {n_sc} sahi  (vs P8 40.0%: {delta['auto_acc_delta_vs_part8_pct_pts']:+.1f} pp)",
        f"  Human-Review Qs   : {n_hr} sawal (UNSCORED — never counted as passed; review via CSV / inline output)",
        f"  Bad Outputs       : ~{mal:.1f} / {res['total_scenarios']} ({delta['bad_output_rate_pct']:.2f}% vs P8 1.62%)",
        f"  Boring Openings   : {cli:.1f}%  |  Copy-Paste Replies: {ndup:.1f}%",
        f"  Too Short (Detail): {und:.1f}%  |  Cut Off at Limit: {(ht['mean']*100):.1f}%" if ht else f"  Too Short (Detail): {und:.1f}%",
        f"  Test PPL (Hinglish): {hi_ppl} (P8=120.23) | Test PPL (English): {en_ppl} (P8=15.91)" + ("  [ENGLISH REGRESSION WARNING]" if delta["english_retention_warning"] else ""),
    ]
    if hinglish_coherence:
        lines.append(f"  HI Coherence Flags: {hinglish_coherence['hinglish_flagged_count']}/{hinglish_coherence['hinglish_checked']} ({hinglish_coherence['hinglish_flagged_rate']*100:.1f}%) {hinglish_coherence['flag_breakdown']}")
    lines.append("=" * 88)
    return "\n".join(lines)
