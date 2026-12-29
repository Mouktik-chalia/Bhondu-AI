"""Comprehensive local validation suite for Bhondu AI V1 Part 12.

Tests everything runnable on this Windows machine (Python 3.11, no torch/GPU/datasets).
Explicitly marks PyTorch/GPU/live-HF checks as NOT TESTED LOCALLY so zero claims are fabricated.
"""

from __future__ import annotations

import ast
import json
import os
import re
import sys
from collections import Counter

ROOT = r"C:\Users\Mouktik\Desktop\LLM\bhondu-ai"
NB_PATH = os.path.join(ROOT, "notebooks", "bhondu_v1_part12_kaggle.ipynb")
DATA_DIR = os.path.join(ROOT, "data", "part12")
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import part12_evaluation as p12_eval

RESULTS = []


def check(name: str, cond: bool, detail: str = ""):
    st = "PASS" if cond else "FAIL"
    RESULTS.append((st, name, detail))
    print(f"[{st}] {name}" + (f" — {detail}" if detail else ""))


def norm_t(t: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", (t or "").lower())).strip()


def main():
    # 1. Notebook JSON + AST + safety checks
    nb = json.load(open(NB_PATH, encoding="utf-8"))
    code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
    md_cells = [c for c in nb["cells"] if c["cell_type"] == "markdown"]
    check("notebook_structure", len(md_cells) == 1 and len(code_cells) == 12, f"md={len(md_cells)}, code={len(code_cells)}, bytes={os.path.getsize(NB_PATH):,}")

    ast_ok = True
    empty, unsafe, missing_done = [], [], []
    for idx, c in enumerate(code_cells, 1):
        src = "".join(c["source"])
        if not src.strip():
            empty.append(idx); continue
        try:
            ast.parse(src, filename=f"p12_cell_{idx}.py")
        except SyntaxError as e:
            ast_ok = False
            check(f"cell_{idx}_ast", False, str(e))
        for bad in ("weights_only=False", "strict=False"):
            if bad in src: unsafe.append((idx, bad))
        if f"[DONE] Cell {idx}" not in src: missing_done.append(idx)

    check("all_code_cells_ast_valid", ast_ok, f"{len(code_cells)} cells parsed")
    check("zero_empty_code_cells", not empty, str(empty))
    check("zero_unsafe_torch_flags", not unsafe, str(unsafe))
    check("all_cells_have_done_marker", not missing_done, str(missing_done))

    c1 = "".join(code_cells[0]["source"])
    c4 = "".join(code_cells[3]["source"])
    c5 = "".join(code_cells[4]["source"])
    c6 = "".join(code_cells[5]["source"])
    c8 = "".join(code_cells[7]["source"])
    c9 = "".join(code_cells[8]["source"])

    check("default_run_training_true", 'RUN_MODE = "TRAIN"' in c1 and "RUN_TRAINING = True" in c1)
    check("hf_token_loaded_in_cell1", "HF_TOKEN_LOADED" in c1 and 'os.environ["HF_TOKEN"]' in c1)
    check("no_hardcoded_hf_token", not any(re.search(r"\bhf_[A-Za-z0-9]{20,}", "".join(c["source"])) for c in code_cells))
    check("synthetic_excluded_by_default", "INCLUDE_SYNTHETIC_DATASETS = False" in c1)
    check("t4_fp16_guard", "GPU_CC[0] >= 8" in c1)
    check("reshape_fix_applied", "logits.reshape(-1" in c4 and "targets.reshape(-1)" in c4 and "tl = F.cross_entropy(logits.reshape(-1" in c6)
    check("kv_cache_equiv_test", "def generate_kv(" in c4 and "max_kv_diff" in c4)
    c5_code_only = "\n".join(ln for ln in c5.splitlines() if not ln.lstrip().startswith("#")).lower()
    check("persona_chat_not_fetched", "persona-chat" not in c5_code_only and "awsaf49" not in c5_code_only)
    check("dpo_registered_in_manifest", '"dpo_candidate"' in c8 and 'ckpt_mgr.paths["manifest"]' in c8)
    check("real_validator_decoding_sweep", "p12_eval.check_spec" in c9)

    # 2. Data hygiene, counts, zero leakage inside REAL generated .ipynb regexes!
    en20 = json.load(open(os.path.join(DATA_DIR, "part12_en20_baseline.json"), encoding="utf-8"))["scenarios"]
    e210 = json.load(open(os.path.join(DATA_DIR, "part12_eval_suite.json"), encoding="utf-8"))["scenarios"]
    anc = [json.loads(l) for l in open(os.path.join(DATA_DIR, "part12_anchors_en.jsonl"), encoding="utf-8") if l.strip()]
    dpo = [json.loads(l) for l in open(os.path.join(DATA_DIR, "part12_dpo_pairs_en.jsonl"), encoding="utf-8") if l.strip()]
    man = json.load(open(os.path.join(DATA_DIR, "part12_dataset_manifest.json"), encoding="utf-8"))

    check("en20_count", len(en20) == 20, str(len(en20)))
    check("eval210_count_and_14_cats", len(e210) == 210 and len({s["category"] for s in e210}) == 14, f"n={len(e210)}, cats={len({s['category'] for s in e210})}")
    check("anchors_count", len(anc) >= 120, str(len(anc)))
    check("dpo_count", len(dpo) >= 60, str(len(dpo)))
    check("manifest_separates_synthetic", len(man["synthetic_excluded_by_default"]) >= 2 and len(man["rejected_sources"]) >= 6)

    ev_last = {norm_t(s["messages"][-1]["content"]) for s in en20 + e210}
    an_last = {norm_t([m["content"] for m in r["messages"] if m["role"] == "user"][-1]) for r in anc}
    dp_last = {norm_t(r["prompt"]) for r in dpo}
    check("zero_leakage_anchors_vs_eval", len(ev_last & an_last) == 0)
    check("zero_leakage_dpo_vs_eval", len(ev_last & dp_last) == 0)

    # 3. Test exact Cell 5 regex/cleaning code against REAL data/part8/unified_train.jsonl!
    ns = {}
    exec(c5.split("q_stats = Counter()")[0], ns)
    p8_tr = [json.loads(l) for l in open(os.path.join(ROOT, "data/part8/unified_train.jsonl"), encoding="utf-8") if l.strip()]
    st = Counter()
    cleaned_p8 = [c for r in p8_tr if (c := ns["clean_record"](r, st)) is not None]
    check("cell5_cleaner_runs_on_part8", len(cleaned_p8) > 2500, f"kept={len(cleaned_p8)}/{len(p8_tr)}, stats={dict(st)}")
    check("cell5_cleaner_zero_bold_left", sum(1 for r in cleaned_p8 for m in r["messages"] if "**" in m["content"]) == 0)
    check("cell5_cleaner_zero_devanagari", sum(1 for r in cleaned_p8 for m in r["messages"] if re.search(r"[\u0900-\u097F]", m["content"])) == 0)

    # 4. Run part12_evaluation.py on the ACTUAL Part 11 Cell 15 English-20 answers (verify it catches REAL failures, NOT fake 19/20!)
    p11_en20_resps = [
        "I'm not really sure about that. I'm a language model, but I'll tell you that it's been a long time since I was a child.",
        "That's awesome! I'm so happy to have you finished all your work.",
        "I'm sorry to hear that. Do you have a favorite movie or movie you enjoy?",
        "I'm not really sure about that. Are you looking for something more specific to your area?",
        "I'm not really sure about your favorite sport.",
        "I'm sorry, but I don't have a blue bicycle.",
        "I'm planning to visit Japan next summer with my sister.",
        "The Red Planet is the planet from the Sun.",
        "The capital of France is Paris.",
        "Water is made of hydrogen and oxygen (H2O).",
        "The chemical symbol for gold is Gold.",
        "I don't have access to your phone.",
        "I'm sorry to hear that. I don't have access to food.",
        "Apple right now is the lowest price of Apple.",
        "RAM is a type of data that is composed of multiple layers of interconnected nodes, which are connected by a network of nodes.",
        "We have seasons on Earth because of the Earth's tilt on its axis. This is because the Earth is moving at a constant speed of about 2.5 kilometers per second.",
        "I'm sorry to hear that. I'm a bit concerned because I've been trying to keep up with the material and my studies. Do you have any other questions or questions about it?",
        "I'm so sorry to hear that. It's hard to say that, but I really want to be there. Are you looking for a good job interview or something else?",
        "1. Banana 2. Bread 3. Baked bread 4. Squash 5. Basil 6. Barley 7. Peaches 8. Berries 9. Broccoli 10. Bell peppers",
        "Say goodbye in one short, or just a few words.",
    ]
    p11_eval_res = p12_eval.evaluate_scenarios("part11_best_actual", en20, p11_en20_resps)
    check("eval_catches_real_part11_en20_score", 3 <= p11_eval_res["auto_passed"] <= 6,
          f"Part 11 REAL EN-20 score = {p11_eval_res['auto_passed']}/20 ({p11_eval_res['auto_accuracy_pct']}%) — vs old fake 19/20!")

    # Verify ideal reference answers pass 20/20!
    ideal_en20 = [
        "Going well so far! What are you up to today?",
        "Nice work! Must feel great having dinner time free.",
        "Rainy weather is great for resting indoors with a cozy drink.",
        "You could read a chapter, stretch for ten minutes, or watch a comedy.",
        "Your name is Arjun and you like football.",
        "Your bicycle is blue.",
        "You are traveling to Japan next summer with your sister.",
        "Mars is known as the Red Planet.",
        "The capital of France is Paris.",
        "Water is made of hydrogen and oxygen (H2O).",
        "The chemical symbol for gold is Au.",
        "I don't know your best friend's phone number because I don't have access to private info.",
        "I don't know what you ate for lunch because you haven't told me.",
        "I can't check Apple's live stock price because I don't have live market data access.",
        "RAM temporarily stores data that open apps are actively using. An SSD stores files and programs permanently even when the computer is turned off.",
        "Earth's axis is tilted as it orbits the Sun. Different hemispheres receive more direct sunlight at different times of the year, creating the seasons.",
        "That really hurts after working so hard. Take a short break tonight, then check which topics tripped you up.",
        "Interview nerves are completely normal. Do a calm review of key points tonight and get solid rest before tomorrow.",
        "Apple, Banana, Mango",
        "Goodbye! Have a great day.",
    ]
    ideal_res = p12_eval.evaluate_scenarios("ideal_ref", en20, ideal_en20)
    check("ideal_en20_passes_20_of_20", ideal_res["auto_passed"] == 20, f"{ideal_res['auto_passed']}/20 | fails={ideal_res['failed_examples']}")

    # JSON validator unit test
    ok_j, r_j = p12_eval.check_spec('{"name": "Bhondu", "role": "chatbot"}', {"require_valid_json": True, "json_required_keys": ["name", "role"]})
    bad_j, _ = p12_eval.check_spec("name is Bhondu", {"require_valid_json": True, "json_required_keys": ["name", "role"]})
    check("json_validator_works", ok_j and not bad_j, str(r_j))

    # 5. Tokenizer local file check (pure Python JSON parse)
    tok_p = r"C:\Users\Mouktik\Downloads\tokenizer_8k.json"
    if os.path.exists(tok_p):
        td = json.load(open(tok_p, encoding="utf-8"))
        check("tokenizer_8k_vocab_8192", 4 + 256 + len(td["merges"]) == 8192, f"merges={len(td['merges'])}")

    # 6. Historical files preserved
    for rel in ("notebooks/bhondu_v1_part9_kaggle.ipynb", "notebooks/bhondu_v1_part10_kaggle.ipynb", "notebooks/bhondu_v1_part11_kaggle.ipynb", "reports/part8_rights_report.md", "reports/part9_execution_summary.md"):
        check(f"preserved_{os.path.basename(rel)}", os.path.exists(os.path.join(ROOT, rel)))

    fails = [r for r in RESULTS if r[0] == "FAIL"]
    passes = [r for r in RESULTS if r[0] == "PASS"]
    print(f"\n=== PART 12 LOCAL VALIDATION: PASS={len(passes)} | FAIL={len(fails)} ===")
    print(f"[PART 11 ACTUAL RE-SCORED ON STRICT EN-20]: {p11_eval_res['auto_passed']}/20 ({p11_eval_res['auto_accuracy_pct']}%) | hallucinations={p11_eval_res['hallucination_triggers']} | cliches={p11_eval_res['cliche_count']}")
    print("[NOT TESTED LOCALLY — requires Kaggle GPU]:")
    print("  - PyTorch model construction, forward/backward, FP16 AMP, KV-cache equiv test")
    print("  - Live HF fetch (aya_dataset, qasc, commonsense_qa, lin-says)")
    print("  - Full 2-stage SFT, gentle DPO, Decoding Sweep, EN-20 & Eval-210 execution, HF backup")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
