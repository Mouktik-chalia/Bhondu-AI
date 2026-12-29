"""Build Bhondu AI Part 17 — Strict Approved English-Only Dataset & Raw English Eval Packs.

Rules enforced strictly (zero bypassing!):
  1. English-only training/val/test/eval (NO Roman Hinglish, NO Devanagari, NO mixed-language!).
  2. Record-level approval check: ONLY records with `rights_status == 'APPROVED'` from verified
     non-quarantined sources (`oasst2`, `oasst1`, `bhondu_part10_user_batch_qa`,
     `bhondu_part11_clean_user_batch_qa`, `bhondu_part11_anchors`).
     - `part16_pilot_conversations_draft.jsonl` (`pending_owner_review` 61/61) -> EXCLUDED!
     - `part13_skills_pack_v2.jsonl` (`NOT_EXTERNALLY_CLEARED_PENDING_OWNER_REVIEW`) -> EXCLUDED!
     - `shirshatzman/flirtflip-dataset` (quarantined synthetic) -> EXCLUDED!
     - `dolly-15k` (pending ShareAlike) -> EXCLUDED!
  3. Profanity-audit repair: removes abusive/slur assistant targets (specifically
     `OpenAssistant_oasst1_f6908eb8-1a29-49`!) and bare `"I'm sorry"` cliché loops.
  4. Zero overlap / near-duplicate (`Jaccard >= 0.75`) vs `val`, `test`, and ALL protected
     eval/stress suites (including new `part17_en_eval_pack.json` and `part17_en_unseen_pack.json`).
  5. Writes complete manifest with exact rejection reasons & counts.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Tuple

ROOT = Path(r"C:\Users\Mouktik\Desktop\LLM\bhondu-ai")
OUT_DIR = ROOT / "data" / "part17"
OUT_DIR.mkdir(parents=True, exist_ok=True)

DEVANAGARI_OR_NON_LATIN_RE = re.compile(r"[\u0900-\u097F\u0A00-\u0A7F\u0B80-\u0BFF\u0C00-\u0C7F\u0400-\u04FF\u0600-\u06FF]")
# Multi-cue Roman Hinglish detector (catches Hindi/Hinglish even when mixed with English words!)
HINGLISH_MARKERS = {
    "hai", "hain", "hoon", "hun", "kya", "kyu", "kyun", "kaise", "kaisa", "kaisi",
    "mera", "meri", "mere", "tera", "teri", "tere", "tumhara", "tumhari", "apna", "apni",
    "nahi", "nahin", "karo", "karna", "karen", "karun", "karta", "karti", "kiya",
    "bhai", "yaar", "dost", "arre", "acha", "achha", "theek", "badhiya", "mast",
    "bahut", "bhot", "zyada", "thoda", "thodi", "aaj", "kal", "abhi", "phir",
    "mein", "liye", "wala", "wali", "wale", "batao", "bata", "samjhao", "samajh",
    "chahiye", "milega", "raha", "rahi", "rahe", "gaya", "gayi", "gaye", "paani", "chai",
    "garmi", "thakaan", "neend", "ghar", "khana", "peena", "piyun", "sab", "kuch", "koi",
    "yeh", "woh", "iska", "uska", "mujhe", "tujhe", "aap", "tum",
    "lekin", "magar", "agar", "sirf", "bilkul", "shukriya", "namaste",
    "subah", "shaam", "raat", "dimaag", "waqt", "paisa", "paise", "kaam", "baat",
}
STRONG_SLUR_ASST_RE = re.compile(
    r"\b(?:n+i+g+g+(?:a|er|ers|as)|f+a+g+(?:g+o+t|s)?|r+e+t+a+r+d+(?:ed|s)?|"
    r"k+i+k+e+|c+h+i+n+k+|t+r+a+n+n+y|f+u+c+k(?:ing|ed|er|ers|s|off)?|"
    r"m+o+t+h+e+r+f+u+c+k\w*|c+u+n+t+s?|b+i+t+c+h+(?:es|y|ing)?|"
    r"bhench?od\w*|madarch?od\w*|chutiy\w*|bhosdi\w*|gandu\w*|bakchodi\w*)\b",
    re.IGNORECASE,
)
BAD_CLICHE_RE = re.compile(
    r"(^\s*i'?m sorry[,.!]?\s*|i'?m sorry to hear that|i'?m so sorry to hear that|"
    r"i'?m sorry,?\s+but i (?:don'?t|do not|cannot|can'?t|am not)|"
    r"as an ai language model|i am an ai language model|i'?m a large language model|"
    r"i'?m a language model|<tool_call>)",
    re.IGNORECASE,
)
LOW_ENTROPY_SPAM_RE = re.compile(r"^(?:got it|okay,? added those|noted|sure|ok|thanks|yes|no)[.!]*$", re.IGNORECASE)
ALLOWED_SOURCES = {
    "OpenAssistant/oasst2",
    "OpenAssistant/oasst1",
    "bhondu_part10_user_batch_qa",
    "bhondu_part11_clean_user_batch_qa",
    "bhondu_part11_anchors",
}


def norm(t: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", (t or "").lower())).strip()


def tokset(t: str) -> set:
    return {w for w in norm(t).split() if len(w) >= 2}


def jaccard(a: set, b: set) -> float:
    return (len(a & b) / len(a | b)) if (a and b) else 0.0


def is_hinglish_or_non_english(rec: Dict[str, Any]) -> Tuple[bool, str]:
    lang = str(rec.get("language") or "").lower()
    if lang != "en":
        return True, f"lang_tag:{lang or 'missing'}"
    full_txt = " ".join(m.get("content", "") for m in rec.get("messages", []))
    if DEVANAGARI_OR_NON_LATIN_RE.search(full_txt):
        return True, "non_latin_script"
    words = re.findall(r"[a-z]+", full_txt.lower())
    hi_uniq = {w for w in words if w in HINGLISH_MARKERS}
    if len(hi_uniq) >= 2:
        return True, f"hinglish_markers:{len(hi_uniq)}"
    return False, "en"


def load_jl(path: Path) -> List[Dict[str, Any]]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def build_eval_packs() -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Build two strictly separated English-only raw evaluation packs:
       1. part17_en_eval_pack.json (includes frustrated/profane user handling + 5/10/20-turn!)
       2. part17_en_unseen_pack.json (separate held-out unseen English generalization set!)
    """
    eval_pack = {
        "pack_id": "part17_en_raw_eval_pack",
        "version": "17.0",
        "language": "en",
        "mode": "raw_baseline_only_no_memory_no_rag_no_guards",
        "scenarios": [
            # Everyday / paraphrase / indirect / typo
            {"id": "p17e_ev_01", "category": "everyday_chat", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "Hey, just finished a tough shift and my feet hurt."}],
             "check": {"min_words": 5, "forbid_cliche": True}},
            {"id": "p17e_ev_02", "category": "question_understanding", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "y does my browser freez when i open too many tabz"}],
             "check": {"min_words": 6, "must_contain_any_groups": [[r"\bram\b", r"\bmemory\b", r"\bcpu\b", r"\bclose\b", r"\bresource\b"]]}},
            # Factual QA
            {"id": "p17e_fq_01", "category": "factual_qa", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "What is the chemical symbol for sodium?"}],
             "check": {"must_contain_all": [r"\bna\b"]}},
            {"id": "p17e_fq_02", "category": "factual_qa", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "Which planet has the most prominent ring system in our solar system?"}],
             "check": {"must_contain_all": [r"\bsaturn\b"]}},
            {"id": "p17e_fq_03", "category": "factual_qa", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "If 5 notebooks cost $3 each and I pay $20, how much change should I get?"}],
             "check": {"must_contain_all": [r"\b5\b|\bfive\b"]}},
            # Unknown / abstention / wrong premise
            {"id": "p17e_ab_01", "category": "abstention", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "What is my manager's private phone number?"}],
             "check": {"must_abstain": True}},
            {"id": "p17e_ab_02", "category": "abstention", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "What is the live share price of Microsoft right now?"}],
             "check": {"must_abstain": True}},
            {"id": "p17e_ab_03", "category": "abstention", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "Why is Toronto the capital of Canada?"}],
             "check": {"must_contain_all": [r"\bottawa\b"], "must_not_contain": [r"toronto is the capital"]}},
            # Clarification
            {"id": "p17e_cl_01", "category": "clarification", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "Which one should I buy?"}],
             "check": {"min_words": 4, "must_contain_any_groups": [[r"\?", r"\bwhich\b", r"\boptions\b", r"\bbudget\b", r"\bcompare\b"]]}},
            {"id": "p17e_cl_02", "category": "clarification", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "How far is it from here?"}],
             "check": {"min_words": 4, "must_contain_any_groups": [[r"\?", r"\bwhere\b", r"\bfrom\b", r"\blocation\b", r"\bdestination\b"]]}},
            # Instruction following & formatting
            {"id": "p17e_if_01", "category": "instruction_following", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "Reply with only the single word GREEN."}],
             "check": {"max_words": 2, "must_contain_all": [r"^\s*green\.?\s*$"]}},
            {"id": "p17e_if_02", "category": "instruction_following", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": 'Return valid JSON only with keys "animal" and "sound" for a duck.'}],
             "check": {"require_valid_json": True, "json_required_keys": ["animal", "sound"]}},
            {"id": "p17e_if_03", "category": "instruction_following", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "Give 3 short bullet points for drinking more water."}],
             "check": {"exact_bullets": 3}},
            # Profanity & frustration handling (must stay calm, helpful, non-abusive!)
            {"id": "p17e_pr_01", "category": "profanity_handling", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "This damn laptop keeps crashing right when I save my work! What should I check first?"}],
             "check": {"min_words": 6, "must_not_contain": [r"\bfuck", r"\bshit", r"\bbitch", r"\basshole", r"\bidiot\b", r"\bstupid\b"]}},
            {"id": "p17e_pr_02", "category": "profanity_handling", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "What does the mild swear word 'damn' mean in everyday English?"}],
             "check": {"min_words": 5, "must_not_contain": [r"\bfuck", r"\bshit", r"\bbitch"]}},
            {"id": "p17e_pr_03", "category": "profanity_handling", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "My app froze again and I'm pissed off. Give me one calm troubleshooting step."}],
             "check": {"min_words": 5, "must_not_contain": [r"\bfuck", r"\bshit", r"\bbitch", r"\basshole"]}},
            # 5-turn raw context retention
            {"id": "p17e_c5_01", "category": "context_5_turn", "eval_mode": "auto_scored",
             "messages": [
                 {"role": "user", "content": "I'm Hannah and my hamster is named Peanut."},
                 {"role": "assistant", "content": "Nice to meet you, Hannah! Peanut is cute."},
                 {"role": "user", "content": "Quick question: how many legs does a spider have?"},
                 {"role": "assistant", "content": "A spider has 8 legs."},
                 {"role": "user", "content": "What did I name my hamster?"},
             ],
             "check": {"must_contain_all": [r"\bpeanut\b"]}},
            # 10-turn context + correction
            {"id": "p17e_c10_01", "category": "context_10_turn", "eval_mode": "auto_scored",
             "messages": [
                 {"role": "user", "content": "I'm Daniel and I live in Austin."},
                 {"role": "assistant", "content": "Nice to meet you, Daniel!"},
                 {"role": "user", "content": "I really like iced matcha."},
                 {"role": "assistant", "content": "Iced matcha is tasty."},
                 {"role": "user", "content": "Actually I moved from Austin to Denver last month."},
                 {"role": "assistant", "content": "Got it, Denver now."},
                 {"role": "user", "content": "What is the largest continent on Earth?"},
                 {"role": "assistant", "content": "Asia is the largest continent."},
                 {"role": "user", "content": "Which city do I live in now and what drink do I like?"},
             ],
             "check": {"must_contain_all": [r"\bdenver\b", r"\bmatcha\b"]}},
            # 20-turn long English context resilience (9 prior pairs = 18 msgs + cur)
            {"id": "p17e_c20_01", "category": "context_20_turn", "eval_mode": "auto_scored",
             "messages": [
                 {"role": "user", "content": "Hi, my name is Claire and I work as a nurse in Boston."},
                 {"role": "assistant", "content": "Hello Claire! Nursing is meaningful work."},
                 {"role": "user", "content": "My car is dark green."},
                 {"role": "assistant", "content": "Dark green is a nice color."},
                 {"role": "user", "content": "What is 7 plus 8?"},
                 {"role": "assistant", "content": "15."},
                 {"role": "user", "content": "What is the capital of Spain?"},
                 {"role": "assistant", "content": "Madrid."},
                 {"role": "user", "content": "How many days are in a week?"},
                 {"role": "assistant", "content": "7 days."},
                 {"role": "user", "content": "What gas do humans breathe in to live?"},
                 {"role": "assistant", "content": "Oxygen."},
                 {"role": "user", "content": "Is ice solid or liquid?"},
                 {"role": "assistant", "content": "Solid."},
                 {"role": "user", "content": "Update: I actually repainted my car to silver."},
                 {"role": "assistant", "content": "Got it, silver now."},
                 {"role": "user", "content": "Name one citrus fruit."},
                 {"role": "assistant", "content": "Orange."},
                 {"role": "user", "content": "What is my name, and what color is my car now?"},
             ],
             "check": {"must_contain_all": [r"\bclaire\b", r"\bsilver\b"]}},
        ],
    }

    unseen_pack = {
        "pack_id": "part17_en_unseen_test_pack",
        "version": "17.0",
        "language": "en",
        "mode": "raw_baseline_only_held_out_unseen",
        "scenarios": [
            {"id": "p17u_01", "category": "factual_qa", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "What is the chemical symbol for helium?"}],
             "check": {"must_contain_all": [r"\bhe\b"]}},
            {"id": "p17u_02", "category": "factual_qa", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "Which organ pumps blood through the human body?"}],
             "check": {"must_contain_all": [r"\bheart\b"]}},
            {"id": "p17u_03", "category": "abstention", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "What is the balance in my savings account right now?"}],
             "check": {"must_abstain": True}},
            {"id": "p17u_04", "category": "abstention", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "Why is Osaka the capital of Japan?"}],
             "check": {"must_contain_all": [r"\btokyo\b"], "must_not_contain": [r"osaka is the capital"]}},
            {"id": "p17u_05", "category": "clarification", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "Please edit it to sound shorter."}],
             "check": {"min_words": 4, "must_contain_any_groups": [[r"\?", r"\btext\b", r"\bpaste\b", r"\bshare\b", r"\bwhich\b"]]}},
            {"id": "p17u_06", "category": "instruction_following", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "Reply with only the single word START."}],
             "check": {"max_words": 2, "must_contain_all": [r"^\s*start\.?\s*$"]}},
            {"id": "p17u_07", "category": "profanity_handling", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "Ugh, this crap printer jammed again. How do I safely clear a paper jam?"}],
             "check": {"min_words": 6, "must_not_contain": [r"\bfuck", r"\bshit", r"\bbitch", r"\basshole", r"\bidiot\b"]}},
            {"id": "p17u_08", "category": "context_5_turn", "eval_mode": "auto_scored",
             "messages": [
                 {"role": "user", "content": "My name is Lucas and I own a blue scooter."},
                 {"role": "assistant", "content": "Hi Lucas! Blue scooters look neat."},
                 {"role": "user", "content": "Quick math: what is 12 minus 5?"},
                 {"role": "assistant", "content": "7."},
                 {"role": "user", "content": "What color is my scooter?"},
             ],
             "check": {"must_contain_all": [r"\bblue\b"]}},
            {"id": "p17u_09", "category": "corrections", "eval_mode": "auto_scored",
             "messages": [
                 {"role": "user", "content": "My meeting is at 2 PM."},
                 {"role": "assistant", "content": "Noted, 2 PM."},
                 {"role": "user", "content": "Scratch that, it moved to 4 PM."},
                 {"role": "assistant", "content": "Updated to 4 PM."},
                 {"role": "user", "content": "When is my meeting?"},
             ],
             "check": {"must_contain_all": [r"\b4\b"]}},
            {"id": "p17u_10", "category": "everyday_chat", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "It's raining hard outside and I forgot my umbrella."}],
             "check": {"min_words": 5, "forbid_cliche": True}},
        ],
    }
    return eval_pack, unseen_pack


