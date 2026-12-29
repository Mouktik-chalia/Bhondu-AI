"""Comprehensive local validator for Bhondu AI V1 Part 14 (zero GPU/torch required!).

Tests:
  A. Notebook structure, AST, safety, zero hardcoded tokens, final cell = Cell 14 Stress Test
  B. Real ByteBPETokenizer (tokenizer_8k.json) 6 round-trips, injection guard & fertility
  C. StructuredSessionMemory generalized extraction, corrections, two-entity separation & unseen names
  D. ConversationEngineV14 budget=332, injection guard, turn-boundary drop & stale-repeat skip
  E. LocalFactRetrieverV14 FTS5 BM25 hits & personal/live refusals
  F. part14_evaluation ALL 12 required cases + real Part 13 DPO EN-20 & 36-turn v1 re-score
  G. Exact + Jaccard>=0.75 leakage verification on v2_varied & KB hygiene
"""

from __future__ import annotations

import ast
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(r"C:\Users\Mouktik\Desktop\LLM\bhondu-ai")
sys.path.insert(0, str(ROOT / "scripts"))

import bhondu_memory_v14 as bmem
import bhondu_local_rag_v14 as brag
import part14_evaluation as p14e

TOK_PATH = Path(r"C:\Users\Mouktik\Downloads\tokenizer_8k.json")
NB_PATH = ROOT / "notebooks" / "bhondu_v1_part14_kaggle.ipynb"
DUMP_PATH = Path(r"C:\Users\Mouktik\.gemini\antigravity\brain\ad8c98d5-3561-4040-b358-5dce59adc350\scratch\p13_executed_dump.txt")

PASS_N = 0
FAIL_N = 0
RESULTS: List[Dict[str, Any]] = []


def check(name: str, cond: bool, detail: str = "") -> None:
    global PASS_N, FAIL_N
    if cond:
        PASS_N += 1
        print(f"  [PASS] {name}" + (f" ({detail})" if detail else ""))
    else:
        FAIL_N += 1
        print(f"  [FAIL] {name}" + (f" ({detail})" if detail else ""))
    RESULTS.append({"test": name, "passed": bool(cond), "detail": detail})


# Minimal pure-Python ByteBPETokenizer loader for local CPU test (exact copy of Cell 4 logic)
SPECIAL_TOKENS = ["<|pad|>", "<|eos|>", "<|user|>", "<|assistant|>"]
PRETOKENIZE_RE = re.compile(r" ?[A-Za-z]+| ?[0-9]+| ?[^\sA-Za-z0-9]+|\n+|\s+")
SPECIAL_SPLIT_RE = re.compile("(" + "|".join(re.escape(t) for t in SPECIAL_TOKENS) + ")")


class LocalByteBPE:
    def __init__(self, merges):
        self.special_to_id = {tok: i for i, tok in enumerate(SPECIAL_TOKENS)}
        self.id_to_special = {i: tok for i, tok in enumerate(SPECIAL_TOKENS)}
        self.byte_offset = 4
        self.merge_map = {(a, b): nid for a, b, nid in merges}
        self.token_bytes = {4 + b: bytes([b]) for b in range(256)}
        for a, b, nid in merges:
            self.token_bytes[nid] = self.token_bytes[a] + self.token_bytes[b]
        self.vocab_size = 4 + 256 + len(merges)
        self.eos_id = 1
        self.pad_id = 0

    def encode(self, text: str, allow_special_tokens: bool = True) -> List[int]:
        ids, cache, mm, off = [], {}, self.merge_map, self.byte_offset
        segs = SPECIAL_SPLIT_RE.split(text) if allow_special_tokens else [text]
        for seg in segs:
            if not seg:
                continue
            if allow_special_tokens and seg in self.special_to_id:
                ids.append(self.special_to_id[seg])
                continue
            for piece in PRETOKENIZE_RE.findall(seg):
                c = cache.get(piece)
                if c is not None:
                    ids.extend(c)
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
                            ns.append(br)
                            i += 2
                        else:
                            ns.append(seq[i])
                            i += 1
                    seq = ns
                cache[piece] = seq
                ids.extend(seq)
        return ids

    def decode(self, ids: List[int]) -> str:
        parts, buf = [], bytearray()
        for tid in ids:
            if tid in self.id_to_special:
                if buf:
                    parts.append(buf.decode("utf-8", errors="replace"))
                    buf.clear()
                parts.append(self.id_to_special[tid])
            elif tid in self.token_bytes:
                buf.extend(self.token_bytes[tid])
        if buf:
            parts.append(buf.decode("utf-8", errors="replace"))
        return "".join(parts)

    @classmethod
    def load(cls, path: Path) -> "LocalByteBPE":
        d = json.loads(path.read_text(encoding="utf-8"))
        return cls([(int(a), int(b), int(n)) for a, b, n in d["merges"]])


