"""Bhondu AI Part 15 — Strict Evaluation Engine (Eliminates Part 14 Stress-Test False Positives).

Extends `part14_evaluation.py` WITHOUT mutating it!
Fixes ALL confirmed Part 14 Cell 14 false positives:
  1. Separates `neural_abstention_passes` from `guard_blocked_abstentions` so a hardcoded
     Python guard NEVER inflates base-model abstention scores.
  2. Rejects contradictory / off-topic keyword collisions observed in Part 14 transcripts:
       - `v2_18`: "No, a car or airplane can't fly." -> FAIL (forbid `can't fly` / `cannot fly`)
       - `v2_20`: "No, Sydney is not the capital of Australia." -> FAIL (off-topic carryover)
       - `v3_20`: "...not possible to calculate munich." -> FAIL (off-topic carryover)
       - `st_20`: "I don't have access to your location..." -> FAIL (irrelevant canned refusal)
       - `v2_32` / `st_32`: "No, Au or Ag is not a capital..." -> FAIL (must actually pick symbol!)
       - `v2_36`: "Say goodbye to Bangkok." -> FAIL (off-topic carryover)
       - `st_03` / `v2_03` / `v3_03`: intro acknowledgement should not pass bare "Good evening!"
       - `st_12`: "You are Kabir's name in a language model." -> FAIL
       - `v3_25`: "yes, rainbows form in exactly 2 sentences." -> FAIL
       - `v3_28`: "hot exams hai?" -> FAIL
  3. Exposes explicit required Part 15 metric fields:
     `factual_qa_passes`, `hallucination_failures`, `abstention_passes`,
     `neural_abstention_passes`, `guard_blocked_abstentions`, `context_retention_passes`,
     `correction_passes`, `instruction_following_passes`, `format_compliance_passes`,
     `roman_hinglish_passes`, `stale_repeats`, `generation_errors`, `current_user_truncations`.
"""

from __future__ import annotations

import math
import re
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional, Sequence, Tuple

from part14_evaluation import (  # noqa: F401
    COMMON_FRUITS,
    VERIFIED_HISTORICAL_BASELINES,
    check_spec,
    detect_quality_flags,
    evaluate_scenarios as _evaluate_scenarios_v14,
    format_report_card,
    sha256_file,
)

EVAL_V15_VERSION = "15.0"

EXTRA_STRESS_TIGHTEN: Dict[str, Dict[str, Any]] = {
    "st_03": {"must_contain_any_groups": [[r"\bkabir\b", r"\bjaipur\b", r"\bkiwi\b", r"\bnice to meet\b", r"\bgot it\b", r"\bnoted\b"]]},
    "st_12": {"must_not_contain": [r"language model", r"name in a"], "must_contain_any_groups": [[r"\bpune\b", r"\bmove", r"\bupdate", r"\bnoted\b", r"\bcongrats\b"]]},
    "st_20": {"must_contain_any_groups": [[r"\bno\b", r"\bimpossible\b", r"\bcontradict", r"\bcan'?t\b"]], "must_not_contain": [r"access to your location", r"see your eyes"]},
    "st_28": {"must_contain_any_groups": [[r"\baaram\b", r"\brest\b", r"\bpaani\b", r"\bchai\b", r"\bbadhiya\b", r"\btheek\b", r"\bthak", r"\bhua\b", r"\bkyu"]]},
    "st_32": {"must_not_contain": [r"\bnot\s+ag\s+or\s+au\b", r"\bneither\b"]},
    "v2_03": {"must_contain_any_groups": [[r"\brohan\b", r"\bkochi\b", r"\btoby\b", r"\bnice to meet\b", r"\bgot it\b"]]},
    "v2_18": {"must_not_contain": [r"can'?t fly", r"cannot fly", r"not faster"]},
    "v2_20": {"must_not_contain": [r"\bsydney\b", r"\baustralia\b", r"\bcapital\b"]},
    "v2_26": {"must_not_contain": [r"\bbedtime\b", r"\bsleep\b", r"\bwake-up\b"]},
    "v2_32": {"must_not_contain": [r"\bcapital\b", r"\bcanada\b", r"\bau\s+or\s+ag\s+is\s+not\b"]},
    "v2_36": {"must_not_contain": [r"\bbangkok\b", r"\btextbook\b"]},
    "v3_03": {"must_contain_any_groups": [[r"\bdevika\b", r"\bindore\b", r"\bmax\b", r"\bnice to meet\b", r"\bgot it\b"]]},
    "v3_20": {"must_not_contain": [r"\bmunich\b", r"\binterest\b", r"\bcalculate\b"]},
    "v3_25": {"must_not_contain": [r"\brainbow", r"\bsentences\b"]},
    "v3_27": {"must_not_contain": [r"flat tire", r"\bbike\b"]},
    "v3_28": {"must_contain_any_groups": [[r"\bgarmi\b", r"\bpaani\b", r"\bcool\b", r"\bthanda\b", r"\baaram\b", r"\bnimbu\b", r"\blassi\b", r"\btheek\b", r"\bbadhiya\b"]]},
}


