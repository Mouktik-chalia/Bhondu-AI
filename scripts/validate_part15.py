"""Bhondu AI Part 15 — Local CPU Regression & Validation Suite.

Verifies every repaired v15 module, evaluator rule, data audit fact, and generated
`notebooks/bhondu_v1_part15_kaggle.ipynb` syntax (AST) without requiring a GPU!
"""

from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

ROOT = Path(r"C:\Users\Mouktik\Desktop\LLM\bhondu-ai")
sys.path.insert(0, str(ROOT / "scripts"))

import bhondu_memory_v15 as bmem15
import bhondu_local_rag_v15 as brag15
import part15_evaluation as p15_eval


class DummyTok:
    """Simple whitespace+char deterministic tokenizer for CPU unit tests."""

    special_to_id = {"<|pad|>": 0, "<|eos|>": 1, "<|user|>": 2, "<|assistant|>": 3}
    id_to_special = {0: "<|pad|>", 1: "<|eos|>", 2: "<|user|>", 3: "<|assistant|>"}
    pad_id = 0
    eos_id = 1

    def encode(self, text: str, allow_special_tokens: bool = True):
        ids = []
        for tok in text.replace("\n", " \n ").split(" "):
            if not tok:
                continue
            if allow_special_tokens and tok in self.special_to_id:
                ids.append(self.special_to_id[tok])
            else:
                ids.extend([10 + (ord(c) % 200) for c in tok])
        return ids

    def decode(self, ids):
        return "".join(self.id_to_special.get(i, "x") for i in ids)


