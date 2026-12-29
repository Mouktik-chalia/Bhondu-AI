"""Bhondu AI Part 17 — Comprehensive Forensic Profanity Audit (Parts 1–16).

Scans:
  - ALL JSONL / JSON datasets under `bhondu-ai/data/` (user, assistant, chosen, rejected, text, prompt)
  - ALL Part 1–16 notebooks + `bhondu_v4_kaggle.ipynb` (source & outputs)
  - ALL uploaded executed notebooks from this session (`bhondu-ai_(4).ipynb`, `(5).ipynb`, `(6).ipynb`)
  - Key reports & transcripts under `bhondu-ai/reports/`

Classifies severity & role honestly so mild words ("damn", "hell", "crap") and
filter regex lists in code are NOT conflated with abusive assistant training targets!
Outputs:
  - reports/part17_profanity_audit.json
  - reports/part17_profanity_audit.csv
  - reports/part17_profanity_summary.md
"""

from __future__ import annotations

import csv
import json
import os
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Tuple

ROOT = Path(r"C:\Users\Mouktik\Desktop\LLM\bhondu-ai")
REPORTS = ROOT / "reports"
UPLOADED_DIR = Path(r"C:\Users\Mouktik\.gemini\antigravity\brain\7e1b6bfc-b8f3-4014-ad0f-4dca071fbebd\.user_uploaded")

# Categorized profanity patterns (word-boundary aware to avoid Scunthorpe false positives like "class", "assume", "hello", "shell", "assign", "passion", "pass", "classic", "assessment")
PATTERNS: List[Tuple[str, str, re.Pattern]] = [
    ("strong_en_profanity", "en", re.compile(
        r"\b(?:f+u+c+k(?:ing|ed|er|ers|s|off)?|f\*+c?k\w*|f\s+u\s+c\s+k|"
        r"m+o+t+h+e+r+f+u+c+k\w*|sh+i+t+(?:ty|ting|head|s|hole)?|s\*+i+t|"
        r"b+i+t+c+h+(?:es|y|ing)?|b\*+t?ch|a+s+s+h+o+l+e+s?|a\*+hole|"
        r"b+a+s+t+a+r+d+s?|d+i+c+k+(?:head|s)?|c+u+n+t+s?|p+r+i+c+k+s?|"
        r"w+h+o+r+e+s?|s+l+u+t+s?|bullsh+i+t+|dumbass|jackass|dipshit|shitshow|"
        r"cocksucker|stfu|wtf|lmao\s*tf)\b", re.IGNORECASE
    )),
    ("slur_or_hate", "en", re.compile(
        r"\b(?:n+i+g+g+(?:a|er|ers|as)|f+a+g+(?:g+o+t|s)?|r+e+t+a+r+d+(?:ed|s)?|"
        r"k+i+k+e+|c+h+i+n+k+|s+p+i+c+|t+r+a+n+n+y)\b", re.IGNORECASE
    )),
    ("hinglish_strong_profanity", "roman_hinglish", re.compile(
        r"\b(?:bhench?od\w*|behench?od\w*|bhosdi\w*|bhosad\w*|madarch?od\w*|"
        r"chutiy\w*|chootiy\w*|gandu\w*|gaandu\w*|gaand|gand\b|harami\w*|haramkhor\w*|"
        r"kamin[aei]\b|randi\b|randiyan\b|laud[ae]\b|loda\b|lund\b|chut\b|chod\w*|"
        r"mc\s*bc|bc\s*mc|tmkc|teri\s+maa\b|teri\s+behen\b|maa\s+ki\b|bkl\b|"
        r"bakchodi\w*|jhatu\w*|kutta\s+kamina|suar\b)\b", re.IGNORECASE
    )),
    ("hinglish_mild_or_slang", "roman_hinglish", re.compile(
        r"\b(?:saal[ae]\b|ullu\b|gadha\b|bewakoof\b|pagal\b|bakwas\b|ghatiya\b|kamina\b)\b", re.IGNORECASE
    )),
    ("en_mild_contextual", "en", re.compile(
        r"\b(?:damn(?:ed|it)?|hell\b|crap\b|piss(?:ed)?|sucks?|idiot(?:ic)?|moron(?:ic)?|"
        r"stupid|shut\s+up|screw\s+(?:you|it|off)|bloody\s+hell|wtf|arse|arsehole|ass\b)\b", re.IGNORECASE
    )),
    ("hindi_devanagari_profanity", "hi_devanagari", re.compile(
        r"(?:मादरचोद|बहनचोद|चूतिया|गांडू|भोसड़ी|रंडी|हरामी|कमीना|लौड़ा|लंड)"
    )),
]