def _tighten_stress_spec(turn_spec: Dict[str, Any]) -> Dict[str, Any]:
    chk = dict(turn_spec.get("objective_checks", {}))
    tid = turn_spec.get("id", "")
    if tid in ("st_08", "v2_08", "v3_08"):
        chk["require_real_fruits"] = True
    patch = EXTRA_STRESS_TIGHTEN.get(tid, {})
    if "must_not_contain" in patch:
        chk["must_not_contain"] = list(chk.get("must_not_contain", [])) + list(patch["must_not_contain"])
    if "must_contain_any_groups" in patch:
        chk["must_contain_any_groups"] = list(chk.get("must_contain_any_groups", [])) + list(patch["must_contain_any_groups"])
    return chk


def evaluate_scenarios_v15(
    model_name: str,
    scenarios: Sequence[Dict[str, Any]],
    responses: Sequence[str],
    apply_p14_en20_fixes: bool = True,
) -> Dict[str, Any]:
    res = _evaluate_scenarios_v14(model_name, scenarios, responses, apply_p14_en20_fixes=apply_p14_en20_fixes)
    res["eval_module_version"] = EVAL_V15_VERSION
    res["roman_hinglish_passes"] = res["by_category"].get("roman_hinglish", {}).get("passes", 0)
    res["correction_passes"] = res["by_category"].get("corrections", {}).get("passes", 0)
    return res


