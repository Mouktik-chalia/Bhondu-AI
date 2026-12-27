"""Part 8 Exact + Bucketed Near-Duplicate Deduplication & Zero-Leakage Audit."""

from __future__ import annotations

import re
from collections import defaultdict
from typing import Any, Dict, List, Set, Tuple


def norm_text(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def tok_set(s: str) -> Set[str]:
    return set(re.findall(r"[a-z0-9']+", (s or "").lower()))


def deduplicate_records(records: List[Dict[str, Any]], near_jaccard: float = 0.85) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    seen_exact: Set[str] = set()
    buckets: Dict[str, List[Set[str]]] = defaultdict(list)
    kept: List[Dict[str, Any]] = []
    exact_dups = 0
    near_dups = 0

    for rec in records:
        msgs = rec["messages"]
        fp = norm_text(" || ".join(f"{m['role']}:{m['content']}" for m in msgs))
        if fp in seen_exact:
            exact_dups += 1
            continue
        last_u = norm_text([m["content"] for m in msgs if m["role"] == "user"][-1])
        ws = re.findall(r"[a-z0-9']+", last_u)
        uset = set(ws)
        bkey = " ".join(ws[:4]) if len(ws) >= 4 else " ".join(ws[:2])
        is_nd = False
        if len(uset) >= 6 and bkey:
            for ps in buckets[bkey]:
                if len(ps) >= 6:
                    u = len(ps | uset)
                    if u and (len(ps & uset) / u) >= near_jaccard:
                        is_nd = True
                        break
        if is_nd:
            near_dups += 1
            continue
        seen_exact.add(fp)
        if bkey and len(uset) >= 6:
            buckets[bkey].append(uset)
        kept.append(rec)

    return kept, {"input": len(records), "kept": len(kept), "exact_dups_dropped": exact_dups, "near_dups_dropped": near_dups}


def audit_split_leakage(splits: Dict[str, List[Dict[str, Any]]]) -> Dict[str, int]:
    fps = {
        name: {norm_text(" || ".join(m["content"] for m in r["messages"])) for r in items}
        for name, items in splits.items()
    }
    return {
        "train_val_overlap": len(fps.get("train", set()) & fps.get("val", set())),
        "train_test_overlap": len(fps.get("train", set()) & fps.get("test", set())),
        "val_test_overlap": len(fps.get("val", set()) & fps.get("test", set())),
    }