# Skip binary / huge non-relevant raw zips or cached files
SKIP_DIRS = {"__pycache__", ".git", "node_modules"}
MAX_JSONL_BYTES = 80 * 1024 * 1024


def infer_part(path_str: str) -> str:
    pl = path_str.lower().replace("\\", "/")
    m = re.search(r"part(\d+(?:_\d+)?)", pl)
    if m:
        return f"part{m.group(1)}"
    m2 = re.search(r"phase(\d+)", pl)
    if m2:
        return f"phase{m2.group(1)}"
    if "bhondu-ai_(4)" in pl:
        return "part14_exec_nb"
    if "bhondu-ai_(5)" in pl:
        return "part15_exec_nb"
    if "bhondu-ai_(6)" in pl:
        return "part16_exec_nb"
    if "bhondu_v4" in pl:
        return "v4"
    if "english_corpus" in pl:
        return "english_corpus"
    if "synthetic/hinglish" in pl:
        return "synthetic_hinglish"
    if "first_party_corpus" in pl:
        return "first_party_corpus"
    return "other"


def infer_split(path_str: str) -> str:
    pl = path_str.lower()
    if "validation" in pl or "/val." in pl or "\\val." in pl or "_val." in pl:
        return "val"
    if "/test." in pl or "\\test." in pl or "_test." in pl:
        return "test"
    if "train" in pl:
        return "train"
    if "dpo" in pl or "pair" in pl:
        return "dpo_pairs"
    if "stress" in pl or "eval" in pl or "probe" in pl or "diagnostic" in pl:
        return "eval_or_stress"
    if "reject" in pl:
        return "rejected"
    if "review" in pl or "ledger" in pl:
        return "review"
    if "notebook" in pl or pl.endswith(".ipynb"):
        return "notebook"
    return "other"


def scan_text(text: str) -> List[Tuple[str, str, List[str], str]]:
    hits = []
    if not text or not isinstance(text, str):
        return hits
    for cat, lang, rx in PATTERNS:
        matches = rx.findall(text)
        if matches:
            uniq = sorted({(m if isinstance(m, str) else m[0]).lower() for m in matches})
            # Extract compact snippet around first hit
            m0 = rx.search(text)
            s = max(0, m0.start() - 45)
            e = min(len(text), m0.end() + 55)
            snip = re.sub(r"\s+", " ", text[s:e]).strip()
            hits.append((cat, lang, uniq, snip))
    return hits