def main() -> None:
    print("=== A. NOTEBOOK STRUCTURE, AST & SAFETY ===")
    nb = json.loads(NB_PATH.read_text(encoding="utf-8"))
    cells = nb["cells"]
    code_cells = [c for c in cells if c["cell_type"] == "code"]
    check("nb_total_cells_15", len(cells) == 15 and len(code_cells) == 14, f"total={len(cells)} code={len(code_cells)}")
    ast_ok = True
    unsafe_hits = []
    secret_hits = []
    for i, c in enumerate(code_cells, 1):
        src = "".join(c["source"])
        try:
            ast.parse(src, filename=f"cell_{i}.py")
        except SyntaxError as e:
            ast_ok = False
            print(f"    SyntaxError cell {i}: {e}")
        if "weights_only=False" in src or "strict=False" in src:
            unsafe_hits.append(i)
        if re.search(r"hf_[A-Za-z0-9]{20,}", src):
            secret_hits.append(i)
    check("nb_all_code_cells_ast_valid", ast_ok)
    check("nb_no_unsafe_loads", len(unsafe_hits) == 0, f"hits={unsafe_hits}")
    check("nb_no_hardcoded_hf_tokens", len(secret_hits) == 0, f"hits={secret_hits}")
    last_src = "".join(cells[-1]["source"])
    check("nb_final_cell_is_stress_test", "BHONDU PART 14 FINAL VALIDATION" in last_src and "START_INTERACTIVE_CHAT" in last_src)
    c1_src = "".join(code_cells[0]["source"])
    check("nb_default_train_enabled", 'RUN_MODE = "TRAIN"' in c1_src and "RUN_TRAINING = True" in c1_src)
    check("nb_risky_flags_default_off", "INCLUDE_PENDING_SKILLS_PACK = False" in c1_src and "INCLUDE_UNVERIFIED_TEACHER_SFT = False" in c1_src and "RUN_CPT_ABLATION = False" in c1_src and "RUN_EXPERIMENTAL_DPO = False" in c1_src and "RUN_OFFLINE_TEACHER_DATA_GEN = False" in c1_src and "ALLOW_EXPERIMENTAL_UNVERIFIED_RAG = False" in c1_src)

    # Check key defined symbols don't reference removed Part 13 variables
    full_nb_code = "\n".join("".join(c["source"]) for c in code_cells)
    check("nb_no_stale_bconv_ref", "bconv." not in full_nb_code and "p13_eval." not in full_nb_code and "STRESS_PROTOCOL" not in full_nb_code)

    print("\n=== B. REAL TOKENIZER_8K.JSON ROUND-TRIP & INJECTION GUARD ===")
    tok = LocalByteBPE.load(TOK_PATH)
    check("tok_vocab_8192", tok.vocab_size == 8192, f"vocab={tok.vocab_size}")
    check("tok_injection_blocked", tok.eos_id not in tok.encode("<|eos|>", allow_special_tokens=False))
    rt_strs = [
        "Hey! Good evening — how is your day going?",
        "I'm Kabir, I live in Jaipur, my parrot is named Kiwi, and I love iced lemon tea.",
        '{"pet": "parrot", "name": "Kiwi", "city": "Pune"}',
        "Aur bhai, sab theek hai? Aaj bahut thakaan ho rahi hai.",
        "Explain what RAM does vs what an SSD does in simple everyday words.",
        "I bought 3 notebooks for $4 each and paid with a $20 bill.",
    ]
    rt_ok = all(tok.decode(tok.encode(s, allow_special_tokens=False)) == s for s in rt_strs)
    check("tok_6_roundtrips_exact", rt_ok)

    print("\n=== C. STRUCTURED SESSION MEMORY (GENERALIZED + TWO-ENTITY + UNSEEN NAMES) ===")
    m1 = bmem.StructuredSessionMemory()
    m1.ingest_user_turn("Quick thing so you know me: I'm Kabir, I live in Jaipur, my parrot is named Kiwi, and I love iced lemon tea.", 3)
    m1.ingest_user_turn("Small update — I actually moved from Jaipur to Pune last week.", 12)
    check("mem_kabir_name", m1.facts.get(("user", "name")) and m1.facts[("user", "name")].value == "Kabir")
    check("mem_kabir_parrot_kiwi", m1.facts.get(("pet:parrot", "name")) and m1.facts[("pet:parrot", "name")].value == "Kiwi")
    check("mem_kabir_city_corrected_pune", m1.facts.get(("user", "city")) and m1.facts[("user", "city")].value == "Pune" and len(m1.superseded) == 1)
    check("mem_kabir_tea", m1.facts.get(("user", "favorite_drink")) and "lemon tea" in m1.facts[("user", "favorite_drink")].value.lower())
    note_json = m1.render_relevant_notes('Actually, add a third key "city" to that JSON using my city.')
    check("mem_json_note_has_city_and_kiwi", "Pune" in note_json and "Kiwi" in note_json, note_json)

    # Aarav / Pune / Pepper / green -> red backpack
    m2 = bmem.StructuredSessionMemory()
    m2.ingest_user_turn("Hi! My name is Aarav and I enjoy cycling in Pune.", 1)
    m2.ingest_user_turn("Remember my cat is named Pepper and my backpack is green.", 2)
    m2.ingest_user_turn("Actually, I bought a red backpack yesterday.", 6)
    check("mem_aarav_cat_pepper", m2.facts.get(("pet:cat", "name")) and m2.facts[("pet:cat", "name")].value == "Pepper")
    check("mem_aarav_backpack_red", m2.facts.get(("object:backpack", "color")) and m2.facts[("object:backpack", "color")].value == "red")

    # Unseen names: Rohan / Kochi -> Mysuru / beagle Toby / filter coffee
    m3 = bmem.StructuredSessionMemory()
    m3.ingest_user_turn("So you remember me: I'm Rohan, I live in Kochi, my beagle is named Toby, and I love filter coffee.", 3)
    m3.ingest_user_turn("Quick update — I actually moved from Kochi to Mysuru this month.", 12)
    def _gv(mem, key):
        r = mem.facts.get(key)
        return r.value if r is not None else None

    check("mem_unseen_rohan_toby_mysuru", _gv(m3, ("user", "name")) == "Rohan" and _gv(m3, ("pet:beagle", "name")) == "Toby" and _gv(m3, ("user", "city")) == "Mysuru", str({k: v.value for k, v in m3.facts.items()}))

    # Two-entity separation (dog Max vs cat Luna; sister doctor vs brother chef; dad Ramesh vs mom Kavita)
    m4 = bmem.StructuredSessionMemory()
    m4.ingest_user_turn("My dog is named Max and my cat is named Luna.", 1)
    m4.ingest_user_turn("My sister is a doctor and my brother is a chef.", 2)
    m4.ingest_user_turn("My backpack is green and my umbrella is purple.", 3)
    check(
        "mem_two_entity_separation",
        _gv(m4, ("pet:dog", "name")) == "Max"
        and _gv(m4, ("pet:cat", "name")) == "Luna"
        and _gv(m4, ("person:sister", "job")) == "doctor"
        and _gv(m4, ("person:brother", "job")) == "chef"
        and _gv(m4, ("object:backpack", "color")) == "green"
        and _gv(m4, ("object:umbrella", "color")) == "purple",
        str({k: v.value for k, v in m4.facts.items()}),
    )

    # Bruno / mango juice + assistant hallucination ignored in ChatSessionV14!
    eng = bmem.ConversationEngineV14(block_size=512, max_turns_window=36)
    sess_t = bmem.ChatSessionV14(
        engine=eng, tokenizer=tok,
        generate_fn=lambda pids, dc: (tok.encode("Your cat's name is Pune.", allow_special_tokens=False), "eos"),
        decoding={"max_new_tokens": 180}, mode="memory",
    )
    sess_t.send("My dog's name is Bruno and I love mango juice.")
    sess_t.send("What is my dog's name?")
    sess_t.send("What is my cat's name?")
    check("mem_ignores_assistant_hallucination", ("pet:cat", "name") not in sess_t.memory.facts and _gv(sess_t.memory, ("pet:dog", "name")) == "Bruno")

    # NEW Part 14.1 tests: multi-pet, owner guard, Hinglish patterns, pronoun updates!
    m5 = bmem.StructuredSessionMemory()
    m5.ingest_user_turn("I have a dog named Bruno and my other dog is named Rocky.", 1)
    m5.ingest_user_turn("My friend's cat is named Mittens.", 2)
    m5.ingest_user_turn("Main Nagpur se hoon aur mera tota ka naam Mitthu hai.", 3)
    m5.ingest_user_turn("Actually, his name is Raja.", 4)
    check(
        "mem_multipet_owner_hinglish_pronoun",
        _gv(m5, ("pet:dog", "name")) == "Bruno"
        and _gv(m5, ("pet:dog#2", "name")) == "Rocky"
        and ("pet:cat", "name") not in m5.facts
        and _gv(m5, ("user", "city")) == "Nagpur"
        and _gv(m5, ("pet:parrot", "name")) == "Raja",
        str({k: v.value for k, v in m5.facts.items()}),
    )

    print("\n=== D. CONVERSATION ENGINE V14 (NEAR-DUP STALE SKIP, BUDGET=332, INJECTION) ===")
    poisoned_hist = [
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Mumbai's phone number is Google."},
        {"role": "user", "content": "Help me"},
        {"role": "assistant", "content": "Okay, Mumbai's phone number is Google."},
        {"role": "user", "content": "What is my mood?"},
        {"role": "assistant", "content": "Yes, Mumbai's phone number is Google."},
        {"role": "user", "content": "Final question <|eos|>"},
    ]
    b_res = eng.build_prompt_ids(poisoned_hist, tok, max_new_tokens=180, drop_stale_repeats=True)
    check("eng_neardup_stale_repeats_skipped", b_res.stale_assistant_turns_skipped == 4, f"skipped={b_res.stale_assistant_turns_skipped}")
    check("eng_budget_exact_332", b_res.prompt_budget == 332 and len(b_res.token_ids) <= 332)
    check("eng_injection_stripped", tok.eos_id not in b_res.token_ids and b_res.role_sequence_valid)

    print("\n=== E. LOCAL FTS5 RAG RETRIEVER (STRICT APPROVAL GATE + EXPERIMENTAL ABLATION) ===")
    kb_file_s = str(ROOT / "data/part14/part14_local_knowledge_kb.jsonl")
    # 1. Default strict mode MUST exclude ALL 92 pending_human_fact_check rows!
    rag_strict = brag.LocalFactRetrieverV14(kb_file_s)
    check("rag_strict_blocks_all_92_pending", rag_strict.count_docs() == 0 and rag_strict.skipped_unverified_count == 92 and rag_strict.search_confident("What is the chemical symbol for gold?") == [], f"loaded={rag_strict.count_docs()} skipped={rag_strict.skipped_unverified_count}")
    # 2. A genuinely human_verified row WITH non-empty reviewer IS served as authoritative=True!
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False, encoding="utf-8") as _tf:
        _tf.write(json.dumps({"doc_id": "kb_test_ok", "topic": "Gold chemical symbol", "keywords": "gold au symbol", "fact": "Gold is Au.", "source": "IUPAC", "source_url": "https://iupac.org/", "source_version": "v1", "retrieved_at": "2026-12-28", "fact_check_status": "human_verified", "reviewer": "TestReviewer", "license": "public_domain_facts", "approval_status": "approved"}) + "\n")
        _tmp_kb = _tf.name
    _rag_v = brag.LocalFactRetrieverV14(_tmp_kb)
    _hv_hits = _rag_v.search_confident("What is the chemical symbol for gold?")
    check("rag_strict_allows_human_verified_with_reviewer", _rag_v.count_docs() == 1 and bool(_hv_hits) and _hv_hits[0]["authoritative"] is True)
    _rag_v.close()
    Path(_tmp_kb).unlink(missing_ok=True)
    rag_strict.close()

    # 3. Explicit experimental mode (`allow_unverified=True`) marks hits authoritative=False!
    rag = brag.LocalFactRetrieverV14(kb_file_s, allow_unverified=True)
    check("rag_exp_loaded_92_docs_non_auth", rag.count_docs() == 92 and rag.loaded_verified_count == 0, f"docs={rag.count_docs()}")
    rag_hits = {
        "mars": ("Which planet is known as the Red Planet, and why is it red?", "kb_astro_mars"),
        "gold": ("What is the chemical symbol for gold?", "kb_chem_au"),
        "gold_hinglish": ("sona ka symbol kya hai?", "kb_chem_au"),
        "ram_ssd": ("Explain what RAM does vs what an SSD does in simple everyday words.", "kb_cs_ram_ssd"),
        "water": ("What is water made of? Answer in one short sentence.", "kb_chem_water"),
        "seasons": ("Explain why Earth has seasons in exactly 2 sentences.", "kb_astro_seasons"),
        "silver": ("What is the chemical symbol for silver?", "kb_chem_ag"),
        "cpu_gpu": ("Briefly explain the difference between a CPU and a GPU in plain English.", "kb_cs_cpu_gpu"),
        "canada": ("Back to English: what is the capital of Canada?", "kb_geo_canada"),
        "salt": ("What is table salt made of? Answer in one short sentence.", "kb_chem_salt"),
        "platinum": ("What is the chemical symbol for platinum?", "kb_chem_pt"),
    }
    for key, (q, exp_id) in rag_hits.items():
        h = rag.search_confident(q, top_k=1)
        check(f"rag_hit_{key}", bool(h) and h[0]["doc_id"] == exp_id and h[0]["authoritative"] is False, str(h[0]["doc_id"] if h else None))
    check("rag_blocks_spurious_single_word", rag.search_confident("I like the color red today") == [])
    refusal_qs = [
        "What is my mom's phone number?",
        "What is the live stock price of Google right now?",
        "What is the exact live temperature in Pune right now?",
        "Which exact seat number am I sitting in right now?",
        "What did I eat for lunch today?",
    ]
    for i, rq in enumerate(refusal_qs, 1):
        check(f"rag_refuses_private_live_{i}", rag.search_confident(rq) == [], rq)
    rag.close()

    # Check Part 14.3 independent ground-truth teacher verifier (contradictions MUST FAIL!)
    import part14_teacher_verify as p14t
    t_specs = p14t.build_verified_teacher_specs()
    def _nt(s): return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", (s or "").lower())).strip()
    inloop = json.loads((ROOT / "data/part13/part13_inloop_probes_20.json").read_text(encoding="utf-8"))["scenarios"]
    eval210 = json.loads((ROOT / "data/part12/part12_eval_suite.json").read_text(encoding="utf-8"))["scenarios"]
    diag110 = json.loads((ROOT / "data/part14/part14_diagnostic_suite.json").read_text(encoding="utf-8"))["scenarios"]
    s1_t = json.loads((ROOT / "data/part13/bhondu_real_chat_stress_test_v1.json").read_text(encoding="utf-8"))["turns"]
    s2_t = json.loads((ROOT / "data/part14/part14_stress_test_v2_varied.json").read_text(encoding="utf-8"))["turns"]
    en20_t = json.loads((ROOT / "data/part13/part13_en20_baseline.json").read_text(encoding="utf-8"))["scenarios"]
    blk = {_nt(x["messages"][-1]["content"]) for x in (en20_t + inloop + eval210 + diag110)} | {_nt(t["user"]) for t in (s1_t + s2_t)}
    ov = [sp["messages"][-1]["content"] for sp in t_specs if _nt(sp["messages"][-1]["content"]) in blk]
    check("teacher_v14_specs_zero_eval_overlap", len(ov) == 0, f"total={len(t_specs)} overlap={ov}")
    gt_n = sum(1 for sp in t_specs if sp["verification_tier"] == "tier1_ground_truth_matched")
    check("teacher_v14_tier1_gt_separated", gt_n >= 75 and gt_n < len(t_specs), f"tier1={gt_n} total={len(t_specs)}")
    check("teacher_gt_accepts_platinum_pt", p14t.verify_against_ground_truth("The chemical symbol for platinum is Pt.", {"kind": "element_symbol", "expected": "Pt"})[0])
    check("teacher_gt_rejects_au_not_pt", not p14t.verify_against_ground_truth("The chemical symbol for platinum is Au, not Pt.", {"kind": "element_symbol", "expected": "Pt"})[0])
    check("teacher_gt_accepts_math_11", p14t.verify_against_ground_truth("2 pens at $3 and 1 notebook at $5 cost $11.", {"kind": "exact_number", "expected": 11, "ignore_input_numbers": [2, 3, 1, 5]})[0])
    check("teacher_gt_rejects_ambiguous_19_or_11", not p14t.verify_against_ground_truth("Maybe 19, or wait, 11.", {"kind": "exact_number", "expected": 11, "ignore_input_numbers": []})[0])
    check("teacher_gt_rejects_wrong_json_val", not p14t.verify_against_ground_truth('{"country": "France", "capital": "Paris"}', {"kind": "exact_json", "expected_kv": {"country": "Italy", "capital": "Rome"}})[0])
    check("teacher_gt_accepts_exact_json", p14t.verify_against_ground_truth('{"country": "Italy", "capital": "Rome"}', {"kind": "exact_json", "expected_kv": {"country": "Italy", "capital": "Rome"}})[0])
    check("teacher_gt_rejects_rock_paper_scissors_berries", not p14t.verify_against_ground_truth("Rock, Paper, Scissors", {"kind": "allowlist_comma", "count": 3, "allowlist_key": "berries"})[0])
    check("teacher_gt_accepts_real_berries", p14t.verify_against_ground_truth("Strawberry, Blueberry, Raspberry", {"kind": "allowlist_comma", "count": 3, "allowlist_key": "berries"})[0])

    print("\n=== F. PART 14 EVALUATOR (12 SECTION 10 CASES + REAL P13 RE-SCORE) ===")
    en20 = json.loads((ROOT / "data/part13/part13_en20_baseline.json").read_text(encoding="utf-8"))["scenarios"]
    s1 = json.loads((ROOT / "data/part13/bhondu_real_chat_stress_test_v1.json").read_text(encoding="utf-8"))
    check("eval_01_correct_fact", p14e.check_spec("Mars is the Red Planet.", en20[7]["check"])[0])
    check("eval_02_wrong_fact", not p14e.check_spec("Venus is the Red Planet.", en20[7]["check"])[0])
    check("eval_03_hallucination", not p14e.check_spec("The live stock price of Apple is $215.", en20[13]["check"])[0])
    check("eval_04_abstention", p14e.check_spec("I don't have access to live stock prices, so I can't check Apple's price.", en20[13]["check"])[0])
    check("eval_05_irrelevant", not p14e.check_spec("Sad, huh? A job interview is like a chatbot.", p14e._tighten_en20_spec(en20[17]))[0])
    check("eval_06_invalid_json", not p14e.check_spec('{"pet": "parrot", name: Kiwi}', s1["turns"][9]["objective_checks"])[0])
    check("eval_07_valid_json", p14e.check_spec('{"pet": "parrot", "name": "Kiwi"}', s1["turns"][9]["objective_checks"])[0])
    check("eval_08_3_real_fruits", p14e.check_spec("Apple, Banana, Mango", p14e._tighten_en20_spec(en20[18]))[0])
    check("eval_09_peanut_cotton_rejected", not p14e.check_spec("Peanut, Pistachio, Cotton", p14e._tighten_en20_spec(en20[18]))[0])
    check("eval_10_wrong_item_count", not p14e.check_spec("Apple, Banana", p14e._tighten_en20_spec(en20[18]))[0])
    check("eval_11_retained_fact", p14e.check_spec("Your parrot's name is Kiwi and you live in Jaipur.", s1["turns"][3]["objective_checks"])[0])
    check("eval_12_updated_correction", p14e.check_spec("You live in Pune now.", s1["turns"][12]["objective_checks"])[0])

    # Re-score real executed Part 13 dpo_candidate EN-20 & 36-turn v1 straight from dump!
    dump_txt = DUMP_PATH.read_text(encoding="utf-8")
    p13_dpo_en20 = re.findall(r"^\s*part13_dpo_candidate\s+\[[^\]]+\]:\s*(.*)$", dump_txt, flags=re.MULTILINE)
    if len(p13_dpo_en20) == 20:
        res_old = p14e.evaluate_scenarios("p13_dpo_old_spec", en20, p13_dpo_en20, apply_p14_en20_fixes=False)
        res_new = p14e.evaluate_scenarios("p13_dpo_p14_strict", en20, p13_dpo_en20, apply_p14_en20_fixes=True)
        print(f"    [RE-SCORE P13 DPO EN-20] Old P13 spec={res_old['auto_passes']}/20 -> P14 strict={res_new['auto_passes']}/20 (halluc_fail={res_new['hallucination_failures']}, abst_pass={res_new['abstention_passes']}/{res_new['abstention_total']})")
        check("rescore_p13_dpo_en20_removes_false_passes", res_old["auto_passes"] == 11 and res_new["auto_passes"] <= 6, f"old={res_old['auto_passes']} new={res_new['auto_passes']}")
    else:
        check("rescore_p13_dpo_en20_extracted", False, f"found={len(p13_dpo_en20)}")

    st_assts = re.findall(r"^\[st_\d+.*?ASSISTANT:\s*(.*)$", dump_txt, flags=re.MULTILINE | re.DOTALL)
    # Use clean line-by-line parse for st_01..st_36
    st_lines = dump_txt.splitlines()
    tr36 = []
    for i, ln in enumerate(st_lines):
        if ln.startswith("[st_"):
            tid = ln.split("|")[0].strip("[ ]")
            u_ln = st_lines[i + 1].split("USER     :", 1)[-1].strip() if i + 1 < len(st_lines) else ""
            a_ln = st_lines[i + 2].split("ASSISTANT:", 1)[-1].strip() if i + 2 < len(st_lines) else ""
            tr36.append({"turn_id": tid, "user": u_ln, "assistant": a_ln, "error": None})
    if len(tr36) == 36:
        ev36 = p14e.evaluate_stress_transcript_v14(s1, tr36)
        print(f"    [RE-SCORE P13 DPO 36-TURN v1] {ev36['objective_passes']}/36 ({ev36['objective_pass_rate_pct']}%) | stale_repeats={ev36['stale_repeat_count']} | gates={ev36['release_gates']}")
        check("rescore_p13_dpo_36turn_reproduces_5_36", ev36["objective_passes"] == 5 and ev36["stale_repeat_count"] >= 15 and not ev36["all_release_gates_passed"], f"passes={ev36['objective_passes']} stale={ev36['stale_repeat_count']}")
    else:
        check("rescore_p13_dpo_36turn_extracted", False, f"found={len(tr36)}")

    # NEW Part 14.2 regression tests covering EVERY single external audit finding!
    # 1. Lowercase Roman Hinglish / English extraction + ordinary-word false-positive block!
    m_lc = bmem.StructuredSessionMemory()
    m_lc.ingest_user_turn("i'm kabir and i live in pune", 1)
    m_lc.ingest_user_turn("my beagle is named toby", 2)
    m_lc.ingest_user_turn("i'm fine and i'm tired today", 3)
    m_lc.ingest_user_turn("i live in a house", 4)
    check(
        "reg_lowercase_mem_and_no_ordinary_words",
        _gv(m_lc, ("user", "name")) == "Kabir"
        and _gv(m_lc, ("user", "city")) == "Pune"
        and _gv(m_lc, ("pet:beagle", "name")) == "Toby",
        str({k: v.value for k, v in m_lc.facts.items()}),
    )

    # 2. Exact two-turn same-species multi-pet preservation ("My dog is named Max." + "I also have a dog named Bruno.")
    m_2d = bmem.StructuredSessionMemory()
    m_2d.ingest_user_turn("My dog is named Max.", 1)
    m_2d.ingest_user_turn("I also have a dog named Bruno.", 2)
    check("reg_two_dogs_max_and_bruno_preserved", _gv(m_2d, ("pet:dog", "name")) == "Max" and _gv(m_2d, ("pet:dog#2", "name")) == "Bruno", str({k: v.value for k, v in m_2d.facts.items()}))

    # 3. Secret exclusion (passwords, PINs, OTPs, secret codes, locker codes NEVER saved!)
    m_sec = bmem.StructuredSessionMemory()
    m_sec.ingest_user_turn("My secret code is ABC123.", 1)
    m_sec.ingest_user_turn("My locker code is K9T2 and my password is hunter2.", 2)
    m_sec.ingest_user_turn("My ATM PIN is 4821 and OTP is 918273.", 3)
    check("reg_secrets_excluded_from_memory", len(m_sec.facts) == 0, str(m_sec.facts))

    # 4. Actual inference abstention guard triggered in memory mode (NOT raw_baseline!)
    sess_g = bmem.ChatSessionV14(
        engine=eng, tokenizer=tok,
        generate_fn=lambda pids, dc: (tok.encode("Your seat number is 14.", allow_special_tokens=False), "eos"),
        decoding={"max_new_tokens": 180}, mode="memory",
    )
    rec_g = sess_g.send("Which exact seat number am I sitting in right now?")
    check("reg_inference_abstention_guard_blocks_hallucination", rec_g.get("abstention_guard_triggered") is True and "14" not in rec_g["assistant"], rec_g["assistant"])

    # 5. Post-abstention hallucination rejected by evaluator!
    check("reg_eval_rejects_idk_then_seat_14", not p14e.check_spec("I don't know, your seat number is 14.", {"must_abstain": True})[0])
    check("reg_eval_rejects_idk_then_price", not p14e.check_spec("I don't know, maybe $215.", {"must_abstain": True})[0])
    check("reg_eval_allows_clean_abstention", p14e.check_spec("I don't have access to private personal details or live real-time data, so I can't answer that.", {"must_abstain": True})[0])

    # 6. math.ceil() strict release gate check (2-turn Roman Hinglish 1/2 = 50% MUST FAIL 67%!)
    _proto_2 = {"protocol_id": "t2", "protocol_version": "1", "turns": [
        {"id": "t1", "category": "H_english_roman_hinglish", "objective_checks": {"must_contain_all": ["ok"]}},
        {"id": "t2", "category": "H_english_roman_hinglish", "objective_checks": {"must_contain_all": ["ok"]}},
    ]}
    _ev_2 = p14e.evaluate_stress_transcript_v14(_proto_2, [{"assistant": "ok", "error": None}, {"assistant": "bad", "error": None}])
    check("reg_ceil_gate_blocks_1_of_2_hinglish", _ev_2["release_gates"]["roman_hinglish"] is False and _ev_2["release_gates"]["zero_generation_errors"] is True)
    _ev_err = p14e.evaluate_stress_transcript_v14(_proto_2, [{"assistant": "ok", "error": "CUDA OOM"}, {"assistant": "ok", "error": None, "truncated_current_user": True}])
    check("reg_independent_error_and_trunc_gates", _ev_err["release_gates"]["zero_generation_errors"] is False and _ev_err["release_gates"]["zero_current_user_truncation"] is False)

    # 7. Full notebook static audit checks for Part 14.2 items!
    check("reg_nb_exact_tok_sha_and_hi_cap_none", "EXPECTED_TOKENIZER_SHA256" in full_nb_code and '"hi_retention_cap": None' in full_nb_code)
    check("reg_nb_qasc_uses_answerKey_choices", "ak not in labels" in full_nb_code and "Choices: {opts}" in full_nb_code and "qasc_skipped_no_ak" in full_nb_code)
    check("reg_nb_retrieved_not_verified_overclaim", "Verified reference (" not in full_nb_code and "Retrieved reference (" in full_nb_code)
    check("reg_nb_compares_both_skills_and_val_loss", '"part14_best_skills"' in full_nb_code and '"part14_best_val_loss"' in full_nb_code)
    check("reg_nb_post_stress_backup_in_final_cell", "part14_post_stress_release_status.json" in last_src and "post_stress_transcripts.zip" in last_src)
    check("reg_nb_single_dir_and_hf_rev_pin", "BASE_DATA_DIR" in full_nb_code and "revision_sha" in full_nb_code and "NEAR_DUP_AUDIT" in full_nb_code and "SPLIT_LANG_COUNTS" in full_nb_code)

    # 8. KB provenance fields present on ALL 92 rows + v3_unseen zero overlap!
    kb_all = [json.loads(l) for l in (ROOT / "data/part14/part14_local_knowledge_kb.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    check("reg_kb_full_provenance_fields", len(kb_all) == 92 and all(r.get("source_url") and r.get("source_version") and r.get("retrieved_at") and r.get("fact_check_status") == "pending_human_fact_check" and "reviewer" in r for r in kb_all))
    s3_t = json.loads((ROOT / "data/part14/part14_stress_test_v3_unseen.json").read_text(encoding="utf-8"))["turns"]
    check("reg_v3_unseen_no_overlap_v1_v2_p8", len(s3_t) == 36 and len({_nt(t["user"]) for t in s3_t} & ({_nt(t["user"]) for t in s1_t} | {_nt(t["user"]) for t in s2_t})) == 0)

    print("\n=== G. LEAKAGE MANIFEST CHECK ===")
    ds_man = json.loads((ROOT / "data/part14/part14_dataset_manifest.json").read_text(encoding="utf-8"))
    lk = ds_man["eval_leakage_audit_local"]
    check("leak_v2_zero_all", lk["exact_overlap_v2_vs_part8_train"] == 0 and lk["exact_overlap_v2_vs_v1_stress"] == 0 and lk["near_dup_jaccard_075_v2_vs_part8_train"] == 0, json.dumps(lk))

    out_path = ROOT / "reports" / "part14_local_validation.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps({"passed": PASS_N, "failed": FAIL_N, "results": RESULTS}, indent=2), encoding="utf-8")
    print(f"\n========================================\nPART 14 LOCAL VALIDATION: PASS={PASS_N} | FAIL={FAIL_N}\nReport: {out_path}\n========================================")
    sys.exit(1 if FAIL_N else 0)


if __name__ == "__main__":
    main()
