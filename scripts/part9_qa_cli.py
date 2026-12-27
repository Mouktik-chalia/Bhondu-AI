"""Bhondu AI Part 9 — 500-Question Batch Q&A CLI (Zero External APIs, Local Only).

Simple workflow (100 questions per batch):
  1. python scripts/part9_qa_cli.py status
  2. python scripts/part9_qa_cli.py ask --batch 1              # prints Q001..Q100 (--copy for clipboard)
  3. python scripts/part9_qa_cli.py save --batch 1 --file ans1.txt   # or --clip (Windows clipboard)
  4. python scripts/part9_qa_cli.py export-approved --reviewer Mouktik --confirm-rights

Safety / Rights Guarantee:
- Saved answers enter `part9_500_answers_pending.jsonl` with `rights_status="QUARANTINED"`
  and `quality_status="PENDING_HUMAN_REVIEW"`.
- Nothing is auto-approved; `export-approved` requires explicit `--reviewer` AND `--confirm-rights`
  confirming you reviewed the replies and hold rights to train Bhondu on them.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from typing import Dict, List, Tuple

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QA_DIR = os.path.join(ROOT, "data", "part9", "qa_batches")
QUESTIONS_PATH = os.path.join(QA_DIR, "part9_500_questions.jsonl")
PENDING_ANS_PATH = os.path.join(QA_DIR, "part9_500_answers_pending.jsonl")
APPROVED_OUT_PATH = os.path.join(QA_DIR, "part9_500_approved.jsonl")

NON_LATIN_RE = re.compile(r"[\u0900-\u097F\u0A00-\u0A7F\u0B80-\u0BFF\u0C00-\u0C7F\u0400-\u04FF]")
ANS_HEADER_RE = re.compile(r"^(?:A|Q|p9q_)?\s*(\d{1,3})\s*(?:[\.\)\]:\-]|->)\s*(.*)$", re.IGNORECASE)

SCHEMA_CAT_MAP = {
    "B_playful_teasing": ("B_playful_teasing", "playful_teasing", "playful"),
    "C_witty_comebacks": ("C_witty_comebacks", "witty_comeback", "playful"),
    "D_fake_care_friendly_roast": ("D_fake_care_friendly_roast", "fake_care_friendly_roast", "playful"),
    "E_mock_superiority": ("E_mock_superiority", "mock_superiority", "playful"),
    "F_contextual_callbacks": ("F_contextual_callbacks", "contextual_callback", "playful"),
    "G_absurd_exaggeration": ("G_absurd_exaggeration", "absurd_exaggeration", "playful"),
    "H_mock_serious_announcements": ("H_mock_serious_announcements", "mock_serious_announcement", "playful"),
    "I_self_praise_deflection": ("I_self_praise_deflection", "self_praise_deflection", "playful"),
    "detailed_explanation": ("O_normal_informative_no_humor", "none_informative", "neutral_casual"),
    "serious_advice": ("N_emotional_restraint", "none_serious_support", "serious_no_humor"),
}


def load_jsonl(path: str) -> List[Dict]:
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def save_jsonl(path: str, rows: List[Dict]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = f"{path}.tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", (text or "").lower())).strip()


def len_bucket(p9_cat: str, text: str) -> str:
    if p9_cat == "detailed_explanation":
        return "detailed_explanation"
    if p9_cat == "serious_advice":
        return "serious_advice"
    wc = len(re.findall(r"[A-Za-z0-9']+", text))
    if wc <= 14:
        return "one_liner"
    if wc <= 34:
        return "short_banter"
    return "multi_sentence"


def copy_to_clip(text: str) -> bool:
    try:
        subprocess.run(["clip"], input=text.encode("utf-16-le"), check=True)
        return True
    except Exception:
        return False


def read_from_clip() -> str:
    res = subprocess.run(
        ["powershell", "-NoProfile", "-Command", "Get-Clipboard -Raw"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    return res.stdout or ""


def format_question_block(q: Dict) -> str:
    num = q["qid_num"]
    cat = q["part9_category"]
    lang = q["language"]
    msgs = q["messages"]
    if len(msgs) == 1:
        body = msgs[0]["content"]
    else:
        lines = []
        for m in msgs:
            role = "User" if m["role"] == "user" else "Assistant"
            lines.append(f"  {role}: {m['content']}")
        body = "\n" + "\n".join(lines)
    return f"Q{num:03d} [{cat} | {lang}]: {body}"


def parse_answers_text(raw: str, batch_qs: List[Dict]) -> Dict[str, str]:
    """Accepts JSONL OR numbered text (`A001: ...`, `1. ...`, `Q001 -> ...`, multi-line)."""
    raw_s = raw.strip()
    if not raw_s:
        return {}
    by_id = {q["record_id"]: q for q in batch_qs}
    by_num = {q["qid_num"]: q["record_id"] for q in batch_qs}
    local_idx_to_id = {i: q["record_id"] for i, q in enumerate(batch_qs, start=1)}

    # Try JSONL first
    if raw_s.startswith("{"):
        out = {}
        ok_all = True
        for line in raw_s.splitlines():
            ls = line.strip()
            if not ls:
                continue
            try:
                obj = json.loads(ls)
            except Exception:
                ok_all = False
                break
            rid = obj.get("record_id") or obj.get("id")
            if isinstance(rid, int) and rid in by_num:
                rid = by_num[rid]
            elif isinstance(rid, str) and rid.isdigit():
                rid = by_num.get(int(rid), rid)
            ans = obj.get("answer") or obj.get("response") or obj.get("assistant") or ""
            if rid in by_id and str(ans).strip():
                out[rid] = str(ans).strip()
        if ok_all and out:
            return out

    # Numbered plain-text parser (multi-line supported)
    chunks: List[Tuple[int, List[str]]] = []
    cur_num: int | None = None
    cur_lines: List[str] = []
    for line in raw_s.splitlines():
        m = ANS_HEADER_RE.match(line.strip())
        if m and int(m.group(1)) >= 1:
            n = int(m.group(1))
            if n in by_num or n in local_idx_to_id:
                if cur_num is not None:
                    chunks.append((cur_num, cur_lines))
                cur_num = n
                first = m.group(2).strip()
                cur_lines = [first] if first else []
                continue
        if cur_num is not None:
            cur_lines.append(line.rstrip())
    if cur_num is not None:
        chunks.append((cur_num, cur_lines))

    parsed: Dict[str, str] = {}
    for n, lines in chunks:
        rid = by_num.get(n) or local_idx_to_id.get(n)
        ans = "\n".join(lines).strip()
        if rid and ans:
            parsed[rid] = ans
    return parsed


def cmd_status(_args) -> None:
    qs = load_jsonl(QUESTIONS_PATH)
    pend = load_jsonl(PENDING_ANS_PATH)
    appr = load_jsonl(APPROVED_OUT_PATH)
    pend_ids = {r["record_id"] for r in pend}
    print(f"Questions total : {len(qs)}")
    print(f"Saved (pending) : {len(pend)} -> {PENDING_ANS_PATH}")
    print(f"Exported (appr) : {len(appr)} -> {APPROVED_OUT_PATH}")
    for b in range(1, 6):
        lo, hi = (b - 1) * 100 + 1, b * 100
        bqs = [q for q in qs if lo <= q["qid_num"] <= hi]
        done = sum(1 for q in bqs if q["record_id"] in pend_ids)
        print(f"  Batch {b} (Q{lo:03d}-Q{hi:03d}): {done:3d} / {len(bqs)} saved")


def cmd_ask(args) -> None:
    qs = load_jsonl(QUESTIONS_PATH)
    assert qs, f"Missing {QUESTIONS_PATH}!"
    b = args.batch
    lo, hi = (b - 1) * args.size + 1, b * args.size
    batch_qs = [q for q in qs if lo <= q["qid_num"] <= hi]
    assert batch_qs, f"No questions in batch {b} (Q{lo}-Q{hi})"
    header = (
        f"# BHONDU AI PART 9 — BATCH {b} (Q{lo:03d}-Q{hi:03d}, {len(batch_qs)} questions)\n"
        "# Instructions: Reply ONLY in natural Roman Hinglish (when tag=roman_hinglish) or English (tag=en).\n"
        "# ZERO Devanagari/Gurmukhi. Playful & witty for B-I, detailed for detailed_explanation, calm/empathetic for serious_advice.\n"
        "# Format answers as:  A001: <reply>  (multi-line allowed until next Axxx: line)\n"
    )
    out = header + "\n" + "\n".join(format_question_block(q) for q in batch_qs) + "\n"
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(out)
        print(f"[SAVED PROMPT FILE] {args.out} ({len(batch_qs)} questions)")
    if args.copy:
        ok = copy_to_clip(out)
        print(f"[CLIPBOARD] {'Copied ' + str(len(batch_qs)) + ' questions!' if ok else 'Clipboard copy failed — printed below.'}")
        if ok and args.quiet:
            return
    print(out)


def cmd_save(args) -> None:
    qs = load_jsonl(QUESTIONS_PATH)
    b = args.batch
    lo, hi = (b - 1) * args.size + 1, b * args.size
    batch_qs = [q for q in qs if lo <= q["qid_num"] <= hi]
    assert batch_qs, f"Invalid batch {b}"
    by_id = {q["record_id"]: q for q in batch_qs}

    if args.file:
        raw = open(args.file, encoding="utf-8").read()
    elif args.clip:
        raw = read_from_clip()
    else:
        print("Paste answers now, then press Ctrl+Z + Enter (Windows) or Ctrl+D:")
        raw = sys.stdin.read()

    parsed = parse_answers_text(raw, batch_qs)
    if not parsed:
        print("[ERROR] Could not parse any answers! Use format `A001: your reply` or JSONL `{\"id\":\"p9q_001\",\"answer\":\"...\"}`.")
        sys.exit(1)

    existing = {r["record_id"]: r for r in load_jsonl(PENDING_ANS_PATH)}
    seen_asst_norm = {norm(r["messages"][-1]["content"]) for rid, r in existing.items() if rid not in parsed}
    added = updated = skipped_bad = skipped_dup = 0
    now_ts = datetime.now(timezone.utc).isoformat()

    for rid, ans in sorted(parsed.items()):
        q = by_id[rid]
        if NON_LATIN_RE.search(ans):
            print(f"  [SKIP NON-LATIN] {rid}: contains Devanagari/Gurmukhi/non-Latin script!")
            skipped_bad += 1
            continue
        if "<tool_call>" in ans.lower() or "<|eos|>" in ans or "<|pad|>" in ans:
            print(f"  [SKIP SPECIAL/TOOL] {rid}")
            skipped_bad += 1
            continue
        na = norm(ans)
        if not na:
            skipped_bad += 1
            continue
        if na in seen_asst_norm:
            print(f"  [SKIP DUP REPLY] {rid}")
            skipped_dup += 1
            continue
        seen_asst_norm.add(na)

        p9_cat = q["part9_category"]
        schema_cat, hum_mech, emo_ctx = SCHEMA_CAT_MAP[p9_cat]
        msgs = list(q["messages"]) + [{"role": "assistant", "content": ans}]
        rec = {
            "record_id": rid,
            "conversation_id": rid,
            "category": schema_cat,
            "part9_category": p9_cat,
            "language": q["language"],
            "messages": msgs,
            "source_name": "bhondu_part9_500_batch_qa",
            "source_url": "local://data/part9/qa_batches/part9_500_answers_pending.jsonl",
            "source_revision": "part9_500_v1",
            "license": "pending-rights-and-human-review",
            "rights_status": "QUARANTINED",
            "review_status": "PENDING_HUMAN_REVIEW",
            "provenance_type": "user_submitted_pending_rights_check",
            "synthetic_or_human": "unverified_user_submitted",
            "quality_status": "PENDING_HUMAN_REVIEW",
            "reviewer_id": "pending_human_reviewer",
            "creation_timestamp": now_ts,
            "split_group_id": f"p9qgrp_{q['qid_num']:03d}",
            "humor_mechanism": hum_mech,
            "response_length_bucket": len_bucket(p9_cat, ans),
            "emotion_context": emo_ctx,
        }
        if rid in existing:
            updated += 1
        else:
            added += 1
        existing[rid] = rec

    all_rows = [existing[k] for k in sorted(existing)]
    save_jsonl(PENDING_ANS_PATH, all_rows)
    print(f"[SAVED] batch={b} | parsed={len(parsed)}/{len(batch_qs)} | added={added} | updated={updated} | skip_bad={skipped_bad} | skip_dup={skipped_dup} | total_pending={len(all_rows)}")
    missing = [q["qid_num"] for q in batch_qs if q["record_id"] not in existing]
    if missing:
        print(f"[MISSING IN BATCH {b}] {len(missing)} unanswered: {missing[:20]}{'...' if len(missing)>20 else ''}")


def cmd_export_approved(args) -> None:
    if not args.reviewer or not args.reviewer.strip():
        print("[ERROR] Pass --reviewer <your_name>!")
        sys.exit(1)
    if not args.confirm_rights:
        print("[ERROR] Pass --confirm-rights ONLY after verifying replies are yours / legally licensed for training Bhondu!")
        sys.exit(1)
    pend = load_jsonl(PENDING_ANS_PATH)
    if not pend:
        print("[ERROR] No saved pending answers yet!")
        sys.exit(1)
    now_ts = datetime.now(timezone.utc).isoformat()
    out = []
    cats = Counter()
    for r in pend:
        if NON_LATIN_RE.search(r["messages"][-1]["content"]):
            continue
        rec = dict(r)
        rec["rights_status"] = "APPROVED"
        rec["review_status"] = "APPROVED"
        rec["quality_status"] = "HUMAN_APPROVED"
        rec["reviewer_id"] = args.reviewer.strip()
        rec["reviewed_at"] = now_ts
        rec["license"] = "first-party-reviewed-by-" + args.reviewer.strip().lower().replace(" ", "_")
        out.append(rec)
        cats[rec["part9_category"]] += 1
    save_jsonl(APPROVED_OUT_PATH, out)
    print(f"[EXPORTED] {len(out)} approved records -> {APPROVED_OUT_PATH}")
    for c, n in sorted(cats.items()):
        print(f"  {c:30s}: {n:3d} {'[OK>=20]' if n>=20 else '[<20]'}")


def main():
    ap = argparse.ArgumentParser(description="Bhondu AI Part 9 — 500-Question Batch Q&A CLI")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status")

    p_ask = sub.add_parser("ask")
    p_ask.add_argument("--batch", type=int, required=True, help="Batch number (1..5)")
    p_ask.add_argument("--size", type=int, default=100)
    p_ask.add_argument("--copy", action="store_true", help="Copy batch to Windows clipboard")
    p_ask.add_argument("--quiet", action="store_true", help="Do not echo full text when --copy succeeds")
    p_ask.add_argument("--out", type=str, default="", help="Optional file path to save prompt batch")

    p_save = sub.add_parser("save")
    p_save.add_argument("--batch", type=int, required=True, help="Batch number (1..5)")
    p_save.add_argument("--size", type=int, default=100)
    p_save.add_argument("--file", type=str, default="", help="Read answers from text/JSONL file")
    p_save.add_argument("--clip", action="store_true", help="Read answers from Windows clipboard")

    p_exp = sub.add_parser("export-approved")
    p_exp.add_argument("--reviewer", required=True)
    p_exp.add_argument("--confirm-rights", action="store_true")

    args = ap.parse_args()
    if args.cmd == "status":
        cmd_status(args)
    elif args.cmd == "ask":
        cmd_ask(args)
    elif args.cmd == "save":
        cmd_save(args)
    elif args.cmd == "export-approved":
        cmd_export_approved(args)


if __name__ == "__main__":
    main()
