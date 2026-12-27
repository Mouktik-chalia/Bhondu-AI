"""Bhondu AI Part 10 Evaluation Engine.

Upgrades Part 9 evaluation specifically fixing the blind spots caught in
`bhondu-ai-v1-part-9_(1).ipynb`:
1. Real Roman Hinglish word-salad / boilerplate detector (catches phrases like
   "hone ke liye hain", "aur pe ka", "Translation: ...", repeated "short-term"
   loops that Part 9's 1.2% metric missed!).
2. Fair comparison tracker directly against BOTH verified baselines:
   - Part 8 (`part8_best`: 40.0% / 140, bad=1.62%, HI PPL=120.23, EN PPL=15.91)
   - Part 9 (`part9_best` 1445d19530ef: 43.1% / 160, bad=0.31%, HI PPL=50.52, EN PPL=11.29, cut_off=15.7%)
3. Exact 6-decimal loss + 2-decimal PPL reporting to prevent false tie readings.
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

import part9_evaluation as p9e

EVAL_MODULE_VERSION = "10.0"
SUPPORTS_TUPLE_GEN = True
RECOMMENDED_SEEDS = [42, 123, 2026]

VERIFIED_BASELINES = {
    "part8_best": {
        "auto_acc_pct": 40.0,
        "bad_rate_pct": 1.62,
        "cut_off_pct": 7.5,
        "hinglish_ppl": 120.23,
        "english_ppl": 15.91,
    },
    "part9_best_1445d19530ef": {
        "auto_acc_pct": 43.1,
        "bad_rate_pct": 0.31,
        "cut_off_pct": 15.7,
        "hinglish_ppl": 50.52,
        "english_ppl": 11.29,
        "note": "Broken Hinglish live demo (e.g. 'Short-term hone ke liye hain'); Stage 4 skipped.",
    },
}

# Re-export core utilities
sha256_file = p9e.sha256_file
verify_checkpoint_distinctness = p9e.verify_checkpoint_distinctness
detect_malformed = p9e.detect_malformed
score_auto_scenario = p9e.score_auto_scenario
evaluate_multiseed = p9e.evaluate_multiseed

# Real boilerplate/word-salad patterns observed in Part 9 executed output
BOILERPLATE_SALAD_RE = re.compile(
    r"(?:hone ke liye hain|aur pe ka|kar, aur (?:rehta|ho|bhonde|sirf)|^translation:\s|"
    r"short-term hone|long-term seating|single-paste|daily chhi|kaadh, ya kahi)",
    re.IGNORECASE,
)
HINGLISH_STOP = {"aur", "hai", "hain", "ke", "ki", "ka", "ko", "mein", "pe", "se", "toh", "ya", "bhi", "liye", "kar", "ho", "raha", "rahi", "tha", "thi"}


def detect_hinglish_word_salad(response: str, language: str = "roman_hinglish", last_user: str = "") -> List[str]:
    """Combines Part 9 coherence checks with real Part 9 failure-mode salad detection."""
    issues = list(p9e.detect_hinglish_coherence_issues(response, language, last_user))
    txt = (response or "").strip()
    if not txt:
        return issues
    if BOILERPLATE_SALAD_RE.search(txt):
        issues.append("part9_boilerplate_salad")
    low = txt.lower()
    if re.search(r"\b(ram|ssd)\b", low) and not re.search(r"\b(ram|ssd|laptop|computer|memory|storage|pc)\b", (last_user or "").lower()):
        issues.append("off_topic_topic_bleed")
    words = re.findall(r"[a-zA-Z']+", low)
    if len(words) >= 6:
        stop_ratio = sum(1 for w in words if w in HINGLISH_STOP) / len(words)
        if stop_ratio >= 0.60:
            issues.append("excess_function_word_soup")
        # 2+ consecutive Hinglish particles without a noun/verb anchor
        if re.search(r"\b(?:aur|pe|ka|ki|ke|ko|ya)\s+(?:aur|pe|ka|ki|ke|ko|ya)\b", low):
            issues.append("broken_particle_chain")
    return sorted(set(issues))


def evaluate_hinglish_salad_suite(scenarios: Sequence[Dict[str, Any]], responses: Sequence[Any]) -> Dict[str, Any]:
    checked = flagged = 0
    breakdown: Counter = Counter()
    openings: Counter = Counter()
    for sc, out in zip(scenarios, responses):
        if sc.get("language") != "roman_hinglish":
            continue
        checked += 1
        txt = str(out[0] if isinstance(out, tuple) else out).strip()
        toks = re.findall(r"[a-zA-Z0-9'-]+", txt.lower())
        if len(toks) >= 2:
            openings[f"{toks[0]} {toks[1]}"] += 1
        last_u = next((m["content"] for m in reversed(sc["messages"]) if m["role"] == "user"), "")
        iss = detect_hinglish_word_salad(txt, "roman_hinglish", last_u)
        if iss:
            flagged += 1
            for k in iss:
                breakdown[k.split(":")[0]] += 1
    top_op, top_cnt = openings.most_common(1)[0] if openings else (None, 0)
    return {
        "hinglish_checked": checked,
        "hinglish_flagged_count": flagged,
        "hinglish_flagged_rate": round(flagged / max(1, checked), 4),
        "top_2w_opening": top_op,
        "top_2w_opening_count": top_cnt,
        "flag_breakdown": dict(breakdown),
    }


def format_part10_report_card(
    res: Dict[str, Any],
    sha_prefix: str = "?",
    hinglish_loss: Optional[Dict[str, Any]] = None,
    english_loss: Optional[Dict[str, Any]] = None,
    salad_stats: Optional[Dict[str, Any]] = None,
) -> str:
    s = res["summary"]
    p9 = VERIFIED_BASELINES["part9_best_1445d19530ef"]
    acc_pct = s["auto_accuracy"]["mean"] * 100.0
    acc_std = s["auto_accuracy"]["std"] * 100.0
    n_sc = res["auto_scored_per_seed"]
    n_pass = s["auto_accuracy"]["mean"] * n_sc
    mal = s["malformed_total"]["mean"]
    mal_pct = 100.0 * mal / max(1, res["total_scenarios"])
    und = s["under_detailed_rate"]["mean"] * 100.0
    ht = s.get("hit_max_tokens_rate")
    cut_pct = (ht["mean"] * 100.0) if ht else 0.0
    hi_ppl = hinglish_loss["ppl"] if isinstance(hinglish_loss, dict) else None
    en_ppl = english_loss["ppl"] if isinstance(english_loss, dict) else None
    hi_l = hinglish_loss["loss"] if isinstance(hinglish_loss, dict) else None
    en_l = english_loss["loss"] if isinstance(english_loss, dict) else None
    lines = [
        f"\n================ {res['model_name'].upper()} PART 10 REPORT CARD (sha256={sha_prefix}...) ================",
        f"  Objective Score   : {acc_pct:.1f}% (+/- {acc_std:.1f}%) -> ~{n_pass:.0f}/{n_sc} (vs P9 43.1%: {acc_pct - p9['auto_acc_pct']:+.1f} pp)",
        f"  Human-Review Qs   : {res['unscored_human_review_per_seed']} (UNSCORED — read 12-turn demo & inline replies!)",
        f"  Bad Outputs       : ~{mal:.1f}/{res['total_scenarios']} ({mal_pct:.2f}% vs P9 0.31%)",
        f"  Too Short / CutOff: under_detailed={und:.1f}% | cut_off={cut_pct:.1f}% (vs P9 15.7%)",
        f"  Hinglish Test     : loss={hi_l} | PPL={hi_ppl} (P9=50.52, P8=120.23)",
        f"  English Test      : loss={en_l} | PPL={en_ppl} (P9=11.29, P8=15.91)",
    ]
    if salad_stats:
        lines.append(
            f"  HI Word-Salad Flag: {salad_stats['hinglish_flagged_count']}/{salad_stats['hinglish_checked']} "
            f"({salad_stats['hinglish_flagged_rate']*100:.1f}%) | top2w='{salad_stats['top_2w_opening']}' ({salad_stats['top_2w_opening_count']}x) {salad_stats['flag_breakdown']}"
        )
    lines.append("=" * 90)
    return "\n".join(lines)
