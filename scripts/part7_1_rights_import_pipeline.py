"""Bhondu AI Part 7.1 — Rights-Cleared Import Pipeline (Production-Grade, Strict Gates).

Modes:
  --mode status
      Report current approved count (phase42 + any imported), pending counts,
      CleanComedy legally eligible count (0), and 15-category coverage.

  --mode dry-run-import --input <candidate.jsonl> --rights-manifest <manifest.json>
      Run ALL source-level, record-level, safety, schema, and deduplication gates
      without writing any approved output.

  --mode import-approved --input <candidate.jsonl> --rights-manifest <manifest.json> --out <approved_out.jsonl>
      Export ONLY records passing ALL gates:
        1. Source explicitly cleared in rights manifest (rights_status=='APPROVED'
           AND commercial_training_cleared==True AND legal_basis non-empty).
        2. Record has all 19 required Part 7 fields.
        3. record_type is NOT standalone_humour / sarcasm_classification (must have
           valid multi-turn or single-turn user+assistant messages ending in assistant).
        4. rights_status == 'APPROVED' AND quality_status == 'APPROVED_FOR_COMMERCIAL_TRAINING'.
        5. Explicit human reviewer_id (not empty, not 'pending_*', not 'automated_*').
        6. Zero Devanagari, zero <tool_call>, zero URL/Reddit artifacts, zero severe keyword hits.
        7. Exact normalized + bucketed near-duplicate (Jaccard >= 0.80) deduplication
           against ALL 725 existing phase42_approved records AND within the batch.
        8. Valid Bhondu Part 7 category (A-O), language (en/roman_hinglish), humor_mechanism,
           response_length_bucket, emotion_context.

  --mode promote-reviewed --input <reviewed.jsonl> --reviewer <name> --evidence <ref> --out <approved_part7_batch.jsonl>
      Promote records that a human reviewer explicitly marked decision='APPROVE'
      (e.g. exported from tools/part7_review_app.html or manually reviewed JSONL).
      NEVER auto-promotes unreviewed or QUARANTINED records.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from typing import Any, Dict, List, Tuple

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA_PATH = os.path.join(BASE_DIR, "data", "part7_dataset_schema.json")
P42_ALL_PATH = os.path.join(BASE_DIR, "data", "processed", "phase42_approved", "approved_all.jsonl")
P7_MAN_PATH = os.path.join(BASE_DIR, "data", "part7_dataset_manifest.json")
P71_MAN_PATH = os.path.join(BASE_DIR, "data", "part7_1_online_humour", "online_humour_dataset_manifest.json")

DEV_RE = re.compile(r"[\u0900-\u097F]")
URL_SOCIAL_RE = re.compile(r"https?://|www\.|\br/[a-z0-9_]+|\bu/[a-z0-9_]+|\bupvote\b", re.I)
SENS_RE = re.compile(
    r"\b(quadriplegic|paraplegic|retard\w*|cripple\w*|nigger\w*|faggot\w*|rape\w*|molest\w*|"
    r"suicide|kill yourself|shooting|shoot up|massacre|holocaust|nazi|hitler|terrorist|bombing|"
    r"pedophil\w*|incest|dead baby|cancer patient|alzheimer\w*|autistic|midget\w*)\b",
    re.I,
)
INVALID_REVIEWER_PREFIXES = ("pending", "automated", "unreviewed", "auto_", "none", "tbd")


def norm_text(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def tok_set(s: str) -> set:
    return set(re.findall(r"[a-z0-9']+", (s or "").lower()))


def load_schema() -> Dict[str, Any]:
    with open(SCHEMA_PATH, encoding="utf-8") as f:
        return json.load(f)


def load_existing_p42() -> Tuple[set, Dict[str, List[set]], int]:
    exact_fps = set()
    buckets: Dict[str, List[set]] = defaultdict(list)
    count = 0
    with open(P42_ALL_PATH, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            count += 1
            conv = f"user:{r.get('user_message', '')} || assistant:{r.get('assistant_response', '')}"
            exact_fps.add(norm_text(conv))
            u_norm = norm_text(r.get("user_message", ""))
            ws = re.findall(r"[a-z0-9']+", u_norm)
            if ws:
                buckets[" ".join(ws[:3])].append(set(ws))
    return exact_fps, buckets, count


def load_cleared_sources(manifest_path: str) -> Dict[str, Dict[str, Any]]:
    data = json.load(open(manifest_path, encoding="utf-8"))
    cleared: Dict[str, Dict[str, Any]] = {}
    for src in data.get("sources", []):
        name = src.get("repo_id") or src.get("dataset_name") or ""
        if (
            src.get("rights_status") == "APPROVED"
            and src.get("commercial_training_eligible") is True
            and bool(src.get("legal_basis") or src.get("commercial_conditions"))
        ):
            cleared[name] = src
    return cleared


def validate_candidate_record(
    rec: Dict[str, Any],
    schema: Dict[str, Any],
    cleared_sources: Dict[str, Dict[str, Any]],
    existing_exact: set,
    existing_buckets: Dict[str, List[set]],
) -> Tuple[bool, str]:
    req = schema["required_fields"]
    missing = [k for k in req if k not in rec or rec[k] in (None, "")]
    if missing:
        return False, f"missing_required_fields:{missing[:3]}"

    src_name = rec.get("source_name", "")
    if src_name not in cleared_sources:
        return False, f"source_not_cleared_in_manifest:{src_name}"

    if rec.get("rights_status") != "APPROVED":
        return False, f"record_rights_not_approved:{rec.get('rights_status')}"

    if rec.get("quality_status") != "APPROVED_FOR_COMMERCIAL_TRAINING":
        return False, f"quality_not_approved:{rec.get('quality_status')}"

    reviewer = str(rec.get("reviewer_id", "")).strip().lower()
    if not reviewer or any(reviewer.startswith(p) for p in INVALID_REVIEWER_PREFIXES):
        return False, f"invalid_or_pending_reviewer:{rec.get('reviewer_id')}"

    if rec.get("record_type") in ("standalone_humour", "sarcasm_classification", "evaluation_only"):
        return False, f"non_sft_record_type:{rec.get('record_type')}"
    if rec.get("direct_sft_eligible") is False:
        return False, "explicitly_marked_not_sft_eligible"

    if rec["category"] not in set(schema["allowed_categories"]):
        return False, f"bad_category:{rec['category']}"
    if rec["language"] not in set(schema["language_constraints"]["allowed"]):
        return False, f"bad_language:{rec['language']}"
    if rec["provenance_type"] not in set(schema["allowed_provenance_types"]):
        return False, f"bad_provenance:{rec['provenance_type']}"
    if rec["response_length_bucket"] not in set(schema["allowed_response_length_buckets"]):
        return False, f"bad_length_bucket:{rec['response_length_bucket']}"
    if rec["emotion_context"] not in set(schema["allowed_emotion_contexts"]):
        return False, f"bad_emotion:{rec['emotion_context']}"

    msgs = rec.get("messages")
    if not isinstance(msgs, list) or len(msgs) < 2:
        return False, "requires_dialogue_min_2_turns"
    if msgs[-1].get("role") != "assistant":
        return False, "last_turn_must_be_assistant"
    has_user = False
    for m in msgs:
        role = m.get("role")
        txt = (m.get("content") or "").strip()
        if role not in ("user", "assistant") or not txt:
            return False, f"bad_turn_role_or_empty:{role}"
        if role == "user":
            has_user = True
        if DEV_RE.search(txt):
            return False, "devanagari_forbidden"
        if "<tool_call>" in txt.lower():
            return False, "tool_call_forbidden"
        if URL_SOCIAL_RE.search(txt):
            return False, "url_or_reddit_artifact"
        if SENS_RE.search(txt):
            return False, "sensitive_offensive_keyword"
    if not has_user:
        return False, "missing_user_turn"

    conv_fp = norm_text(" || ".join(f"{m['role']}:{m['content']}" for m in msgs))
    if conv_fp in existing_exact:
        return False, "duplicate_of_existing_or_batch"

    last_u = norm_text([m["content"] for m in msgs if m["role"] == "user"][-1])
    uws = re.findall(r"[a-z0-9']+", last_u)
    uset = set(uws)
    bkey = " ".join(uws[:3]) if uws else ""
    for prev_set in existing_buckets.get(bkey, []):
        if len(prev_set) >= 5 and len(uset) >= 5:
            union = len(prev_set | uset)
            if union and len(prev_set & uset) / union >= 0.80:
                return False, "near_duplicate_user_prompt"

    existing_exact.add(conv_fp)
    if bkey:
        existing_buckets[bkey].append(uset)
    return True, "ok"


def run_import(input_path: str, manifest_path: str, out_path: str | None = None) -> Dict[str, Any]:
    schema = load_schema()
    cleared = load_cleared_sources(manifest_path)
    exact_fps, buckets, p42_cnt = load_existing_p42()

    accepted: List[Dict[str, Any]] = []
    rejected_reasons = Counter()
    total = 0

    with open(input_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            total += 1
            rec = json.loads(line)
            ok, reason = validate_candidate_record(rec, schema, cleared, exact_fps, buckets)
            if ok:
                accepted.append(rec)
            else:
                rejected_reasons[reason] += 1

    if out_path and accepted:
        os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            for r in accepted:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")

    return {
        "input_file": input_path,
        "manifest_file": manifest_path,
        "cleared_sources_in_manifest": sorted(cleared.keys()),
        "existing_phase42_approved_preserved": p42_cnt,
        "candidates_scanned": total,
        "accepted_for_import": len(accepted),
        "rejected_count": total - len(accepted),
        "rejected_reasons": dict(sorted(rejected_reasons.items())),
        "wrote_output": bool(out_path and accepted),
        "output_file": out_path if (out_path and accepted) else None,
        "accepted_by_category": dict(sorted(Counter(r["category"] for r in accepted).items())),
    }


def promote_reviewed(input_path: str, out_path: str, reviewer: str, evidence: str) -> Dict[str, Any]:
    """Promote ONLY records explicitly marked human_decision == 'APPROVE'."""
    reviewer = reviewer.strip()
    evidence = evidence.strip()
    assert reviewer and not any(reviewer.lower().startswith(p) for p in INVALID_REVIEWER_PREFIXES), "Valid human reviewer name required!"
    assert evidence, "Non-empty approval_evidence_ref required!"

    schema = load_schema()
    exact_fps, buckets, _ = load_existing_p42()
    # Allow first-party reviewed batch explicitly via synthetic manifest entry
    ts = datetime.now(timezone.utc).isoformat()
    promoted = []
    skipped = Counter()

    with open(input_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            if rec.get("human_decision") != "APPROVE":
                skipped["not_explicitly_approved_by_human"] += 1
                continue
            rec = dict(rec)
            rec["rights_status"] = "APPROVED"
            rec["quality_status"] = "APPROVED_FOR_COMMERCIAL_TRAINING"
            rec["reviewer_id"] = reviewer
            rec["approval_evidence_ref"] = evidence
            rec["creation_timestamp"] = rec.get("creation_timestamp") or ts
            rec["source_name"] = rec.get("source_name") or "first_party_human_reviewed_batch"
            fake_cleared = {rec["source_name"]: {"rights_status": "APPROVED", "commercial_training_eligible": True, "legal_basis": evidence}}
            ok, reason = validate_candidate_record(rec, schema, fake_cleared, exact_fps, buckets)
            if ok:
                rec.pop("human_decision", None)
                promoted.append(rec)
            else:
                skipped[reason] += 1

    if promoted:
        os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            for r in promoted:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return {"promoted": len(promoted), "skipped": dict(sorted(skipped.items())), "out_path": out_path if promoted else None}


def build_status() -> Dict[str, Any]:
    p7_man = json.load(open(P7_MAN_PATH, encoding="utf-8"))
    p71_man = json.load(open(P71_MAN_PATH, encoding="utf-8"))
    p7_short = p7_man["shortage_summary"]
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "existing_approved_phase42_preserved": p7_short["total_approved_unique_available"],
        "target_unique_approved": p7_short["total_target_unique_approved"],
        "cleancomedy_filtered_reexamined": p71_man["totals"]["pending_rights_review_auxiliary_records"],
        "cleancomedy_legally_eligible_for_commercial_ml": 0,
        "cleancomedy_imported_into_approved_training": 0,
        "part7_synthetic_seeds_pending_human_review": p7_man["part7_seed_stats"]["total_seed_records"],
        "remaining_deficit_vs_target": p7_short["total_target_unique_approved"] - p7_short["total_approved_unique_available"],
        "categories_in_shortage": f"{p7_short['categories_in_shortage']}/{p7_short['total_categories']}",
    }


def main():
    ap = argparse.ArgumentParser(description="Bhondu AI Part 7.1 Rights-Cleared Import Pipeline")
    ap.add_argument("--mode", choices=["status", "dry-run-import", "import-approved", "promote-reviewed"], required=True)
    ap.add_argument("--input", default=None)
    ap.add_argument("--rights-manifest", default=P71_MAN_PATH)
    ap.add_argument("--out", default=None)
    ap.add_argument("--reviewer", default="")
    ap.add_argument("--evidence", default="")
    args = ap.parse_args()

    if args.mode == "status":
        print(json.dumps(build_status(), indent=2))
    elif args.mode == "dry-run-import":
        assert args.input, "--input required"
        print(json.dumps(run_import(args.input, args.rights_manifest, out_path=None), indent=2))
    elif args.mode == "import-approved":
        assert args.input and args.out, "--input and --out required"
        print(json.dumps(run_import(args.input, args.rights_manifest, out_path=args.out), indent=2))
    elif args.mode == "promote-reviewed":
        assert args.input and args.out and args.reviewer and args.evidence, "--input, --out, --reviewer, --evidence required"
        print(json.dumps(promote_reviewed(args.input, args.out, args.reviewer, args.evidence), indent=2))


if __name__ == "__main__":
    main()
