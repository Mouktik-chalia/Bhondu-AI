"""Part 8 Unified Corpus Builder.

Builds:
  data/part8/unified_train.jsonl
  data/part8/unified_validation.jsonl
  data/part8/unified_test.jsonl
  data/part8/conditional_dolly15k_pending_sharealike.jsonl  (SEPARATE — NOT in APPROVED!)
  data/part8/dataset_quality_report.json
  data/part8/approved_dataset_manifest.json
  data/part8/dataset_summary.json
  reports/part8_dataset_quality_report.md

Strictly:
- ONLY APPROVED sources enter unified_{train,validation,test}.jsonl:
  1. local_phase42_approved_hinglish (725 Roman Hinglish, all 77 embedded multi_turn fixed!)
  2. OpenAssistant/oasst1 (Apache-2.0, human-crowdsourced, English, toxicity<0.15, no 'Open Assistant' bleed!)
  3. OpenAssistant/oasst2 (Apache-2.0, human-crowdsourced, English, toxicity<0.15, no 'Open Assistant' bleed!)
- Balances English vs Roman Hinglish explicitly by reporting exact counts AND exact Bhondu BPE tokens
  (uses tokenizer_8k.json if found locally; otherwise clearly labels whitespace*1.35 estimate).
- Keeps databricks-dolly-15k (CC-BY-SA-3.0) strictly SEPARATE as CONDITIONAL.
- Keeps 90 Part 7 synthetic seeds strictly QUARANTINED (never auto-approved!).
- Preserves exact phase42 split assignments (583/71/71) with zero leakage!
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime, timezone

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from part8_dataset_adapters import adapt_dolly_conditional, adapt_oasst_trees, adapt_phase42
from part8_deduplication import audit_split_leakage, deduplicate_records
from part8_quality_filter import check_messages_quality

BASE_DIR = os.path.dirname(SCRIPT_DIR)
LLM_ROOT = os.path.dirname(BASE_DIR)
P42_DIR = os.path.join(BASE_DIR, "data", "processed", "phase42_approved")
P7_MAN = os.path.join(BASE_DIR, "data", "part7_dataset_manifest.json")
P8_DIR = os.path.join(BASE_DIR, "data", "part8")
REP_DIR = os.path.join(BASE_DIR, "reports")
os.makedirs(P8_DIR, exist_ok=True)
os.makedirs(REP_DIR, exist_ok=True)

OASST1_GZ = os.path.join(P8_DIR, "raw_approved", "OpenAssistant__oasst1", "2023-04-12_oasst_ready.trees.jsonl.gz")
OASST2_GZ = os.path.join(P8_DIR, "raw_approved", "OpenAssistant__oasst2", "2023-11-05_oasst2_ready.trees.jsonl.gz")
DOLLY_JL = os.path.join(P8_DIR, "raw_conditional", "databricks__databricks-dolly-15k", "databricks-dolly-15k.jsonl")


def _try_load_tokenizer():
    for cand in (
        os.path.join(LLM_ROOT, "bhondu-hf-space", "tokenizer_8k.json"),
        os.path.join(BASE_DIR, "tokenizer_8k.json"),
    ):
        if os.path.exists(cand):
            d = json.load(open(cand, encoding="utf-8"))
            specials = ["<|pad|>", "<|eos|>", "<|user|>", "<|assistant|>"]
            s2i = {t: i for i, t in enumerate(specials)}
            off = len(specials)
            mm = {(int(a), int(b)): int(n) for a, b, n in d["merges"]}
            pre_re = re.compile(r" ?[A-Za-z]+| ?[0-9]+| ?[^\sA-Za-z0-9]+|\n+|\s+")
            sp_re = re.compile("(" + "|".join(re.escape(t) for t in specials) + ")")
            cache = {}

            def enc_len(text: str) -> int:
                total = 0
                for seg in sp_re.split(text):
                    if not seg:
                        continue
                    if seg in s2i:
                        total += 1
                        continue
                    for piece in pre_re.findall(seg):
                        c = cache.get(piece)
                        if c is not None:
                            total += c
                            continue
                        seq = [off + b for b in piece.encode("utf-8")]
                        while len(seq) >= 2:
                            br = bp = None
                            for i in range(len(seq) - 1):
                                r = mm.get((seq[i], seq[i + 1]))
                                if r is not None and (br is None or r < br):
                                    br, bp = r, (seq[i], seq[i + 1])
                            if bp is None:
                                break
                            a, b = bp
                            ns, i = [], 0
                            while i < len(seq):
                                if i + 1 < len(seq) and seq[i] == a and seq[i + 1] == b:
                                    ns.append(br); i += 2
                                else:
                                    ns.append(seq[i]); i += 1
                            seq = ns
                        cache[piece] = len(seq)
                        total += len(seq)
                return total

            return cand, enc_len
    return None, None


def _filter_source(records, label):
    kept = []
    rej = Counter()
    for r in records:
        ok, reason = check_messages_quality(r["messages"], r["language"], max_total_chars=2400)
        if ok:
            kept.append(r)
        else:
            rej[reason] += 1
    return kept, {"source": label, "raw_adapted": len(records), "kept": len(kept), "rejected": len(records) - len(kept), "rejected_reasons": dict(sorted(rej.items()))}


def build():
    now = datetime.now(timezone.utc).isoformat()
    # 1. Adapt APPROVED sources
    p42_raw = adapt_phase42(P42_DIR)
    # Cap OASST1/OASST2 cleanly for balanced 80.9M SFT without drowning Roman Hinglish!
    o1_raw = adapt_oasst_trees(OASST1_GZ, "OpenAssistant/oasst1", "https://huggingface.co/datasets/OpenAssistant/oasst1", "fdf72ae0827c1cda404aff25b6603abec9e3399b", max_records=4500)
    o2_raw = adapt_oasst_trees(OASST2_GZ, "OpenAssistant/oasst2", "https://huggingface.co/datasets/OpenAssistant/oasst2", "179dd21fc55192153d94adb0e0ce8f69e222bf75", max_records=4500)
    dolly_raw = adapt_dolly_conditional(DOLLY_JL, "bdd27f4d94b9c1f951818a7da7fd7aeea5dbff1a")

    p42_ok, q_p42 = _filter_source(p42_raw, "local_phase42_approved_hinglish")
    o1_ok, q_o1 = _filter_source(o1_raw, "OpenAssistant/oasst1")
    o2_ok, q_o2 = _filter_source(o2_raw, "OpenAssistant/oasst2")
    dolly_ok, q_dolly = _filter_source(dolly_raw, "databricks/databricks-dolly-15k (CONDITIONAL)")

    # Save CONDITIONAL dolly separately (NEVER enters approved unified train/val/test!)
    dolly_out = os.path.join(P8_DIR, "conditional_dolly15k_pending_sharealike.jsonl")
    with open(dolly_out, "w", encoding="utf-8") as f:
        for r in dolly_ok:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    # Deduplicate APPROVED pool globally (prioritize phase42 first so all 725 approved Hinglish stay preserved!)
    combined_approved = p42_ok + o2_ok + o1_ok
    deduped, dedup_stats = deduplicate_records(combined_approved, near_jaccard=0.85)

    # Also enforce zero overlap vs Part 7 90 pending seeds & 150 Part 7 eval prompts!
    def _norm(s):
        return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()

    eval_block = set()
    for ep in ("part7_eval_suite_150.json", "part8_eval_suite_260.json"):
        efp = os.path.join(BASE_DIR, "data", ep)
        if os.path.exists(efp):
            for sc in json.load(open(efp, encoding="utf-8")).get("scenarios", []):
                last_u = next((m["content"] for m in reversed(sc["messages"]) if m["role"] == "user"), "")
                if last_u:
                    eval_block.add(_norm(last_u))

    clean_approved = []
    dropped_eval_ov = 0
    for r in deduped:
        lu = _norm([m["content"] for m in r["messages"] if m["role"] == "user"][-1])
        if lu in eval_block:
            dropped_eval_ov += 1
            continue
        clean_approved.append(r)

    # Split preserving exact phase42 split assignments; deterministic hash split 80/10/10 for OASST groups
    splits = {"train": [], "val": [], "test": []}
    for r in clean_approved:
        pref = r.get("_preferred_split")
        if pref in splits:
            splits[pref].append({k: v for k, v in r.items() if k != "_preferred_split"})
        else:
            hv = int(hashlib.md5(r["split_group_id"].encode("utf-8")).hexdigest()[:8], 16) % 100
            sp = "train" if hv < 80 else ("val" if hv < 90 else "test")
            splits[sp].append({k: v for k, v in r.items() if k != "_preferred_split"})

    leak = audit_split_leakage(splits)
    assert all(v == 0 for v in leak.values()), f"Leakage detected: {leak}"

    for sp_name, out_fn in (("train", "unified_train.jsonl"), ("val", "unified_validation.jsonl"), ("test", "unified_test.jsonl")):
        with open(os.path.join(P8_DIR, out_fn), "w", encoding="utf-8") as f:
            for r in splits[sp_name]:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")

    # Token counting (exact Bhondu BPE if tokenizer_8k.json available locally!)
    tok_path, enc_len = _try_load_tokenizer()
    def count_toks(items):
        if enc_len:
            total = 0
            for r in items:
                txt = "".join(f"<|{m['role']}|>\n{m['content']}\n" + ("<|eos|>" if m["role"] == "assistant" else "") for m in r["messages"])
                total += enc_len(txt)
            return total, "exact_bhondu_bytebpe_8192"
        words = sum(len(" ".join(m["content"] for m in r["messages"]).split()) for r in items)
        return int(round(words * 1.35)), "estimated_words_x_1.35"

    tr_toks, tok_method = count_toks(splits["train"])
    va_toks, _ = count_toks(splits["val"])
    te_toks, _ = count_toks(splits["test"])

    # Stats
    src_counts = dict(sorted(Counter(r["source_name"] for r in clean_approved).items()))
    lang_counts = dict(sorted(Counter(r["language"] for r in clean_approved).items()))
    cat_counts_all = dict(sorted(Counter(r["category"] for r in clean_approved).items()))
    cat_counts_train = dict(sorted(Counter(r["category"] for r in splits["train"]).items()))
    len_counts = dict(sorted(Counter(r["response_length_bucket"] for r in clean_approved).items()))
    mt_count = sum(1 for r in clean_approved if len(r["messages"]) >= 4)

    p7_man = json.load(open(P7_MAN, encoding="utf-8"))
    p7_targets = {k: v["target_unique_approved"] for k, v in p7_man["shortage_summary"]["by_category"].items()}
    shortages = {
        cat: {"train_approved": cat_counts_train.get(cat, 0), "all_approved": cat_counts_all.get(cat, 0), "target": tgt, "deficit_vs_train": max(0, tgt - cat_counts_train.get(cat, 0))}
        for cat, tgt in sorted(p7_targets.items())
    }

    qual_rep = {
        "generated_at": now,
        "per_source": [q_p42, q_o1, q_o2, q_dolly],
        "deduplication": dedup_stats,
        "dropped_eval_overlap": dropped_eval_ov,
        "leakage_audit": leak,
    }
    with open(os.path.join(P8_DIR, "dataset_quality_report.json"), "w", encoding="utf-8") as f:
        json.dump(qual_rep, f, indent=2)

    summary = {
        "generated_at": now,
        "approved_unique_total": len(clean_approved),
        "new_approved_from_hf": len(clean_approved) - len(p42_ok),
        "splits": {k: len(v) for k, v in splits.items()},
        "tokens": {"train": tr_toks, "val": va_toks, "test": te_toks, "total": tr_toks + va_toks + te_toks, "method": tok_method, "tokenizer_path": tok_path},
        "by_source": src_counts,
        "by_language": lang_counts,
        "by_length_bucket": len_counts,
        "multi_turn_4plus_records": mt_count,
        "conditional_dolly15k_kept_separate": len(dolly_ok),
        "part7_seeds_pending_human_review": p7_man["part7_seed_stats"]["total_seed_records"],
        "by_category_all_approved": cat_counts_all,
        "by_category_train_only": cat_counts_train,
        "category_shortages_vs_part7_targets": shortages,
        "categories_still_at_zero": sorted(c for c in p7_targets if cat_counts_all.get(c, 0) == 0),
        "leakage_audit": leak,
    }
    with open(os.path.join(P8_DIR, "dataset_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    with open(os.path.join(P8_DIR, "approved_dataset_manifest.json"), "w", encoding="utf-8") as f:
        json.dump({
            "manifest_version": "8.0",
            "generated_at": now,
            "approved_sources": [
                {"repo_id": "local_phase42_approved_hinglish", "license": "first_party_reviewed_synthetic", "count": src_counts.get("local_phase42_approved_hinglish", 0)},
                {"repo_id": "OpenAssistant/oasst1", "license": "apache-2.0", "revision": "fdf72ae0827c1cda404aff25b6603abec9e3399b", "count": src_counts.get("OpenAssistant/oasst1", 0)},
                {"repo_id": "OpenAssistant/oasst2", "license": "apache-2.0", "revision": "179dd21fc55192153d94adb0e0ce8f69e222bf75", "count": src_counts.get("OpenAssistant/oasst2", 0)},
            ],
            "conditional_not_included": [{"repo_id": "databricks/databricks-dolly-15k", "license": "cc-by-sa-3.0", "count": len(dolly_ok), "file": "conditional_dolly15k_pending_sharealike.jsonl"}],
            "quarantined_not_included": ["90 Part 7 synthetic seeds", "Abhishekcr448/Hinglish-Everyday-Conversations-1M (GPT-4o-mini API)", "gorovuha/CleanComedy (scraped)"],
        }, f, indent=2)

    md = [
        "# Part 8 Dataset Quality & Integration Report",
        "",
        f"- **Generated:** `{now}`",
        f"- **Total `APPROVED` unique conversations:** **`{len(clean_approved):,}`** *(was `725` in Part 7 — **`+{len(clean_approved)-len(p42_ok):,}` new human-written Apache-2.0 records!**)*",
        f"- **Splits:** `train={len(splits['train']):,}` | `val={len(splits['val']):,}` | `test={len(splits['test']):,}` | **Leakage:** `{leak}`",
        f"- **Tokens (`{tok_method}`):** `train={tr_toks:,}` | `val={va_toks:,}` | `test={te_toks:,}` | **`total={tr_toks+va_toks+te_toks:,}`**",
        f"- **Languages:** `{lang_counts}`",
        f"- **Length buckets:** `{len_counts}` *(now rich in `multi_sentence` & `detailed_explanation`!)*",
        f"- **Multi-turn (4+ turns):** `{mt_count:,}`",
        f"- **`CONDITIONAL` held separate (ShareAlike review):** `databricks-dolly-15k` = `{len(dolly_ok):,}` clean records",
        "",
        "## Per-Source Filtering",
    ]
    for q in (q_p42, q_o1, q_o2, q_dolly):
        md.append(f"- **`{q['source']}`**: adapted `{q['raw_adapted']:,}` → kept **`{q['kept']:,}`**, rejected `{q['rejected']:,}` (`{q['rejected_reasons']}`)")
    md += [
        "",
        "## Category Coverage (All Approved vs Train-Only vs Part 7 Target)",
        "| Category | All Approved | Train Only | Target | Deficit (vs Train) |",
        "|---|---:|---:|---:|---:|",
    ]
    for c, info in sorted(shortages.items()):
        md.append(f"| `{c}` | {info['all_approved']} | {info['train_approved']} | {info['target']} | {info['deficit_vs_train']} |")
    md += ["", f"## Categories Still at `0` (Require First-Party Roman Hinglish Humor/Personality Data)", ", ".join(f"`{c}`" for c in summary["categories_still_at_zero"])]
    with open(os.path.join(REP_DIR, "part8_dataset_quality_report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")

    print("=== PART 8 UNIFIED CORPUS BUILT ===")
    print(f"  APPROVED unique : {len(clean_approved):,} (new HF: +{len(clean_approved)-len(p42_ok):,})")
    print(f"  Splits          : {summary['splits']} | leak={leak}")
    print(f"  Tokens          : {summary['tokens']}")
    print(f"  By source       : {src_counts}")
    print(f"  By language     : {lang_counts}")
    print(f"  Length buckets  : {len_counts}")
    print(f"  Multi-turn 4+   : {mt_count:,} | Eval overlaps dropped: {dropped_eval_ov}")
    print(f"  Zero categories : {summary['categories_still_at_zero']}")
    print(f"  CONDITIONAL sep : dolly-15k={len(dolly_ok):,}")


if __name__ == "__main__":
    build()
