"""Part 8 Dataset Inspector — fetches live repo metadata, commit SHA, README card,
file sizes, and up to 5 real sample rows via HF datasets-server API."""

from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(BASE_DIR, "data", "part8", "inspection_cache")
os.makedirs(OUT_DIR, exist_ok=True)

DEV_RE = re.compile(r"[\u0900-\u097F]")

TARGETS = [
    # High-priority English / Multilingual (Apache-2.0 / MIT / CC0 / CC-BY-SA)
    "OpenAssistant/oasst1",
    "OpenAssistant/oasst2",
    "databricks/databricks-dolly-15k",
    "allenai/prosocial-dialog",
    "allenai/soda",
    "Anthropic/hh-rlhf",
    "HuggingFaceTB/smoltalk",
    "allenai/ai2_arc",
    "rajpurkar/squad",
    "google/boolq",
    "yoonholee/humor-greats-public-domain",
    # Top Roman Hinglish candidates (verify script, origin, license!)
    "Abhishekcr448/Hinglish-Everyday-Conversations-1M",
    "agarwalayushi/hinglish",
    "findnitai/english-to-hinglish",
    "arihantbarjatya/hinglish_conversation_uncensored",
    "one-thing/chatbot_arena_conversations_hinglish",
    "AashishKumar/chatml-hinglish-conversation-gpt4",
    "Abhisingh-18/hindi-english-codeswitch-dataset",
    "Resvand/Code-Switching_English-Hindi_Synthetic",
    "festvox/cmu_hinglish_dog",
    "raj9rthakur/synthesised-conv-hinglish",
    "BhabhaAI/Cross-Hindi-Hinglish-chat",
]


def _get(url: str, timeout: int = 20) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "bhondu-ai-part8-inspector/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="replace")


def inspect_all() -> dict:
    results = {}
    for repo in TARGETS:
        rec = {"repo_id": repo, "url": f"https://huggingface.co/datasets/{repo}", "errors": []}
        try:
            meta = json.loads(_get(f"https://huggingface.co/api/datasets/{repo}?blobs=true"))
            rec["sha"] = meta.get("sha")
            rec["gated"] = meta.get("gated", False)
            rec["downloads"] = meta.get("downloads", 0)
            card = meta.get("cardData") or {}
            rec["card_license"] = card.get("license")
            rec["card_language"] = card.get("language")
            rec["tags"] = meta.get("tags", [])
            sibs = meta.get("siblings") or []
            rec["total_bytes"] = sum((s.get("size") or 0) for s in sibs)
            rec["files"] = [{"rfilename": s.get("rfilename"), "size": s.get("size")} for s in sibs[:15]]
            rec["file_count"] = len(sibs)
        except Exception as e:
            rec["errors"].append(f"meta:{type(e).__name__}:{e}")

        try:
            rm = _get(f"https://huggingface.co/datasets/{repo}/raw/main/README.md")
            rec["readme_snippet"] = rm[:1600]
            rec["readme_len"] = len(rm)
            # Save full README for inspection
            safe = repo.replace("/", "__")
            with open(os.path.join(OUT_DIR, f"{safe}_README.md"), "w", encoding="utf-8") as f:
                f.write(rm)
        except Exception as e:
            rec["errors"].append(f"readme:{type(e).__name__}")

        # Try splits + first-rows (single call each)
        try:
            sp = json.loads(_get(f"https://datasets-server.huggingface.co/splits?dataset={urllib.parse.quote(repo)}"))
            splits = sp.get("splits", [])
            rec["splits"] = splits[:8]
            if splits:
                cfg_name = splits[0]["config"]
                spl_name = splits[0]["split"]
                fr = json.loads(
                    _get(
                        f"https://datasets-server.huggingface.co/first-rows?"
                        f"dataset={urllib.parse.quote(repo)}&config={urllib.parse.quote(cfg_name)}&split={urllib.parse.quote(spl_name)}"
                    )
                )
                rows = [x.get("row") for x in (fr.get("rows") or [])[:3]]
                rec["sample_features"] = [f.get("name") for f in (fr.get("features") or [])]
                rec["sample_rows_preview"] = [str(r)[:300] for r in rows]
                rec["sample_has_devanagari"] = any(DEV_RE.search(str(r)) for r in rows)
                rec["sample_rows_checked"] = len(fr.get("rows") or [])
        except Exception as e:
            rec["errors"].append(f"viewer:{type(e).__name__}")

        results[repo] = rec
        print(
            f"[{repo:48s}] lic={str(rec.get('card_license')):15s} "
            f"MB={rec.get('total_bytes', 0)/1e6:7.1f} dev={rec.get('sample_has_devanagari')} "
            f"feats={str(rec.get('sample_features'))[:40]} errs={rec['errors']}"
        )
        time.sleep(0.25)

    out_path = os.path.join(OUT_DIR, "inspection_summary.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({"generated_at": datetime.now(timezone.utc).isoformat(), "results": results}, f, indent=2, ensure_ascii=False)
    print(f"\n[SAVED] {out_path}")
    return results


if __name__ == "__main__":
    inspect_all()