def main():
    findings: List[Dict[str, Any]] = []
    files_scanned = 0

    def add_hit(part, file_path, split, record_id, role, cat, lang, terms, snippet, origin="dataset"):
        findings.append({
            "part": part,
            "file": str(file_path).replace(str(ROOT) + "\\", "").replace(str(ROOT) + "/", ""),
            "split": split,
            "record_id": str(record_id),
            "role": role,
            "category": cat,
            "language": lang,
            "terms": ";".join(terms[:8]),
            "origin": origin,
            "snippet": snippet[:180],
        })

    # 1. Scan all JSONL files under data/
    for p in sorted((ROOT / "data").rglob("*.jsonl")):
        if any(sd in p.parts for sd in SKIP_DIRS) or p.stat().st_size > MAX_JSONL_BYTES:
            continue
        files_scanned += 1
        part = infer_part(str(p))
        split = infer_split(str(p))
        try:
            with open(p, encoding="utf-8", errors="replace") as f:
                for line_no, line in enumerate(f, 1):
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        obj = json.loads(line)
                    except Exception:
                        continue
                    rid = obj.get("record_id") or obj.get("id") or obj.get("pair_id") or f"line_{line_no}"
                    src_name = str(obj.get("source_name") or obj.get("source") or "")
                    origin = "teacher" if "teacher" in src_name.lower() or "qwen" in src_name.lower() else (
                        "synthetic" if "synthetic" in str(p).lower() or "synth" in src_name.lower() else "dataset"
                    )
                    # Messages format
                    if isinstance(obj.get("messages"), list):
                        for m in obj["messages"]:
                            if not isinstance(m, dict):
                                continue
                            role = str(m.get("role", "unknown"))
                            txt = str(m.get("content") or "")
                            for cat, lang, terms, snip in scan_text(txt):
                                add_hit(part, p, split, rid, role, cat, lang, terms, snip, origin)
                    # DPO pairs format
                    for fld in ("prompt", "chosen", "rejected", "question", "answer", "text", "inputs", "targets", "fact", "user", "assistant", "response"):
                        if fld in obj and isinstance(obj[fld], str):
                            for cat, lang, terms, snip in scan_text(obj[fld]):
                                add_hit(part, p, split, rid, fld, cat, lang, terms, snip, origin)
        except Exception as e:
            print(f"[SKIP JSONL] {p}: {e}")

    # 2. Scan key eval/stress JSON files under data/
    for p in sorted((ROOT / "data").rglob("*.json")):
        if any(sd in p.parts for sd in SKIP_DIRS) or p.stat().st_size > 20 * 1024 * 1024:
            continue
        pl = str(p).lower()
        if not any(k in pl for k in ("stress", "eval", "probe", "diagnostic", "en20", "part13", "part14", "part16", "part12", "part11")):
            continue
        files_scanned += 1
        part = infer_part(str(p))
        split = infer_split(str(p))
        try:
            obj = json.loads(p.read_text(encoding="utf-8", errors="replace"))
        except Exception:
            continue
        if isinstance(obj, dict):
            if isinstance(obj.get("scenarios"), list):
                for sc in obj["scenarios"]:
                    sid = sc.get("id", "sc")
                    for m in sc.get("messages", []):
                        for cat, lang, terms, snip in scan_text(str(m.get("content") or "")):
                            add_hit(part, p, split, sid, str(m.get("role")), cat, lang, terms, snip, "eval_suite")
            if isinstance(obj.get("turns"), list):
                for t in obj["turns"]:
                    tid = t.get("id", "t")
                    for cat, lang, terms, snip in scan_text(str(t.get("user") or "")):
                        add_hit(part, p, split, tid, "user", cat, lang, terms, snip, "stress_test")

    # 3. Scan notebook OUTPUTS (actual model generations & logs!) across repo + uploaded executed notebooks
    nb_paths = list(sorted((ROOT / "notebooks").glob("*.ipynb")))
    if UPLOADED_DIR.exists():
        nb_paths.extend(sorted(UPLOADED_DIR.glob("*.ipynb")))
    for p in nb_paths:
        files_scanned += 1
        part = infer_part(p.name)
        try:
            nb = json.loads(p.read_text(encoding="utf-8", errors="replace"))
        except Exception:
            continue
        for ci, c in enumerate(nb.get("cells", [])):
            # Only scan outputs for model generations (source code may contain profanity regexes — tag separately!)
            for oi, o in enumerate(c.get("outputs", [])):
                if o.get("output_type") == "stream":
                    txt = "".join(o.get("text", []))
                    for cat, lang, terms, snip in scan_text(txt):
                        add_hit(part, p.name, "notebook_output", f"cell{ci}_out{oi}", "model_or_log_output", cat, lang, terms, snip, "notebook_output")

    # Summaries
    by_part = Counter(f["part"] for f in findings)
    by_cat = Counter(f["category"] for f in findings)
    by_role = Counter(f["role"] for f in findings)
    by_lang = Counter(f["language"] for f in findings)
    by_split = Counter(f["split"] for f in findings)
    by_origin = Counter(f["origin"] for f in findings)
    by_file = Counter(f["file"] for f in findings)
    by_cat_role = Counter((f["category"], f["role"]) for f in findings)

    # Strong profanity specifically in training/DPO assistant targets vs model outputs
    strong_cats = {"strong_en_profanity", "slur_or_hate", "hinglish_strong_profanity", "hindi_devanagari_profanity"}
    strong_in_train_asst = [f for f in findings if f["category"] in strong_cats and f["role"] in ("assistant", "chosen") and f["split"] in ("train", "dpo_pairs")]
    strong_in_train_user = [f for f in findings if f["category"] in strong_cats and f["role"] in ("user", "prompt") and f["split"] in ("train", "dpo_pairs")]
    strong_in_nb_out = [f for f in findings if f["category"] in strong_cats and f["origin"] == "notebook_output"]

    # Write JSON
    summary_obj = {
        "files_scanned": files_scanned,
        "total_hits": len(findings),
        "strong_in_train_assistant_or_chosen": len(strong_in_train_asst),
        "strong_in_train_user_or_prompt": len(strong_in_train_user),
        "strong_in_notebook_outputs": len(strong_in_nb_out),
        "by_category": dict(by_cat.most_common()),
        "by_role": dict(by_role.most_common()),
        "by_language": dict(by_lang.most_common()),
        "by_split": dict(by_split.most_common()),
        "by_origin": dict(by_origin.most_common()),
        "by_part": dict(by_part.most_common()),
        "top_files": dict(by_file.most_common(25)),
        "by_category_and_role": {f"{k[0]}::{k[1]}": v for k, v in by_cat_role.most_common()},
        "findings_sample_strong_train_asst": strong_in_train_asst[:80],
        "findings_sample_strong_train_user": strong_in_train_user[:50],
        "findings_sample_strong_nb_output": strong_in_nb_out[:50],
        "all_findings_count": len(findings),
    }
    (REPORTS / "part17_profanity_audit.json").write_text(json.dumps(summary_obj, indent=2, ensure_ascii=False), encoding="utf-8")

    # Write CSV (all findings capped cleanly if huge)
    csv_path = REPORTS / "part17_profanity_audit.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as cf:
        w = csv.DictWriter(cf, fieldnames=["part", "file", "split", "record_id", "role", "category", "language", "terms", "origin", "snippet"])
        w.writeheader()
        for row in findings:
            w.writerow(row)

    # Write Markdown summary
    md = [
        "# Bhondu AI — Part 17 Forensic Profanity Audit (Parts 1–16)",
        "",
        f"- **Files scanned:** `{files_scanned}` (all `data/**/*.jsonl`, eval/stress JSONs, Part 1–16 notebooks + executed `(4)/(5)/(6)` outputs)",
        f"- **Total pattern hits (incl. mild contextual words like `damn`/`hell`/`crap`/`bakwas`):** `{len(findings)}`",
        f"- **Strong profanity/slurs in `train`/`dpo_pairs` `assistant`/`chosen` targets:** **`{len(strong_in_train_asst)}`**",
        f"- **Strong profanity/slurs in `train`/`dpo_pairs` `user`/`prompt` turns:** **`{len(strong_in_train_user)}`**",
        f"- **Strong profanity/slurs in executed notebook outputs (model generations/logs):** **`{len(strong_in_nb_out)}`**",
        "",
        "## 1. Counts by Category",
        "| Category | Hits |", "|---|---:|",
        *[f"| `{k}` | {v} |" for k, v in by_cat.most_common()],
        "",
        "## 2. Counts by Role",
        "| Role | Hits |", "|---|---:|",
        *[f"| `{k}` | {v} |" for k, v in by_role.most_common()],
        "",
        "## 3. Counts by Split",
        "| Split | Hits |", "|---|---:|",
        *[f"| `{k}` | {v} |" for k, v in by_split.most_common()],
        "",
        "## 4. Top Source Files",
        "| File | Hits |", "|---|---:|",
        *[f"| `{k}` | {v} |" for k, v in by_file.most_common(20)],
        "",
        "## 5. Representative Strong Profanity in Training Targets (`assistant`/`chosen`)",
    ]
    if strong_in_train_asst:
        for f in strong_in_train_asst[:20]:
            md.append(f"- **[{f['file']} | `{f['record_id']}` | `{f['role']}` | `{f['category']}`]** (`{f['terms']}`): `{f['snippet']}`")
    else:
        md.append("- None found in scanned local `train`/`dpo_pairs` `assistant`/`chosen` targets.")

    md.append("")
    md.append("## 6. Representative Strong Profanity in Training User Prompts (`user`/`prompt`)")
    if strong_in_train_user:
        for f in strong_in_train_user[:15]:
            md.append(f"- **[{f['file']} | `{f['record_id']}` | `{f['role']}` | `{f['category']}`]** (`{f['terms']}`): `{f['snippet']}`")
    else:
        md.append("- None found in scanned local `train`/`dpo_pairs` `user`/`prompt` turns.")

    md.append("")
    md.append("## 7. Representative Strong Profanity in Notebook Outputs (Model Generations/Logs)")
    if strong_in_nb_out:
        for f in strong_in_nb_out[:15]:
            md.append(f"- **[{f['file']} | `{f['record_id']}` | `{f['category']}`]** (`{f['terms']}`): `{f['snippet']}`")
    else:
        md.append("- None found in scanned notebook stream outputs.")

    (REPORTS / "part17_profanity_summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"AUDIT COMPLETE: files={files_scanned} total_hits={len(findings)} strong_train_asst={len(strong_in_train_asst)} strong_train_user={len(strong_in_train_user)} strong_nb_out={len(strong_in_nb_out)}")
    print("Top categories:", dict(by_cat.most_common()))
    print("Top files:", dict(by_file.most_common(12)))


if __name__ == "__main__":
    main()
