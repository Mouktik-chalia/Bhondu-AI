"""Part 8 Evaluation Engine — wraps Part 7's proven multi-seed scoring engine
with Part 8's 7-dimension human rubric (naturalness, relevance, completeness,
contextual_fit, factual_correctness, originality, appropriate_tone),
code-switching/script checks, ambiguous clarification checks, and plain-language
report card formatting."""

from __future__ import annotations

import os
import sys
from typing import Any, Dict, List, Sequence, Tuple, Union

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import part7_evaluation as p7e

EVAL_MODULE_VERSION = "8.0"
SUPPORTS_TUPLE_GEN = True
PART8_HUMAN_RUBRIC = [
    "naturalness",
    "relevance",
    "completeness",
    "contextual_fit",
    "factual_correctness",
    "originality",
    "appropriate_tone",
]

# Re-export core utilities for clean Part 8 imports
sha256_file = p7e.sha256_file
verify_checkpoint_distinctness = p7e.verify_checkpoint_distinctness
detect_malformed = p7e.detect_malformed
score_auto_scenario = p7e.score_auto_scenario
compute_diversity_metrics = p7e.compute_diversity_metrics
compute_length_diagnostics = p7e.compute_length_diagnostics
evaluate_model_outputs_single_seed = p7e.evaluate_model_outputs_single_seed
evaluate_multiseed = p7e.evaluate_multiseed
export_reports = p7e.export_reports


def format_report_card(res: Dict[str, Any], sha_prefix: str = "?", fac_loss: Any = None, conv_loss: Any = None) -> str:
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
    ua = s.get("under_detailed_rate_auto_scored")
    ht = s.get("hit_max_tokens_rate")
    lines = [
        f"\n================ {res['model_name'].upper()} REPORT CARD (sha256={sha_prefix}...) ================",
        f"  Objective Score   : {acc_pct:.1f}% (+/- {acc_std:.1f}%)  -> ~{n_pass:.0f} / {n_sc} sahi",
        f"  Human-Review Qs   : {n_hr} sawal (unscored — judge manually via inline printout / CSV)",
        f"  Bad Outputs       : ~{mal:.1f} / {res['total_scenarios']} kharab  (empty, echo, Devanagari, <tool_call>, special tok)",
        f"  Boring Openings   : {cli:.1f}%  |  Copy-Paste Replies: {ndup:.1f}%",
        f"  Too Short (Detail): {und:.1f}%" + (f" (auto-only: {ua['mean']*100:.1f}%)" if ua else ""),
        f"  Cut Off at Limit  : " + (f"{ht['mean']*100:.1f}%" if ht else "n/a"),
        f"  Hinglish Test PPL : factual={fac_loss['ppl'] if fac_loss else None} | conv={conv_loss['ppl'] if conv_loss else None}  (<30 fluent, >100 unfamiliar)",
        "=" * 78,
    ]
    return "\n".join(lines)
