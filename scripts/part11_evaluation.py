"""Bhondu AI Part 11 Evaluation Engine.

Adds the exact failure-mode detectors caught in executed Part 10
(`bhondu-ai-v1-part-9_(3).ipynb`):
- `bold_markdown_bleed` (**Check kar...**, **Determine the value...**, **Define...**)
- `misinfo_lecture_bleed` ("Report misinformation" lock loop!)
- `fact_mars_miss` (checks Red Planet = Mars, NOT "hot star / Moon"!)
- Decoding-sweep scorer (picks cleanest temp x rep_pen x ngram on Hinglish + EN probes!)
"""

from __future__ import annotations

import os
import re
import sys
from collections import Counter
from typing import Any, Dict, List, Optional, Sequence

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import part10_evaluation as p10e

EVAL_MODULE_VERSION = "11.0"
SUPPORTS_TUPLE_GEN = True
RECOMMENDED_SEEDS = [42, 123, 2026]

VERIFIED_BASELINES = {
    "part8_best": {"auto_acc_pct": 40.0, "bad_rate_pct": 1.62, "cut_off_pct": 7.5, "hinglish_ppl": 120.23, "english_ppl": 15.91},
    "part9_best_1445d195": {"auto_acc_pct": 43.1, "bad_rate_pct": 0.31, "cut_off_pct": 15.7, "hinglish_ppl": 50.52, "english_ppl": 11.29},
    "part10_best_9967a1f2": {"auto_acc_pct": 39.4, "bad_rate_pct": 0.72, "cut_off_pct": 8.3, "hinglish_ppl": 33.17, "english_ppl": 11.92},
    "part10_latest_2accbd7a": {"auto_acc_pct": 43.8, "bad_rate_pct": 0.92, "cut_off_pct": 10.2, "hinglish_ppl": 32.73, "english_ppl": 12.01},
}

sha256_file = p10e.sha256_file
detect_malformed = p10e.detect_malformed
score_auto_scenario = p10e.score_auto_scenario
evaluate_multiseed = p10e.evaluate_multiseed

MISINFO_BLEED_RE = re.compile(r"(report misinformation|reliable sources,?\s+such as official|determine the value of what you need|define your own priorities|encourage the conversation)", re.IGNORECASE)
BOLD_BLEED_RE = re.compile(r"\*\*[^*]{2,40}\*\*")


def detect_part11_issues(response: str, language: str = "roman_hinglish", last_user: str = "") -> List[str]:
    issues = list(p10e.detect_hinglish_word_salad(response, language, last_user))
    txt = (response or "").strip()
    if not txt:
        return issues
    if BOLD_BLEED_RE.search(txt):
        issues.append("bold_markdown_bleed")
    if MISINFO_BLEED_RE.search(txt):
        issues.append("misinfo_lecture_bleed")
    lu = (last_user or "").lower()
    if "red planet" in lu and "mars" not in txt.lower():
        issues.append("fact_mars_miss")
    if "india" in lu and "capital" in lu and "delhi" not in txt.lower():
        issues.append("fact_delhi_miss")
    return sorted(set(issues))


def score_reply_quality_heuristic(response: str, language: str, last_user: str) -> float:
    """Quick score (higher = cleaner, max ~10) used ONLY to rank decoding-sweep configs."""
    txt = (response or "").strip()
    if not txt:
        return 0.0
    score = 10.0
    iss = detect_part11_issues(txt, language, last_user)
    score -= 2.5 * len(iss)
    wc = len(txt.split())
    if wc < 4:
        score -= 2.0
    elif wc > 120:
        score -= 1.0
    return max(0.0, score)