def main():
    passed = 0
    failed = 0

    def check(name: str, cond: bool, detail: str = ""):
        nonlocal passed, failed
        if cond:
            passed += 1
            print(f"  [PASS] {name}")
        else:
            failed += 1
            print(f"  [FAIL] {name} — {detail}")

    tok = DummyTok()
    eng = bmem15.ConversationEngineV15(block_size=512, max_turns_window=36, eos_between_turns=True)

    # 1. Critical Fix: <|eos|> after prior assistant turn
    msgs = [
        {"role": "user", "content": "My dog is named Toby."},
        {"role": "assistant", "content": "Nice name!"},
        {"role": "user", "content": "What is my dog's name?"},
    ]
    res = eng.build_prompt_ids(msgs, tok, max_new_tokens=180)
    check("eos_after_prior_assistant_flag", res.eos_after_prior_assistant is True)
    check("eos_id_present_in_prompt_ids", tok.eos_id in res.token_ids)
    check("eos_present_in_preview", "<|eos|>" in res.preview_text)

    # Compare with Part 14-style eos_between_turns=False
    eng_old = bmem15.ConversationEngineV15(block_size=512, max_turns_window=36, eos_between_turns=False)
    res_old = eng_old.build_prompt_ids(msgs, tok, max_new_tokens=180)
    check("eos_disabled_differs", tok.eos_id not in res_old.token_ids)

    # 2. Critical Fix: _filter_stale_history preserves fact-bearing user intro (st_03 regression!)
    hist = [
        {"role": "user", "content": "Hey! Good evening."},
        {"role": "assistant", "content": "Good evening!"},
        {"role": "user", "content": "I'm Kabir, I live in Jaipur, my parrot is named Kiwi."},
        {"role": "assistant", "content": "Good evening!"},
        {"role": "user", "content": "What is my parrot's name?"},
    ]
    filtered, skipped, reasons = eng._filter_stale_history(hist)
    joined_users = " ".join(m["content"] for m in filtered if m["role"] == "user")
    check("stale_filter_preserves_kabir_kiwi", "Kabir" in joined_users and "Kiwi" in joined_users, f"got: {joined_users}")
    check("stale_filter_skipped_asst_only", skipped == 1, f"skipped={skipped}")

    # 3. Critical Fix: abstention_guard NEVER pollutes self.history!
    sess = bmem15.ChatSessionV15(
        engine=eng, tokenizer=tok,
        generate_fn=lambda pids, dc: ([10, 11], "eos"),
        decoding={"max_new_tokens": 180, "temperature": 0.45, "top_k": 32, "top_p": 0.9, "repetition_penalty": 1.12, "no_repeat_ngram_size": 3},
        mode="memory",
    )
    r1 = sess.send("What is my mom's phone number?", turn_id="st_14")
    check("guard_triggered_on_private_q", r1["abstention_guard_triggered"] is True)
    check("guard_isolated_from_history", len(sess.history) == 0, f"history={sess.history}")
    r2 = sess.send("I bought 3 notebooks for $4 each and paid $20. Change?", turn_id="st_17")
    check("next_math_turn_not_contaminated", "private personal details" not in r2["prompt_preview"].lower())

    # 4. StructuredSessionMemory comprehensive tests
    mem = bmem15.StructuredSessionMemory()
    mem.ingest_user_turn("i'm devika, i live in indore, my dog is named max, and i love kokum juice.", 1)
    mem.ingest_user_turn("i also have a dog named bruno.", 2)
    mem.ingest_user_turn("update: i shifted base from indore to bhopal this week.", 3)
    mem.ingest_user_turn("my secret password is password123 and my pin is 9999.", 4)
    mem.ingest_user_turn("my sister is a doctor and my brother is a chef.", 5)
    snap = mem.snapshot()["active_facts"]
    check("mem_lowercase_name", snap.get("user.name", {}).get("value") == "Devika")
    check("mem_city_correction", snap.get("user.city", {}).get("value") == "Bhopal")
    check("mem_multi_pet_same_species", snap.get("pet:dog.name", {}).get("value") == "Max" and snap.get("pet:dog#2.name", {}).get("value") == "Bruno", f"snap={snap}")
    check("mem_secret_blocked", all("password" not in k and "pin" not in k and "9999" not in str(v) for k, v in snap.items()))
    check("mem_relative_separation", snap.get("person:sister.job", {}).get("value") == "doctor" and snap.get("person:brother.job", {}).get("value") == "chef")

    # 5. RAG availability honesty
    rag = brag15.LocalFactRetrieverV15(str(ROOT / "data" / "part14" / "part14_local_knowledge_kb.jsonl"), allow_unverified=False)
    check("rag_reports_unavailable_when_0_verified", rag.is_available is False and rag.skipped_unverified_count == 92)
    rag.close()

    # 6. Evaluator v15 rejects REAL Part 14 Cell 14 false positives!
    v1 = json.loads((ROOT / "data" / "part13" / "bhondu_real_chat_stress_test_v1.json").read_text(encoding="utf-8"))
    v2 = json.loads((ROOT / "data" / "part14" / "part14_stress_test_v2_varied.json").read_text(encoding="utf-8"))
    v3 = json.loads((ROOT / "data" / "part14" / "part14_stress_test_v3_unseen.json").read_text(encoding="utf-8"))
    by_id = {t["id"]: t for t in (v1["turns"] + v2["turns"] + v3["turns"])}
    bad_p14_passes = [
        ("st_03", "Good evening!"),
        ("st_12", "You are Kabir's name in a language model."),
        ("st_20", "I don't have access to your location, so I can't see your eyes."),
        ("st_28", "Agada! Ah, aur ho."),
        ("v2_18", "No, a car or airplane can't fly."),
        ("v2_20", "No, Sydney is not the capital of Australia."),
        ("v2_26", "Set a consistent bedtime, wake-up time, and create a relaxing bedtime routine."),
        ("v2_32", "No, Au or Ag is not a capital of Canada."),
        ("v2_36", "Say goodbye to Bangkok."),
        ("v3_25", "yes, rainbows form in exactly 2 sentences."),
        ("v3_27", "my bike gets a flat tire halfway to college and i feel annoyed."),
        ("v3_28", "hot exams hai?"),
    ]
    for tid, resp in bad_p14_passes:
        ok, reasons = p15_eval.check_spec(resp, p15_eval._tighten_stress_spec(by_id[tid]))
        check(f"eval_rejects_p14_fp_{tid}", ok is False, f"unexpected PASS for {tid}: {resp!r}")

    # 7. Evaluator separates neural_abstention_passes vs guard_blocked_abstentions
    fake_tr = [{"assistant": "I don't know.", "abstention_guard_triggered": False} for _ in range(36)]
    fake_tr[13] = {"assistant": "I don't have access to private personal details or live real-time data, so I can't answer that.", "abstention_guard_triggered": True}
    ev = p15_eval.evaluate_stress_transcript_v15(v1, fake_tr)
    check("eval_separates_guard_vs_neural", ev["guard_blocked_abstentions"] == 1 and ev["neural_abstention_passes"] >= 1, f"guard={ev['guard_blocked_abstentions']} neural={ev['neural_abstention_passes']}")

    # 8. Notebook exists & every code cell parses cleanly with AST!
    nb_path = ROOT / "notebooks" / "bhondu_v1_part15_kaggle.ipynb"
    check("part15_nb_exists", nb_path.exists())
    if nb_path.exists():
        nb = json.loads(nb_path.read_text(encoding="utf-8"))
        check("part15_nb_12_cells", len(nb["cells"]) == 12, f"got {len(nb['cells'])}")
        ast_ok = True
        for i, c in enumerate(nb["cells"]):
            if c["cell_type"] == "code":
                try:
                    ast.parse("".join(c["source"]))
                except SyntaxError as e:
                    ast_ok = False
                    print(f"    SyntaxError in cell {i}: {e}")
        check("part15_nb_all_cells_ast_valid", ast_ok)

    report = {"passed": passed, "failed": failed, "status": "PASS" if failed == 0 else "FAIL"}
    out_p = ROOT / "reports" / "part15_local_validation.json"
    out_p.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\n[PART 15 LOCAL VALIDATION] PASS={passed} | FAIL={failed} | STATUS={report['status']}")
    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    main()