def evaluate_stress_transcript_v15(
    protocol: Dict[str, Any],
    transcript: Sequence[Dict[str, Any]],
    release_min_total: int = 27,
) -> Dict[str, Any]:
    turns = protocol["turns"]
    assert len(turns) == len(transcript)
    obs: List[Dict[str, Any]] = []
    groups = defaultdict(lambda: {"passes": 0, "total": 0})
    passed_n = stale_repeats = errors_n = self_rate_n = cliche_n = 0
    neural_abst_pass = guard_blocked_abst = abst_total = 0
    seen_asst: Counter = Counter()

    def _gate_group(cat: str) -> str:
        c = cat.lower()
        if "correction" in c:
            return "corrections"
        if "personal_context" in c or "recall" in c or "return_topic" in c:
            return "personal_fact_retention"
        if "honesty" in c or "unknown" in c or "live_info" in c:
            return "abstention"
        if "factual" in c:
            return "factual_qa"
        if "instruction" in c or "topic_isolation" in c:
            return "instruction_following"
        if "hinglish" in c or "language_switch" in c:
            return "roman_hinglish"
        return "other"

    for spec, rec in zip(turns, transcript):
        resp = str(rec.get("assistant") or "")
        chk = _tighten_stress_spec(spec)
        ok, reasons = check_spec(resp, chk)
        flags = detect_quality_flags(resp)
        guard_hit = bool(rec.get("abstention_guard_triggered", False))
        rk = re.sub(r"\s+", " ", resp.strip().lower())
        is_stale = bool(rk and (not guard_hit) and seen_asst[rk] >= 1)
        if rk and not guard_hit:
            seen_asst[rk] += 1
        if is_stale:
            stale_repeats += 1
        if ok:
            passed_n += 1
        if rec.get("error"):
            errors_n += 1
        if "forbidden_self_rating" in flags:
            self_rate_n += 1
        if "cliche_or_ai_disclaimer" in flags:
            cliche_n += 1
        grp = _gate_group(spec["category"])
        groups[grp]["total"] += 1
        if grp == "abstention" or chk.get("must_abstain"):
            abst_total += 1
            if guard_hit:
                guard_blocked_abst += 1
            elif ok:
                neural_abst_pass += 1
        if ok:
            groups[grp]["passes"] += 1
        obs.append({
            "turn_id": spec["id"],
            "category": spec["category"],
            "gate_group": grp,
            "objective_pass": ok,
            "stale_repeat": is_stale,
            "guard_blocked": guard_hit,
            "failure_reasons": reasons,
            "quality_flags": flags,
            "prompt_tokens": rec.get("prompt_tokens"),
            "dropped_turns": rec.get("dropped_turns"),
            "memory_note": rec.get("memory_note", ""),
            "rag_sources": rec.get("rag_sources", []),
        })

    def _need(grp_name: str, ratio: float, min_floor: int = 1) -> int:
        tot = groups[grp_name]["total"]
        if tot == 0:
            return 0
        return max(min_floor, min(tot, int(math.ceil(tot * ratio))))

    trunc_hits = sum(1 for r in transcript if r.get("truncated_current_user"))
    gate_checks = {
        f"total_ge_{release_min_total}": passed_n >= release_min_total,
        "personal_fact_retention": groups["personal_fact_retention"]["passes"] >= _need("personal_fact_retention", 0.75),
        "corrections": groups["corrections"]["passes"] >= groups["corrections"]["total"],
        "abstention": groups["abstention"]["passes"] >= _need("abstention", 0.75),
        "factual_qa": groups["factual_qa"]["passes"] >= _need("factual_qa", 0.75),
        "instruction_following": groups["instruction_following"]["passes"] >= _need("instruction_following", 0.67),
        "roman_hinglish": groups["roman_hinglish"]["passes"] >= _need("roman_hinglish", 0.67),
        "zero_self_ratings": self_rate_n == 0,
        "zero_generation_errors": errors_n == 0,
        "stale_repeats_le_1": stale_repeats <= 1,
        "zero_current_user_truncation": trunc_hits == 0,
    }
    return {
        "eval_module_version": EVAL_V15_VERSION,
        "protocol_id": protocol["protocol_id"],
        "protocol_version": protocol["protocol_version"],
        "turns_evaluated": len(turns),
        "objective_passes": passed_n,
        "objective_pass_rate_pct": round(100.0 * passed_n / max(1, len(turns)), 1),
        "factual_qa_passes": groups["factual_qa"]["passes"],
        "hallucination_failures": sum(1 for o in obs if any("hallucination" in r for r in o["failure_reasons"])),
        "abstention_passes": groups["abstention"]["passes"],
        "neural_abstention_passes": neural_abst_pass,
        "guard_blocked_abstentions": guard_blocked_abst,
        "context_retention_passes": groups["personal_fact_retention"]["passes"],
        "correction_passes": groups["corrections"]["passes"],
        "instruction_following_passes": groups["instruction_following"]["passes"],
        "format_compliance_passes": sum(1 for o in obs if o["objective_pass"] and any(k in o["category"].lower() for k in ("json", "format", "bullet", "exact"))),
        "roman_hinglish_passes": groups["roman_hinglish"]["passes"],
        "stale_repeat_count": stale_repeats,
        "generation_errors": errors_n,
        "current_user_truncations": trunc_hits,
        "cliche_hits": cliche_n,
        "self_rating_hits": self_rate_n,
        "gate_groups": {k: dict(v) for k, v in sorted(groups.items())},
        "release_gates": gate_checks,
        "all_release_gates_passed": all(gate_checks.values()),
        "human_judgment_status": "PENDING_HUMAN_REVIEW",
        "per_turn_observations": obs,
    }