def evaluate_suite_part11(scenarios: Sequence[Dict[str, Any]], responses: Sequence[Any]) -> Dict[str, Any]:
    checked = flagged = bold_hits = misinfo_hits = 0
    breakdown: Counter = Counter()
    openings: Counter = Counter()
    for sc, out in zip(scenarios, responses):
        checked += 1
        txt = str(out[0] if isinstance(out, tuple) else out).strip()
        toks = re.findall(r"[a-zA-Z0-9'-]+", txt.lower())
        if len(toks) >= 2:
            openings[f"{toks[0]} {toks[1]}"] += 1
        last_u = next((m["content"] for m in reversed(sc["messages"]) if m["role"] == "user"), "")
        iss = detect_part11_issues(txt, sc.get("language", "en"), last_u)
        if "bold_markdown_bleed" in iss:
            bold_hits += 1
        if "misinfo_lecture_bleed" in iss:
            misinfo_hits += 1
        if iss:
            flagged += 1
            for k in iss:
                breakdown[k.split(":")[0]] += 1
    top_op, top_cnt = openings.most_common(1)[0] if openings else (None, 0)
    return {
        "total_checked": checked,
        "flagged_count": flagged,
        "flagged_rate": round(flagged / max(1, checked), 4),
        "bold_markdown_bleed_count": bold_hits,
        "misinfo_lecture_bleed_count": misinfo_hits,
        "top_2w_opening": top_op,
        "top_2w_opening_count": top_cnt,
        "flag_breakdown": dict(breakdown),
    }


def format_part11_report_card(
    res: Dict[str, Any],
    sha_prefix: str = "?",
    hinglish_loss: Optional[Dict[str, Any]] = None,
    english_loss: Optional[Dict[str, Any]] = None,
    p11_stats: Optional[Dict[str, Any]] = None,
    decoding_cfg: Optional[Dict[str, Any]] = None,
) -> str:
    s = res["summary"]
    p9 = VERIFIED_BASELINES["part9_best_1445d195"]
    p10 = VERIFIED_BASELINES["part10_best_9967a1f2"]
    acc_pct = s["auto_accuracy"]["mean"] * 100.0
    acc_std = s["auto_accuracy"]["std"] * 100.0
    n_sc = res["auto_scored_per_seed"]
    mal = s["malformed_total"]["mean"]
    mal_pct = 100.0 * mal / max(1, res["total_scenarios"])
    und = s["under_detailed_rate"]["mean"] * 100.0
    ht = s.get("hit_max_tokens_rate")
    cut_pct = (ht["mean"] * 100.0) if ht else 0.0
    hi_ppl = hinglish_loss["ppl"] if isinstance(hinglish_loss, dict) else None
    en_ppl = english_loss["ppl"] if isinstance(english_loss, dict) else None
    lines = [
        f"\n================ {res['model_name'].upper()} PART 11 REPORT CARD (sha256={sha_prefix}...) ================",
        f"  Objective Score   : {acc_pct:.1f}% (+/- {acc_std:.1f}%) (vs P9 {p9['auto_acc_pct']}%, P10b {p10['auto_acc_pct']}%)",
        f"  Human-Review Qs   : {res['unscored_human_review_per_seed']} (UNSCORED — check Blind-25 side-by-side!)",
        f"  Bad Outputs       : ~{mal:.1f}/{res['total_scenarios']} ({mal_pct:.2f}% vs P9 0.31%, P10b 0.72%)",
        f"  Too Short / CutOff: under_detailed={und:.1f}% | cut_off={cut_pct:.1f}% (vs P10b 8.3%, P9 15.7%)",
        f"  Hinglish Test PPL : {hi_ppl} (P10=32.73, P9=50.52, P8=120.23)",
        f"  English Test PPL  : {en_ppl} (P10=11.92, P9=11.29, P8=15.91)",
    ]
    if p11_stats:
        lines.append(
            f"  P11 Bleed Checks  : bold={p11_stats['bold_markdown_bleed_count']} | misinfo={p11_stats['misinfo_lecture_bleed_count']} | "
            f"total_flagged={p11_stats['flagged_count']}/{p11_stats['total_checked']} | top2w='{p11_stats['top_2w_opening']}' ({p11_stats['top_2w_opening_count']}x)"
        )
    if decoding_cfg:
        lines.append(f"  Best Decoding Used: {decoding_cfg}")
    lines.append("=" * 90)
    return "\n".join(lines)
