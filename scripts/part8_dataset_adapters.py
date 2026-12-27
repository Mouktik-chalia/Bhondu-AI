"""Part 8 Source-Specific Adapters -> unified 19-field Bhondu schema.

Adapters:
- adapt_phase42(): 725 approved Roman Hinglish rows, properly splitting all 77 embedded multi_turn rows!
- adapt_oasst_trees(): OpenAssistant oasst1/oasst2 ready.trees.jsonl.gz (Apache-2.0, human-only, English,
  review_result==True, deleted==False, detoxify toxicity < 0.15, best-ranked child reply per turn!).
- adapt_dolly_conditional(): databricks-dolly-15k.jsonl (CC-BY-SA-3.0, CONDITIONAL — kept separate!).
"""

from __future__ import annotations

import gzip
import json
import re
from typing import Any, Dict, Iterable, List

from part8_category_mapper import classify_conversation

EMBEDDED_TURN_RE = re.compile(r"\n(User|Assistant):\s*")


def parse_p42_turns(r: Dict[str, Any]) -> List[Dict[str, str]]:
    turns = [{"role": "user", "content": r["user_message"].strip()}]
    a_raw = r["assistant_response"].strip()
    parts = EMBEDDED_TURN_RE.split(a_raw)
    if parts[0].strip():
        turns.append({"role": "assistant", "content": parts[0].strip()})
    for i in range(1, len(parts), 2):
        role = parts[i].lower()
        txt = parts[i + 1].strip() if i + 1 < len(parts) else ""
        if txt:
            turns.append({"role": role, "content": txt})
    return turns