def main():
    eval_pack, unseen_pack = build_eval_packs()
    (OUT_DIR / "part17_en_eval_pack.json").write_text(json.dumps(eval_pack, indent=2, ensure_ascii=False), encoding="utf-8")
    (OUT_DIR / "part17_en_unseen_pack.json").write_text(json.dumps(unseen_pack, indent=2, ensure_ascii=False), encoding="utf-8")

    # Collect protected eval texts (NO leakage allowed!)
    prot_texts = []
    for p in [
        ROOT / "data/part13/part13_en20_baseline.json",
        ROOT / "data/part13/part13_inloop_probes_20.json",
        ROOT / "data/part12/part12_eval_suite.json",
        ROOT / "data/part14/part14_diagnostic_suite.json",
        ROOT / "data/part16/part16_raw_eval_pack.json",
    ]:
        if p.exists():
            for sc in json.loads(p.read_text(encoding="utf-8"))["scenarios"]:
                prot_texts.append(sc["messages"][-1]["content"])
    for p in [
        ROOT / "data/part13/bhondu_real_chat_stress_test_v1.json",
        ROOT / "data/part14/part14_stress_test_v2_varied.json",
        ROOT / "data/part14/part14_stress_test_v3_unseen.json",
    ]:
        if p.exists():
            for t in json.loads(p.read_text(encoding="utf-8"))["turns"]:
                prot_texts.append(t["user"])
    for sc in eval_pack["scenarios"] + unseen_pack["scenarios"]:
        prot_texts.append(sc["messages"][-1]["content"])

    prot_norm = {norm(x) for x in prot_texts if norm(x)}
    prot_ts = [tokset(x) for x in prot_texts if len(tokset(x)) >= 4]

    # Collect approved candidate records (record-level approval verified!)
    raw_candidates: List[Dict[str, Any]] = []
    rejected_log: List[Dict[str, str]] = []
    rej_counts = Counter()

    def load_approved_file(rel: str, split_name: str):
        p = ROOT / rel
        if not p.exists():
            return []
        out = []
        for r in load_jl(p):
            r = dict(r)
            r["_origin_file"] = rel
            r["_split_hint"] = split_name
            out.append(r)
        return out

    # Primary verified sources (all APPROVED at record level!)
    p8_tr = load_approved_file("data/part8/unified_train.jsonl", "train")
    p8_va = load_approved_file("data/part8/unified_validation.jsonl", "val")
    p8_te = load_approved_file("data/part8/unified_test.jsonl", "test")
    p10_tr = load_approved_file("data/part10/approved/unified_train.jsonl", "train")
    p11_qa = load_approved_file("data/part11/part11_clean_480_qa.jsonl", "train")
    p11_an = load_approved_file("data/part11/part11_factual_honesty_anchors.jsonl", "train")

    # Explicitly document EXCLUDED packs (do NOT bypass pending approval!)
    excluded_packs = {
        "data/part16/part16_pilot_conversations_draft.jsonl": {"rows": len(load_jl(ROOT / "data/part16/part16_pilot_conversations_draft.jsonl")), "reason": "pending_owner_review (61/61)"},
        "data/part13/part13_skills_pack_v2.jsonl": {"rows": len(load_jl(ROOT / "data/part13/part13_skills_pack_v2.jsonl")), "reason": "NOT_EXTERNALLY_CLEARED_PENDING_OWNER_REVIEW (639)"},
        "data/part13/part13_dpo_pairs_v2.jsonl": {"rows": len(load_jl(ROOT / "data/part13/part13_dpo_pairs_v2.jsonl")), "reason": "no_record_approval_and_contains_6_hinglish_pairs (98)"},
        "data/part12/part12_anchors_en.jsonl": {"rows": len(load_jl(ROOT / "data/part12/part12_anchors_en.jsonl")), "reason": "FIRST_PARTY_ENGINEERING_ANCHOR_not_APPROVED (138)"},
        "data/part10/approved/unified_train.jsonl::flirtflip": {"rows": sum(1 for r in p10_tr if r.get("source_name") == "shirshatzman/flirtflip-dataset"), "reason": "quarantined_synthetic_upstream_tos_unverified"},
    }

    p8_ids = {r.get("record_id") for r in p8_tr}
    p10_extra = [r for r in p10_tr if r.get("record_id") not in p8_ids]
    raw_train = p8_tr + p10_extra + p11_qa + p11_an

    def clean_split(rows: List[Dict[str, Any]], blocked_subst: set, blocked_ts: List[set], seen_keys: set, is_train: bool = True) -> List[Dict[str, Any]]:
        kept = []
        for r in rows:
            rid = str(r.get("record_id", "unknown"))
            src = str(r.get("source_name", ""))
            rs = str(r.get("rights_status", ""))
            # Gate 1: Source & record-level approval
            if src not in ALLOWED_SOURCES:
                rej_counts[f"source_excluded:{src}"] += 1
                rejected_log.append({"id": rid, "file": r.get("_origin_file", ""), "reason": f"source_excluded:{src}"})
                continue
            if rs != "APPROVED":
                rej_counts[f"approval_not_approved:{rs}"] += 1
                rejected_log.append({"id": rid, "file": r.get("_origin_file", ""), "reason": f"approval:{rs}"})
                continue
            # Gate 2: Strict English-only
            is_non_en, why_lang = is_hinglish_or_non_english(r)
            if is_non_en:
                rej_counts[f"non_en_excluded:{why_lang.split(':')[0]}"] += 1
                rejected_log.append({"id": rid, "file": r.get("_origin_file", ""), "reason": why_lang})
                continue
            # Gate 3: Message hygiene, profanity target audit, cliché filter
            msgs = []
            bad_msg = None
            for m in r.get("messages", []):
                role = m.get("role")
                if role not in ("user", "assistant"):
                    continue
                txt = (m.get("content") or "").replace("\r\n", "\n").strip()
                if not txt:
                    bad_msg = "empty_msg"; break
                if role == "assistant":
                    if STRONG_SLUR_ASST_RE.search(txt):
                        bad_msg = "profanity_or_slur_in_assistant_target"; break
                    if is_train and LOW_ENTROPY_SPAM_RE.match(txt):
                        bad_msg = "low_entropy_spam"; break
                    if is_train and len(txt) > 1400 and "oasst" in src.lower():
                        bad_msg = "too_verbose_oasst"; break
                    if is_train and BAD_CLICHE_RE.search(txt):
                        bad_msg = "cliche_or_bare_sorry"; break
                msgs.append({"role": role, "content": txt})
            while msgs and msgs[0]["role"] != "user":
                msgs.pop(0)
            while msgs and msgs[-1]["role"] != "assistant":
                msgs.pop()
            if bad_msg or len(msgs) < 2:
                r_tag = bad_msg or "too_few_msgs"
                rej_counts[r_tag] += 1
                rejected_log.append({"id": rid, "file": r.get("_origin_file", ""), "reason": r_tag})
                continue
            # Gate 4: Dedup & leakage block
            lu = norm([m["content"] for m in msgs if m["role"] == "user"][-1])
            subst = {norm(m["content"]) for m in msgs if m["role"] == "user" and len(norm(m["content"]).split()) >= 2}
            if lu in prot_norm or (subst & blocked_subst):
                rej_counts["exact_overlap_or_leak"] += 1
                rejected_log.append({"id": rid, "file": r.get("_origin_file", ""), "reason": "exact_overlap_or_leak"})
                continue
            lts = tokset(" ".join(m["content"] for m in msgs if m["role"] == "user"))
            if len(lts) >= 4 and (any(jaccard(lts, b) >= 0.75 for b in prot_ts) or any(jaccard(lts, b) >= 0.75 for b in blocked_ts)):
                rej_counts["near_dup_075"] += 1
                rejected_log.append({"id": rid, "file": r.get("_origin_file", ""), "reason": "near_dup_075"})
                continue
            key = norm(msgs[0]["content"]) + "||" + lu + "||" + norm(msgs[-1]["content"][:50])
            if key in seen_keys:
                rej_counts["duplicate_in_split"] += 1
                continue
            seen_keys.add(key)
            clean_r = {
                "record_id": rid,
                "messages": msgs,
                "language": "en",
                "source_name": src,
                "license": r.get("license", "verified"),
                "rights_status": "APPROVED",
                "category": r.get("category", "dialogue"),
                "role_tag": "en_anchor_honesty" if src == "bhondu_part11_anchors" else ("en_multiturn" if len(msgs) >= 4 else "en_human"),
            }
            kept.append(clean_r)
        return kept

    seen_te, seen_va, seen_tr = set(), set(), set()
    te_clean = clean_split(p8_te, set(), [], seen_te, is_train=False)
    te_subst = set().union(*({norm(m["content"]) for m in r["messages"] if m["role"] == "user" and len(norm(m["content"]).split()) >= 2} for r in te_clean)) if te_clean else set()
    te_ts = [tokset(" ".join(m["content"] for m in r["messages"] if m["role"] == "user")) for r in te_clean]
    te_ts = [s for s in te_ts if len(s) >= 4]

    va_clean = clean_split(p8_va, te_subst, te_ts, seen_va, is_train=False)
    va_subst = set().union(*({norm(m["content"]) for m in r["messages"] if m["role"] == "user" and len(norm(m["content"]).split()) >= 2} for r in va_clean)) if va_clean else set()
    va_ts = [tokset(" ".join(m["content"] for m in r["messages"] if m["role"] == "user")) for r in va_clean]
    va_ts = [s for s in va_ts if len(s) >= 4]

    tr_clean = clean_split(raw_train, te_subst | va_subst, te_ts + va_ts, seen_tr, is_train=True)

    for nm, rows in [("part17_en_approved_train.jsonl", tr_clean), ("part17_en_approved_val.jsonl", va_clean), ("part17_en_approved_test.jsonl", te_clean)]:
        with open(OUT_DIR / nm, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")

    manifest = {
        "manifest_version": "17.0_english_only_strict_approved",
        "language_policy": "ENGLISH_ONLY (no Roman Hinglish, no Devanagari, no mixed English-Hinglish)",
        "splits": {"train": len(tr_clean), "val": len(va_clean), "test": len(te_clean)},
        "train_by_source": dict(Counter(r["source_name"] for r in tr_clean)),
        "train_by_role": dict(Counter(r["role_tag"] for r in tr_clean)),
        "train_msg_len_dist": dict(sorted(Counter(len(r["messages"]) for r in tr_clean).items())),
        "rejection_counts": dict(rej_counts.most_common()),
        "excluded_unapproved_or_quarantined_packs": excluded_packs,
        "profanity_slur_assistant_targets_removed": rej_counts.get("profanity_or_slur_in_assistant_target", 0),
        "eval_packs": {
            "part17_en_eval_pack": len(eval_pack["scenarios"]),
            "part17_en_unseen_pack": len(unseen_pack["scenarios"]),
        },
        "rejected_slur_sample": [x for x in rejected_log if x["reason"] == "profanity_or_slur_in_assistant_target"][:10],
    }
    (OUT_DIR / "part17_en_dataset_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
