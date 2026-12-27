"""Part 8 Autonomous Hugging Face Dataset Discovery across all 7 categories (A-G).

Uses public HF Hub REST API with polite retry/backoff and local caching.
Never fabricates results; records exact repo ID, commit sha, declared license,
downloads, tags, languages, and discovery category.
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Any, Dict, List

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(BASE_DIR, "data", "part8")
CACHE_PATH = os.path.join(OUT_DIR, "discovered_datasets.json")
os.makedirs(OUT_DIR, exist_ok=True)

CATEGORY_QUERIES: Dict[str, List[str]] = {
    "A_general_conversation": [
        "everyday conversations",
        "multi-turn dialogue",
        "casual conversation",
        "oasst1",
        "soda dialogue",
    ],
    "B_instruction_following": [
        "dolly-15k",
        "no_robots",
        "smoltalk",
        "tulu-3-sft",
        "instruction response apache",
    ],
    "C_factual_qa": [
        "sciq",
        "openbookqa",
        "ai2_arc",
        "science explanations qa",
        "general knowledge qa",
    ],
    "D_casual_personality_humour": [
        "public domain humor",
        "friendly banter",
        "witty conversation",
        "humorous dialogue",
        "comedy dialogue",
    ],
    "E_roman_hinglish_indian": [
        "hinglish",
        "hinglish conversation",
        "hinglish chat",
        "roman hindi",
        "hindi english code switch",
        "indian conversation",
    ],
    "F_long_form_responses": [
        "detailed explanations",
        "step by step explanation",
        "long form qa",
        "oasst2",
    ],
    "G_safety_and_boundaries": [
        "prosocial-dialog",
        "empathetic dialogues",
        "safe conversation boundaries",
        "hh-rlhf",
    ],
}

CURATED_CHECK_REPOS = [
    "OpenAssistant/oasst1",
    "OpenAssistant/oasst2",
    "databricks/databricks-dolly-15k",
    "HuggingFaceH4/no_robots",
    "HuggingFaceTB/smoltalk",
    "allenai/soda",
    "allenai/prosocial-dialog",
    "allenai/sciq",
    "allenai/openbookqa",
    "allenai/ai2_arc",
    "rajpurkar/squad",
    "google/boolq",
    "yoonholee/humor-greats-public-domain",
    "findnitai/english-to-hinglish",
    "Abhishekcr448/Hinglish-Everyday-Conversations-1M",
    "rohitnagarkoti/hinglish-conversations",
    "rv2302/hinglish-chatbot",
    "Hinglish-NLP/hinglish-conversations",
    "ai4bharat/BPCC",
    "allenai/tulu-3-sft-mixture",
    "tatsu-lab/alpaca",
    "Open-Orca/OpenOrca",
]


def _fetch_json(url: str, retries: int = 3, backoff: float = 1.5) -> Any:
    last_err = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "bhondu-ai-part8-discovery/1.0"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            last_err = e
            if e.code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                time.sleep(backoff * (attempt + 1))
                continue
            raise
        except Exception as e:
            last_err = e
            if attempt < retries - 1:
                time.sleep(backoff * (attempt + 1))
                continue
            raise
    raise last_err  # type: ignore[misc]


def discover(limit_per_query: int = 8) -> Dict[str, Any]:
    found: Dict[str, Dict[str, Any]] = {}
    query_log: List[Dict[str, Any]] = []

    for cat, queries in CATEGORY_QUERIES.items():
        for q in queries:
            url = (
                f"https://huggingface.co/api/datasets?search={urllib.parse.quote(q)}"
                f"&sort=downloads&direction=-1&limit={limit_per_query}"
            )
            try:
                rows = _fetch_json(url)
                query_log.append({"category": cat, "query": q, "hits": len(rows), "error": None})
                for r in rows:
                    rid = r.get("id")
                    if not rid:
                        continue
                    tags = r.get("tags") or []
                    lics = [t.split(":", 1)[1] for t in tags if t.startswith("license:")]
                    langs = [t.split(":", 1)[1] for t in tags if t.startswith("language:")]
                    entry = found.setdefault(
                        rid,
                        {
                            "repo_id": rid,
                            "url": f"https://huggingface.co/datasets/{rid}",
                            "sha": r.get("sha"),
                            "downloads": r.get("downloads", 0),
                            "likes": r.get("likes", 0),
                            "gated": r.get("gated", False),
                            "private": r.get("private", False),
                            "declared_licenses": lics,
                            "languages": langs,
                            "discovery_categories": [],
                            "matched_queries": [],
                        },
                    )
                    if cat not in entry["discovery_categories"]:
                        entry["discovery_categories"].append(cat)
                    if q not in entry["matched_queries"]:
                        entry["matched_queries"].append(q)
            except Exception as e:
                query_log.append({"category": cat, "query": q, "hits": 0, "error": f"{type(e).__name__}: {e}"})
            time.sleep(0.15)

    # Also verify curated well-known repos explicitly
    curated_status = []
    for rid in CURATED_CHECK_REPOS:
        if rid in found:
            curated_status.append({"repo_id": rid, "status": "already_found"})
            continue
        try:
            m = _fetch_json(f"https://huggingface.co/api/datasets/{rid}")
            tags = m.get("tags") or []
            card = m.get("cardData") or {}
            lic = card.get("license")
            lics = [lic] if isinstance(lic, str) else (lic or [t.split(":", 1)[1] for t in tags if t.startswith("license:")])
            langs = [t.split(":", 1)[1] for t in tags if t.startswith("language:")]
            found[rid] = {
                "repo_id": rid,
                "url": f"https://huggingface.co/datasets/{rid}",
                "sha": m.get("sha"),
                "downloads": m.get("downloads", 0),
                "likes": m.get("likes", 0),
                "gated": m.get("gated", False),
                "private": m.get("private", False),
                "declared_licenses": lics,
                "languages": langs,
                "discovery_categories": ["curated_probe"],
                "matched_queries": ["curated_probe"],
            }
            curated_status.append({"repo_id": rid, "status": "verified_exists"})
        except Exception as e:
            curated_status.append({"repo_id": rid, "status": f"unavailable:{type(e).__name__}"})

    # Rank summary
    ranked = sorted(found.values(), key=lambda x: x.get("downloads") or 0, reverse=True)
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_unique_datasets_discovered": len(ranked),
        "queries_executed": len(query_log),
        "query_errors": sum(1 for q in query_log if q["error"]),
        "query_log": query_log,
        "curated_probe_status": curated_status,
        "datasets": ranked,
    }
    with open(CACHE_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    print(f"[SAVED] {CACHE_PATH} | unique_datasets={len(ranked)} | queries={len(query_log)} | errors={payload['query_errors']}")
    print("Top 15 Hinglish/Indian discoveries:")
    for d in ranked:
        if "E_roman_hinglish_indian" in d["discovery_categories"] or "hinglish" in d["repo_id"].lower():
            print(f"  - {d['repo_id']} | dl={d['downloads']} | lic={d['declared_licenses']} | langs={d['languages']}")
    print("Top 15 non-Hinglish high-download discoveries:")
    for d in [x for x in ranked if "E_roman_hinglish_indian" not in x["discovery_categories"]][:15]:
        print(f"  - {d['repo_id']} | dl={d['downloads']} | lic={d['declared_licenses']} | cats={d['discovery_categories']}")
    return payload


if __name__ == "__main__":
    discover()