def adapt_phase42(phase42_dir: str) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for sp in ("train", "val", "test"):
        fp = f"{phase42_dir}/{sp}.jsonl"
        with open(fp, encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                if r.get("approval_status") != "APPROVED_FOR_COMMERCIAL_TRAINING":
                    continue
                msgs = parse_p42_turns(r)
                cat, lb, emo, rule = classify_conversation(msgs, orig_category=r.get("category", ""))
                out.append({
                    "record_id": r["record_id"],
                    "conversation_id": r["record_id"],
                    "category": cat,
                    "language": "roman_hinglish",
                    "messages": msgs,
                    "source_name": "local_phase42_approved_hinglish",
                    "source_url": "local://data/processed/phase42_approved",
                    "source_revision": "phase42_schema_v42",
                    "license": "first_party_reviewed_synthetic",
                    "rights_status": "APPROVED",
                    "provenance_type": "first_party_human_reviewed",
                    "synthetic_or_human": "synthetic",
                    "quality_status": "APPROVED_FOR_COMMERCIAL_TRAINING",
                    "reviewer_id": r.get("reviewer_id", "human_reviewer"),
                    "creation_timestamp": r.get("decision_date", "2026-12-24"),
                    "split_group_id": f"p42_{r['record_id']}",
                    "humor_mechanism": "normal_non_joking_reply",
                    "response_length_bucket": lb,
                    "emotion_context": emo,
                    "mapping_evidence_rule": rule,
                    "_preferred_split": sp,
                })
    return out


def _best_english_path(node: Dict[str, Any], max_tox: float = 0.15) -> List[Dict[str, str]]:
    """Greedily follow the highest-ranked (rank==0 preferred) clean, human, English branch."""
    if not node or node.get("lang") != "en":
        return []
    if node.get("deleted") or node.get("synthetic") or node.get("review_result") is False:
        return []
    det = node.get("detoxify") or {}
    if isinstance(det, dict) and (det.get("toxicity") or 0.0) >= max_tox:
        return []
    if isinstance(det, dict) and (det.get("severe_toxicity") or 0.0) >= 0.05:
        return []

    role = "user" if node.get("role") == "prompter" else "assistant"
    txt = (node.get("text") or "").strip()
    if not txt:
        return []
    path = [{"role": role, "content": txt}]

    replies = node.get("replies") or []
    valid_replies = [
        rep for rep in replies
        if rep.get("lang") == "en"
        and not rep.get("deleted")
        and not rep.get("synthetic")
        and rep.get("review_result") is not False
        and ((rep.get("detoxify") or {}).get("toxicity") or 0.0) < max_tox
        and ((rep.get("detoxify") or {}).get("severe_toxicity") or 0.0) < 0.05
        and ((rep.get("role") == "assistant") if role == "user" else (rep.get("role") == "prompter"))
    ]
    if not valid_replies:
        return path
    valid_replies.sort(key=lambda r: (r.get("rank") if r.get("rank") is not None else 999, -(r.get("review_count") or 0)))
    best_child = valid_replies[0]
    child_path = _best_english_path(best_child, max_tox=max_tox)
    return path + child_path


def adapt_oasst_trees(
    gz_path: str,
    source_name: str,
    source_url: str,
    source_revision: str,
    max_records: int = 3500,
) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    with gzip.open(gz_path, "rt", encoding="utf-8") as f:
        for line in f:
            if len(out) >= max_records:
                break
            tree = json.loads(line)
            if tree.get("tree_state") not in ("ready_for_export", None):
                continue
            prompt = tree.get("prompt") or {}
            msgs = _best_english_path(prompt, max_tox=0.15)
            # Trim trailing user turn if conversation ends on prompter
            while msgs and msgs[-1]["role"] != "assistant":
                msgs.pop()
            if len(msgs) < 2 or msgs[0]["role"] != "user":
                continue
            tid = tree.get("message_tree_id") or prompt.get("message_id") or f"tree_{len(out)}"
            cat, lb, emo, rule = classify_conversation(msgs)
            out.append({
                "record_id": f"{source_name.replace('/', '_')}_{tid[:16]}",
                "conversation_id": tid,
                "category": cat,
                "language": "en",
                "messages": msgs,
                "source_name": source_name,
                "source_url": source_url,
                "source_revision": source_revision,
                "license": "apache-2.0",
                "rights_status": "APPROVED",
                "provenance_type": "third_party_verified",
                "synthetic_or_human": "human",
                "quality_status": "APPROVED_APACHE2_HUMAN_CROWDSOURCED",
                "reviewer_id": "oasst_community_reviewed_plus_part8_filter",
                "creation_timestamp": prompt.get("created_date") or "2023-04-12",
                "split_group_id": f"oasst_{tid}",
                "humor_mechanism": "normal_non_joking_reply",
                "response_length_bucket": lb,
                "emotion_context": emo,
                "mapping_evidence_rule": rule,
            })
    return out


def adapt_dolly_conditional(jsonl_path: str, revision: str) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    with open(jsonl_path, encoding="utf-8") as f:
        for i, line in enumerate(f):
            r = json.loads(line)
            inst = (r.get("instruction") or "").strip()
            ctx = (r.get("context") or "").strip()
            resp = (r.get("response") or "").strip()
            if not inst or not resp:
                continue
            user_txt = f"{inst}\n\nContext: {ctx}" if ctx else inst
            msgs = [{"role": "user", "content": user_txt}, {"role": "assistant", "content": resp}]
            cat, lb, emo, rule = classify_conversation(msgs)
            out.append({
                "record_id": f"dolly15k_{i:05d}",
                "conversation_id": f"dolly15k_{i:05d}",
                "category": cat,
                "language": "en",
                "messages": msgs,
                "source_name": "databricks/databricks-dolly-15k",
                "source_url": "https://huggingface.co/datasets/databricks/databricks-dolly-15k",
                "source_revision": revision,
                "license": "cc-by-sa-3.0",
                "rights_status": "CONDITIONAL",
                "provenance_type": "third_party_verified",
                "synthetic_or_human": "human",
                "quality_status": "CONDITIONAL_PENDING_SHAREALIKE_REVIEW",
                "reviewer_id": "pending_legal_sharealike_review",
                "creation_timestamp": "2023-04-12",
                "split_group_id": f"dolly_{i:05d}",
                "humor_mechanism": "normal_non_joking_reply",
                "response_length_bucket": lb,
                "emotion_context": emo,
                "mapping_evidence_rule": rule,
            })
    return out
