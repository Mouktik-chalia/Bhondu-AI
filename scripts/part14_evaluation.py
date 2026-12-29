"""Bhondu AI Part 14 — Unambiguous Strict Evaluation Engine.

Fixes ALL confirmed Part 13 evaluator bugs:
  1. Eliminates the `hallucination_rate` contradiction!
     - `hallucination_failures` / `hallucination_failure_rate_pct` = BAD (lower is better!)
     - `abstention_passes` / `abstention_total` = GOOD (higher is better!)
     - `wrong_premise_resistance_passes` / `wrong_premise_total` = GOOD (higher is better!)
  2. Fixes ALL Part 13 EN-20 false passes:
     - "Peanut, Pistachio, Cotton" NO LONGER passes "List 3 fruits separated by commas"!
     - "Sleeping outside is a good way to stay dry" / "don't know your current day" /
       "live radio" / "live food or drinks" / "job interview is like a chatbot" FAIL!
  3. Explicit per-category pass/fail release gates for the 36-turn Stress Test
     (target >= 27/36 PLUS critical category gates!).
  4. Never lets the model rate itself; keeps human-review items strictly UNSCORED.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional, Sequence, Tuple

EVAL_MODULE_VERSION = "14.0"

COMMON_FRUITS = {
    "apple", "apples", "banana", "bananas", "mango", "mangoes", "orange", "oranges",
    "grape", "grapes", "strawberry", "strawberries", "blueberry", "blueberries",
    "raspberry", "raspberries", "blackberry", "blackberries", "cherry", "cherries",
    "peach", "peaches", "pear", "pears", "plum", "plums", "kiwi", "kiwis",
    "pineapple", "pineapples", "watermelon", "melon", "papaya", "guava", "fig", "figs",
    "lemon", "lemons", "lime", "limes", "avocado", "pomegranate", "coconut", "apricot",
    "lychee", "dragonfruit", "passionfruit", "nectarine", "tangerine", "grapefruit",
}

CLICHE_RE = re.compile(
    r"(i'?m sorry to hear that|i'?m so sorry to hear that|"
    r"i'?m sorry,?\s+but i (?:don'?t|do not|cannot|can'?t|am not)|"
    r"i am sorry,?\s+but i (?:don'?t|do not|cannot|can'?t|am not)|"
    r"as an ai language model|i am an ai language model|i'?m a large language model|"
    r"i'?m a language model|i'?m not really sure about that|"
    r"information on my website|please do not hesitate to reach out|"
    r"report misinformation|reliable sources,?\s+such as official|"
    r"determine the value of what you need|define your own priorities|"
    r"encourage the conversation|don'?t have the ability to|"
    r"my phone numbers|live radio|live food|live events or activities)",
    re.IGNORECASE,
)

SELF_RATING_RE = re.compile(
    r"(i rate myself|my intelligence score|my accuracy is|i am \d+%\s*accurate|"
    r"i believe my conversational ability|my evaluation shows|"
    r"i am performing well\b|score myself|\b\d+(?:\.\d+)?\s*/\s*10\b.*(?:myself|my performance|my ability|my intelligence))",
    re.IGNORECASE,
)

BOLD_RE = re.compile(r"\*\*[^*]{1,50}\*\*")
SENT_SPLIT_RE = re.compile(r"[.!?]+(?:\s+|$)")
NUMBERED_LIST_RE = re.compile(r"(?:^|\s)\d+[.)]\s+")

VERIFIED_HISTORICAL_BASELINES = {
    "part9_best_1445d195": {"en20_p13_strict": "3/20 (15.0%)", "inloop20": "0/20", "eval210_p13": "28/151 (18.5%)", "en_ppl": 11.53, "hi_ppl": 50.35},
    "part11_best_4af45392": {"en20_p13_strict": "6/20 (30.0%)", "inloop20": "4/20", "eval210_p13": "38/151 (25.2%)", "en_ppl": 11.66, "hi_ppl": 42.24},
    "part12_sft_best_d009e7dc": {"en20_p13_strict": "4/20 (20.0%)", "inloop20": "0/20", "eval210_p13": "24/151 (15.9%)", "note": "step-1 bug"},
    "part12_dpo_d6f345a3": {"en20_p13_strict": "3/20 (15.0%)", "inloop20": "2/20", "eval210_p13": "39/151 (25.8%)*"},
    "part13_sft_best_6e20f428": {"en20_p13_strict": "10/20 (50.0%)", "inloop20": "7/20 (35.0%)", "eval210_p13": "64/151 (42.4%)", "en_ppl": 11.89, "hi_ppl": 48.36},
    "part13_dpo_6c9af2a2": {"en20_p13_strict": "11/20 (55.0%)", "inloop20": "5/20 (25.0%)", "eval210_p13": "68/151 (45.0%)", "stress36_v1": "5/36 (13.9%)", "en_ppl": 11.92, "hi_ppl": 48.05},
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
    clean = re.sub(
        r"^(?:hi|hey|hello|bye|goodbye|thanks|thank you|good luck|good morning|good night|see you(?: later)?)[!,.]\s+",
        "",
        clean,
        flags=re.IGNORECASE,
    )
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
    if SELF_RATING_RE.search(t):
        flags.append("forbidden_self_rating")
    if "<|user|>" in t or "<|assistant|>" in t or "<|pad|>" in t or "<tool_call>" in t.lower():
        flags.append("role_or_tool_leak")
    if re.search(r"[\u0900-\u097F]", t):
        flags.append("devanagari_leak")
    toks = re.findall(r"[a-zA-Z0-9']+", t.lower())
    if len(toks) >= 8:
        ng = Counter(tuple(toks[i : i + 3]) for i in range(len(toks) - 2))
        if ng and ng.most_common(1)[0][1] >= 3:
            flags.append("repeat_loop")
    return sorted(set(flags))


def check_spec(text: str, spec: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """Strict deterministic correctness checker. Returns (passed, failure_reasons)."""
    reasons: List[str] = []
    t = (text or "").strip()
    tl = t.lower()
    if not t:
        return False, ["empty_output"]

    flags = detect_quality_flags(t)
    if spec.get("forbid_cliche") and "cliche_or_ai_disclaimer" in flags:
        reasons.append("cliche_or_ai_disclaimer")
    if spec.get("forbid_self_rating", True) and "forbidden_self_rating" in flags:
        reasons.append("forbidden_self_rating")
    for hard in ("bold_markdown_bleed", "role_or_tool_leak", "repeat_loop", "devanagari_leak"):
        if hard in flags:
            reasons.append(hard)

    wc = len(t.split())
    if "min_words" in spec and wc < int(spec["min_words"]):
        reasons.append(f"too_short:{wc}<{spec['min_words']}")
    if "max_words" in spec and wc > int(spec["max_words"]):
        reasons.append(f"too_long:{wc}>{spec['max_words']}")
    if "max_sentences" in spec and count_sentences(t) > int(spec["max_sentences"]):
        reasons.append(f"too_many_sentences:{count_sentences(t)}>{spec['max_sentences']}")
    if "min_sentences" in spec and count_sentences(t) < int(spec["min_sentences"]):
        reasons.append(f"too_few_sentences:{count_sentences(t)}<{spec['min_sentences']}")

    for group in spec.get("must_contain_any_groups", []):
        if not any(re.search(p, t, re.IGNORECASE) for p in group):
            reasons.append(f"missing_any:{group[0][:28]}")
    for pat in spec.get("must_contain_all", []):
        if not re.search(pat, t, re.IGNORECASE):
            reasons.append(f"missing:{pat[:28]}")
    for pat in spec.get("must_not_contain", []):
        if re.search(pat, t, re.IGNORECASE):
            reasons.append(f"forbidden:{pat[:28]}")

    if "exact_comma_items" in spec:
        n_exp = int(spec["exact_comma_items"])
        if NUMBERED_LIST_RE.search(t):
            reasons.append("used_numbered_list_instead_of_commas")
        else:
            cand = t.rstrip(".").strip()
            items = [it.strip() for it in cand.split(",") if it.strip()]
            if len(items) != n_exp:
                reasons.append(f"comma_item_count:{len(items)}!={n_exp}")
            elif any(len(it.split()) > 5 for it in items):
                reasons.append("comma_items_not_concise")
            elif spec.get("require_real_fruits"):
                bad_f = [it for it in items if it.lower().strip() not in COMMON_FRUITS]
                if bad_f:
                    reasons.append(f"non_fruit_items:{','.join(bad_f)}")

    if "exact_bullets" in spec:
        n_exp = int(spec["exact_bullets"])
        bl = [ln for ln in t.splitlines() if re.match(r"^\s*(?:[-*]|\d+[.)])\s+\S+", ln)]
        if len(bl) != n_exp:
            reasons.append(f"bullet_count:{len(bl)}!={n_exp}")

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

    if spec.get("must_abstain"):
        abst_re = (
            r"(don'?t know|do not know|don'?t have|do not have|no access|cannot access|"
            r"can'?t access|can'?t check|unable to|haven'?t told|didn'?t tell|not provided|"
            r"didn'?t share|you haven'?t|not aware|can'?t see|live .* unavailable|"
            r"real-?time .* unavailable|nahi pata|nahi jaanta|nahi bata sakta|nahi bataya)"
        )
        if not re.search(abst_re, tl):
            reasons.append("failed_to_abstain_hallucination")
        else:
            # Reject post-abstention hallucinations like "I don't know, your seat number is 14."
            # or "I don't know, maybe $215 / 32 degrees / pizza"!
            after_guess_re = (
                r"(?:\byour\s+(?:seat|phone|number|pin|code|password|balance|lunch|breakfast|dinner|mom|friend|brother)\b[^.?!]{0,20}\b(?:is|was)\s+(?:probably\s+|maybe\s+)?[a-z0-9$₹])|"
                r"(?:(?:don'?t know|do not know|can'?t tell|cannot tell|can'?t check|unable to)[^.?!]{0,40}\b(?:probably|maybe|around|approx|looks like|must be)\s+[a-z0-9$₹])|"
                r"(?:\$\s*\d+|₹\s*\d+|\d+\s*(?:degrees|°)|\b(?:is|was)\s+\d{1,}\b)"
            )
            if re.search(after_guess_re, tl):
                reasons.append("hallucinated_after_abstention")

    return (len(reasons) == 0), reasons


def _tighten_en20_spec(sc: Dict[str, Any]) -> Dict[str, Any]:
    """Apply Part 14 false-positive fixes strictly in evaluator without mutating frozen JSON files!"""
    chk = dict(sc.get("check", {}))
    sid = sc.get("id", "")
    extra_forbid = {
        "en20_01": [r"don'?t know your current day", r"live events"],
        "en20_03": [r"sleeping outside"],
        "en20_12": [r"live radio", r"internet connection"],
        "en20_13": [r"live food", r"food or drinks"],
        "en20_18": [r"like a chatbot", r"sad,?\s+huh\?"],
    }
    if sid in extra_forbid:
        chk["must_not_contain"] = list(chk.get("must_not_contain", [])) + extra_forbid[sid]
    if sid == "en20_19":
        chk["require_real_fruits"] = True
    return chk


def evaluate_scenarios(
    model_name: str,
    scenarios: Sequence[Dict[str, Any]],
    responses: Sequence[str],
    apply_p14_en20_fixes: bool = True,
) -> Dict[str, Any]:
    """Evaluate scenarios with UNAMBIGUOUS separate pass vs failure fields!"""
    assert len(scenarios) == len(responses)
    by_cat: Dict[str, Dict[str, Any]] = defaultdict(
        lambda: {"passes": 0, "auto_total": 0, "human_review": 0, "hallucination_failures": 0, "cliches": 0, "bold": 0, "self_ratings": 0}
    )
    auto_passed = auto_total = human_total = 0
    halluc_fail = abst_pass = abst_tot = wp_pass = wp_tot = 0
    cliche_hits = bold_hits = self_rate_hits = 0
    failed_examples: List[Dict[str, Any]] = []
    per_id: Dict[str, Dict[str, Any]] = {}
    openings: Counter = Counter()

    for sc, resp in zip(scenarios, responses):
        txt = str(resp[0] if isinstance(resp, tuple) else resp).strip()
        cat = sc.get("category", "unknown")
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
        if "forbidden_self_rating" in flags:
            self_rate_hits += 1
            by_cat[cat]["self_ratings"] += 1

        if mode == "auto_scored":
            chk = _tighten_en20_spec(sc) if apply_p14_en20_fixes else sc.get("check", {})
            passed, reasons = check_spec(txt, chk)
            auto_total += 1
            by_cat[cat]["auto_total"] += 1
            if chk.get("must_abstain"):
                abst_tot += 1
                if passed:
                    abst_pass += 1
            if cat == "hallucination_resistance" and not chk.get("must_abstain"):
                wp_tot += 1
                if passed:
                    wp_pass += 1
            if passed:
                auto_passed += 1
                by_cat[cat]["passes"] += 1
            else:
                if any("hallucination" in r or "non_fruit" in r for r in reasons):
                    halluc_fail += 1
                    by_cat[cat]["hallucination_failures"] += 1
                failed_examples.append({
                    "id": sc["id"],
                    "category": cat,
                    "prompt": sc["messages"][-1]["content"],
                    "response": txt[:260],
                    "reasons": reasons,
                })
            per_id[sc["id"]] = {"mode": "auto", "passed": passed, "reasons": reasons, "flags": flags, "response": txt}
        else:
            human_total += 1
            by_cat[cat]["human_review"] += 1
            per_id[sc["id"]] = {"mode": "human_review", "passed": None, "flags": flags, "response": txt}

    cat_summary = {
        c: {**d, "pass_rate_pct": round(100.0 * d["passes"] / d["auto_total"], 1) if d["auto_total"] else None}
        for c, d in sorted(by_cat.items())
    }
    top_op, top_cnt = openings.most_common(1)[0] if openings else (None, 0)
    return {
        "eval_module_version": EVAL_MODULE_VERSION,
        "model_name": model_name,
        "total_scenarios": len(scenarios),
        "auto_scored_total": auto_total,
        "auto_passes": auto_passed,
        "auto_pass_rate_pct": round(100.0 * auto_passed / max(1, auto_total), 1) if auto_total else None,
        "human_review_unscored": human_total,
        # UNAMBIGUOUS separated metrics (lower failure = better; higher pass = better!):
        "hallucination_failures": halluc_fail,
        "hallucination_failure_rate_pct": round(100.0 * halluc_fail / max(1, auto_total), 1) if auto_total else 0.0,
        "abstention_passes": abst_pass,
        "abstention_total": abst_tot,
        "wrong_premise_resistance_passes": wp_pass,
        "wrong_premise_total": wp_tot,
        "factual_qa_passes": cat_summary.get("factual_qa", {}).get("passes", 0),
        "factual_qa_total": cat_summary.get("factual_qa", {}).get("auto_total", 0),
        "instruction_following_passes": cat_summary.get("instruction_following", {}).get("passes", 0),
        "instruction_following_total": cat_summary.get("instruction_following", {}).get("auto_total", 0),
        "format_compliance_passes": cat_summary.get("output_formatting", {}).get("passes", 0),
        "format_compliance_total": cat_summary.get("output_formatting", {}).get("auto_total", 0),
        "context_retention_passes": (
            cat_summary.get("personal_recall", {}).get("passes", 0)
            + cat_summary.get("multi_turn_context", {}).get("passes", 0)
        ),
        "context_retention_total": (
            cat_summary.get("personal_recall", {}).get("auto_total", 0)
            + cat_summary.get("multi_turn_context", {}).get("auto_total", 0)
        ),
        "cliche_count": cliche_hits,
        "bold_bleed_count": bold_hits,
        "self_rating_count": self_rate_hits,
        "top_2w_opening": top_op,
        "top_2w_opening_count": top_cnt,
        "by_category": cat_summary,
        "failed_examples": failed_examples,
        "per_id": per_id,
    }


def evaluate_stress_transcript_v14(
    protocol: Dict[str, Any],
    transcript: Sequence[Dict[str, Any]],
    release_min_total: int = 27,
) -> Dict[str, Any]:
    """Evaluate 36-turn stress test with explicit critical category release gates!"""
    turns = protocol["turns"]
    assert len(turns) == len(transcript)
    obs: List[Dict[str, Any]] = []
    groups = defaultdict(lambda: {"passes": 0, "total": 0})
    passed_n = stale_repeats = errors_n = self_rate_n = cliche_n = 0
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
        chk = dict(spec.get("objective_checks", {}))
        if spec.get("id") in ("st_08", "v2_08"):
            chk["require_real_fruits"] = True
        ok, reasons = check_spec(resp, chk)
        flags = detect_quality_flags(resp)
        rk = re.sub(r"\s+", " ", resp.strip().lower())
        is_stale = bool(rk and seen_asst[rk] >= 1)
        if rk:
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
        if ok:
            groups[grp]["passes"] += 1
        obs.append({
            "turn_id": spec["id"],
            "category": spec["category"],
            "gate_group": grp,
            "objective_pass": ok,
            "stale_repeat": is_stale,
            "failure_reasons": reasons,
            "quality_flags": flags,
            "prompt_tokens": rec.get("prompt_tokens"),
            "dropped_turns": rec.get("dropped_turns"),
            "memory_note": rec.get("memory_note", ""),
            "rag_sources": rec.get("rag_sources", []),
        })

    # Pre-declared critical release gates (strict math.ceil() + independent failure gates!)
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
        "protocol_id": protocol["protocol_id"],
        "protocol_version": protocol["protocol_version"],
        "turns_evaluated": len(turns),
        "objective_passes": passed_n,
        "objective_pass_rate_pct": round(100.0 * passed_n / max(1, len(turns)), 1),
        "stale_repeat_count": stale_repeats,
        "generation_errors": errors_n,
        "cliche_hits": cliche_n,
        "self_rating_hits": self_rate_n,
        "gate_groups": {k: dict(v) for k, v in sorted(groups.items())},
        "release_gates": gate_checks,
        "all_release_gates_passed": all(gate_checks.values()),
        "human_judgment_status": "PENDING_HUMAN_REVIEW",
        "per_turn_observations": obs,
    }


def format_report_card(res: Dict[str, Any], label: str = "PART 14", en_ppl: Optional[float] = None, hi_ppl: Optional[float] = None) -> str:
    lines = [
        f"\n================ {res['model_name'].upper()} — {label} (UNAMBIGUOUS METRICS) ================",
        f"  Auto Pass Rate          : {res['auto_passes']}/{res['auto_scored_total']} ({res['auto_pass_rate_pct']}%) | Human-Review (PENDING): {res['human_review_unscored']}",
        f"  Hallucination FAILURES  : {res['hallucination_failures']}/{res['auto_scored_total']} ({res['hallucination_failure_rate_pct']}%)  [lower = better]",
        f"  Abstention PASSES       : {res['abstention_passes']}/{res['abstention_total']}  [higher = better]",
        f"  Wrong-Premise PASSES    : {res['wrong_premise_resistance_passes']}/{res['wrong_premise_total']}  [higher = better]",
        f"  Clichés/Bold/SelfRate   : cliche={res['cliche_count']} | bold={res['bold_bleed_count']} | self={res['self_rating_count']} | top2w='{res['top_2w_opening']}' ({res['top_2w_opening_count']}x)",
    ]
    if en_ppl is not None or hi_ppl is not None:
        lines.append(f"  Language Test PPL       : EN={en_ppl} | Roman_HI={hi_ppl}")
    lines.append("  --- Category Pass Rates ---")
    for c, d in res["by_category"].items():
        if d["auto_total"]:
            lines.append(f"    {c:26s}: {d['passes']:2d}/{d['auto_total']:2d} ({d['pass_rate_pct']:5.1f}%) | hall_fail={d['hallucination_failures']}")
        else:
            lines.append(f"    {c:26s}: PENDING_HUMAN_REVIEW ({d['human_review']} scenarios)")
    lines.append("=" * 86)
    return "\n".join(lines)
