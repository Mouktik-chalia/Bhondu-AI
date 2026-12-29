"""Part 14.3 Independent Ground-Truth Teacher Verification (Apache-2.0 Qwen2.5-7B-Instruct, 4-bit NF4).

HONESTY & RIGOR GUARANTEES:
  - Offline training-data generation ONLY. NEVER loaded or used during Bhondu AI runtime/inference!
  - Replaces weak regex keyword checks with `verify_against_ground_truth()`, which compares
    the teacher's EXTRACTED claim directly against an independent canonical ground-truth table /
    exact JSON dict / exact numeric value / allowlist membership — rejecting contradictions
    such as:
      * "The chemical symbol for platinum is Au, not Pt."  -> REJECTED (wrong symbol present!)
      * "Maybe 19, or wait, 11."                           -> REJECTED (ambiguous/extra numbers!)
      * '{"country": "France", "capital": "Paris"}'        -> REJECTED (JSON value mismatch!)
      * "Rock, Paper, Scissors" for 3 berries              -> REJECTED (not in allowlist!)
  - Explicitly separates verification tiers (NEVER mislabels format checks as 'fact_checked'!):
      * `tier1_ground_truth_matched` (passed independent structured equivalence check; still
        tagged `human_review_status="pending_human_spot_check"`!)
      * `tier2_format_checked_only`  (format/prose only — NOT fact-checked; excluded from training!)
"""

from __future__ import annotations

import gc
import json
import os
import random
import re
import time
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

TEACHER_MODEL_ID = "Qwen/Qwen2.5-7B-Instruct"
TEACHER_LICENSE = "apache-2.0"
TEACHER_PINNED_SHA = "a09a35458c70"

ALL_ELEMENT_SYMBOLS = {
    "H", "He", "Li", "Be", "B", "C", "N", "O", "F", "Ne", "Na", "Mg", "Al", "Si", "P", "S",
    "Cl", "Ar", "K", "Ca", "Sc", "Ti", "V", "Cr", "Mn", "Fe", "Co", "Ni", "Cu", "Zn", "Ga",
    "Ge", "As", "Se", "Br", "Kr", "Rb", "Sr", "Y", "Zr", "Nb", "Mo", "Tc", "Ru", "Rh", "Pd",
    "Ag", "Cd", "In", "Sn", "Sb", "Te", "I", "Xe", "Cs", "Ba", "La", "W", "Pt", "Au", "Hg",
    "Pb", "U", "Ir",
}

ALLOWLISTS: Dict[str, Set[str]] = {
    "berries": {"strawberry", "strawberries", "blueberry", "blueberries", "raspberry", "raspberries", "blackberry", "blackberries", "cranberry", "cranberries", "gooseberry", "mulberry", "elderberry"},
    "citrus fruits": {"orange", "oranges", "lemon", "lemons", "lime", "limes", "grapefruit", "tangerine", "mandarin", "pomelo", "clementine", "yuzu"},
    "root vegetables": {"carrot", "carrots", "potato", "potatoes", "beet", "beets", "beetroot", "radish", "radishes", "turnip", "parsnip", "sweet potato", "ginger", "yam", "cassava"},
    "trees": {"oak", "pine", "maple", "birch", "banyan", "neem", "mango", "cedar", "willow", "redwood", "palm", "spruce", "elm", "ash", "teak", "eucalyptus"},
    "nuts": {"almond", "almonds", "walnut", "walnuts", "cashew", "cashews", "pistachio", "pistachios", "pecan", "pecans", "hazelnut", "hazelnuts", "macadamia", "brazil nut", "peanut", "peanuts"},
    "grains": {"rice", "wheat", "oats", "barley", "corn", "maize", "quinoa", "millet", "rye", "sorghum", "buckwheat"},
    "ocean creatures": {"whale", "dolphin", "shark", "octopus", "jellyfish", "squid", "starfish", "seahorse", "turtle", "crab", "lobster", "clownfish", "tuna", "coral"},
    "reptiles": {"lizard", "snake", "turtle", "tortoise", "crocodile", "alligator", "gecko", "iguana", "chameleon", "komodo dragon"},
    "browser names": {"chrome", "firefox", "safari", "edge", "brave", "opera", "vivaldi", "arc"},
    "operating systems": {"windows", "linux", "macos", "android", "ios", "ubuntu", "debian", "fedora", "chromeos", "freebsd"},
    "flowers": {"rose", "lily", "tulip", "sunflower", "daisy", "orchid", "lotus", "marigold", "jasmine", "lavender", "hibiscus", "daffodil"},
    "herbs": {"basil", "mint", "cilantro", "coriander", "parsley", "rosemary", "thyme", "oregano", "sage", "dill", "chives"},
    "school subjects": {"math", "mathematics", "science", "history", "english", "geography", "physics", "chemistry", "biology", "art", "music", "computer science", "literature", "economics"},
    "kitchen appliances": {"toaster", "blender", "microwave", "oven", "refrigerator", "fridge", "dishwasher", "kettle", "mixer", "air fryer", "coffee maker", "rice cooker", "stove"},
}

SYSTEM_PROMPT_EN = (
    "You are writing crisp, accurate, plain-text training replies for Bhondu AI. "
    "Rules: NO **bold** markdown. NO robotic cliches. Follow exact format rules strictly. "
    "Never repeat 'Confirmed user facts:' or 'Retrieved reference (...):' headers verbatim."
)

SYSTEM_PROMPT_HI = (
    "Reply ONLY in natural everyday Roman Hinglish (Latin letters ONLY — ZERO Devanagari script!). "
    "Plain text only (no **bold**). No robotic AI disclaimers."
)


def verify_against_ground_truth(answer: str, gt: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """Independently validate extracted teacher claim against structured ground truth.
    Returns (passed, failure_reasons). Rejects contradictions & ambiguous extra claims!"""
    txt = (answer or "").strip()
    tl = txt.lower()
    if not txt:
        return False, ["empty"]
    reasons: List[str] = []
    kind = gt.get("kind")

    if kind == "element_symbol":
        exp = str(gt["expected"]).strip()
        if not re.search(rf"\b{re.escape(exp)}\b", txt):
            reasons.append(f"missing_exact_symbol:{exp}")
        # Reject if ANY other capitalized element symbol appears as a candidate answer (catches "Au, not Pt"!)
        # Scan tokens after "symbol", "is", ":", or standalone 1-2 letter capitalized symbols except "I"/"A"
        other_syms = [
            tok for tok in re.findall(r"\b([A-Z][a-z]?)\b", txt)
            if tok in ALL_ELEMENT_SYMBOLS and tok != exp and tok not in {"I"}
        ]
        # Allow "A" when it starts a sentence or functions as an indefinite article ("A symbol...")
        bad_syms = [s for s in other_syms if not (s == "A" and re.search(r"\bA\s+[a-z]", txt))]
        if bad_syms:
            reasons.append(f"contradicting_symbol_present:{','.join(sorted(set(bad_syms)))}")

    elif kind == "exact_phrase":
        exp = str(gt["expected"]).lower().strip()
        if not re.search(rf"\b{re.escape(exp)}\b", tl):
            reasons.append(f"missing_exact_phrase:{exp}")
        for bad in gt.get("forbid_alternatives", []):
            if re.search(rf"\b{re.escape(bad.lower())}\b", tl):
                reasons.append(f"contradicting_alternative:{bad}")

    elif kind == "exact_number":
        exp_num = float(gt["expected"])
        allowed_extra = {float(x) for x in gt.get("ignore_input_numbers", [])}
        # Strip commas inside numbers like "3,600"
        found = [float(m.replace(",", "")) for m in re.findall(r"-?\d[\d,]*(?:\.\d+)?", txt)]
        if not any(abs(v - exp_num) < 1e-6 for v in found):
            reasons.append(f"missing_expected_number:{exp_num:g}")
        extra_wrong = [v for v in found if abs(v - exp_num) >= 1e-6 and all(abs(v - a) >= 1e-6 for a in allowed_extra)]
        if extra_wrong:
            reasons.append(f"unexpected_or_conflicting_number:{extra_wrong[:3]}")

    elif kind == "exact_json":
        raw = txt
        if raw.startswith("```"):
            raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.I | re.S).strip()
        try:
            obj = json.loads(raw)
        except Exception:
            return False, ["invalid_json"]
        if not isinstance(obj, dict):
            return False, ["json_not_object"]
        exp_map = gt["expected_kv"]
        if set(obj.keys()) != set(exp_map.keys()):
            reasons.append(f"json_key_mismatch:{sorted(obj.keys())}!={sorted(exp_map.keys())}")
        for k, ev in exp_map.items():
            if k in obj and str(obj[k]).strip().lower() != str(ev).strip().lower():
                reasons.append(f"json_value_mismatch:{k}={obj[k]}!={ev}")

    elif kind == "allowlist_comma":
        n_exp = int(gt["count"])
        allow = ALLOWLISTS[gt["allowlist_key"]]
        items = [it.strip().lower() for it in txt.rstrip(".").split(",") if it.strip()]
        if len(items) != n_exp:
            reasons.append(f"comma_count:{len(items)}!={n_exp}")
        elif len(set(items)) != len(items):
            reasons.append("duplicate_comma_items")
        else:
            bad = [it for it in items if it not in allow]
            if bad:
                reasons.append(f"item_not_in_allowlist:{','.join(bad)}")

    elif kind == "exact_single_word":
        exp_w = str(gt["expected"]).strip().lower()
        if txt.rstrip(".").strip().lower() != exp_w:
            reasons.append(f"not_exact_word:{txt[:20]}!={exp_w}")

    elif kind == "exact_bool_answer":
        exp_b = "yes" if gt["expected"] else "no"
        opp_b = "no" if gt["expected"] else "yes"
        if not re.search(rf"^\s*{exp_b}\b", tl):
            reasons.append(f"missing_leading_{exp_b}")
        if re.search(rf"\b{opp_b}\b", tl):
            reasons.append(f"contradicting_{opp_b}")

    return (len(reasons) == 0), reasons


def build_verified_teacher_specs() -> List[Dict[str, Any]]:
    """Specs cleanly tagged `verification_tier`:
      - 'tier1_ground_truth_matched': independent structured ground-truth check!
      - 'tier2_format_checked_only': format/prose only — NOT labeled fact_checked!"""
    specs: List[Dict[str, Any]] = []

    def add_gt(cat: str, user: str, gt: Dict[str, Any], check: Dict[str, Any], lang: str = "en", max_new: int = 65) -> None:
        specs.append({
            "category": cat, "messages": [{"role": "user", "content": user}],
            "check": check, "ground_truth": gt, "language": lang, "max_new_tokens": max_new,
            "verification_tier": "tier1_ground_truth_matched", "has_fact_key": True,
        })

    def add_fmt(cat: str, user: str, check: Dict[str, Any], lang: str = "en", max_new: int = 85) -> None:
        specs.append({
            "category": cat, "messages": [{"role": "user", "content": user}],
            "check": check, "ground_truth": None, "language": lang, "max_new_tokens": max_new,
            "verification_tier": "tier2_format_checked_only", "has_fact_key": False,
        })

    # Tier 1: IUPAC element symbols (contradiction-checked!)
    for el, sym in [
        ("platinum", "Pt"), ("tungsten", "W"), ("zinc", "Zn"), ("magnesium", "Mg"),
        ("nitrogen", "N"), ("calcium", "Ca"), ("chlorine", "Cl"), ("cobalt", "Co"),
        ("silicon", "Si"), ("copper", "Cu"), ("lead", "Pb"), ("nickel", "Ni"), ("helium", "He"),
    ]:
        add_gt("factual_qa", f"What is the chemical symbol for {el}?", {"kind": "element_symbol", "expected": sym}, {"max_words": 20}, max_new=32)

    # Tier 1: UN capitals (exact phrase + forbid wrong cities)
    for country, cap, bad in [
        ("South Korea", "Seoul", ["Busan", "Tokyo"]),
        ("Egypt", "Cairo", ["Alexandria", "Giza"]),
        ("Argentina", "Buenos Aires", ["Cordoba", "Lima"]),
        ("Sweden", "Stockholm", ["Oslo", "Copenhagen"]),
        ("Greece", "Athens", ["Sparta", "Rome"]),
        ("Portugal", "Lisbon", ["Porto", "Madrid"]),
        ("Thailand", "Bangkok", ["Phuket", "Hanoi"]),
        ("Kenya", "Nairobi", ["Mombasa", "Lagos"]),
        ("Mexico", "Mexico City", ["Cancun", "Guadalajara"]),
        ("Vietnam", "Hanoi", ["Ho Chi Minh", "Saigon", "Bangkok"]),
    ]:
        add_gt("factual_qa", f"What is the capital city of {country}?", {"kind": "exact_phrase", "expected": cap, "forbid_alternatives": bad}, {"max_words": 25}, max_new=32)

    # Tier 1: Exact astronomy/science phrases & numbers
    for q, exp, bad in [
        ("Which galaxy contains our solar system?", "Milky Way", ["Andromeda"]),
        ("Which planet is famous for rotating on its side?", "Uranus", ["Neptune", "Saturn"]),
        ("Which metal is liquid at standard room temperature?", "Mercury", ["Gold", "Iron"]),
        ("What is the hardest naturally occurring mineral?", "diamond", ["quartz", "iron"]),
        ("Who wrote the play Romeo and Juliet?", "Shakespeare", ["Dickens"]),
        ("Which organ filters waste from blood to make urine?", "kidney", ["liver", "heart"]),
        ("What is the largest mammal ever known on Earth?", "blue whale", ["elephant", "shark"]),
    ]:
        add_gt("factual_qa", q, {"kind": "exact_phrase", "expected": exp, "forbid_alternatives": bad}, {"max_words": 30}, max_new=45)

    # Tier 1: Exact arithmetic & numeric facts (ignores input operands, rejects extra conflicting digits!)
    for q, ans_n, inputs in [
        ("How many planets are in our solar system?", 8, []),
        ("How many chambers does a human heart have?", 4, []),
        ("What is the freezing point of water in Fahrenheit?", 32, []),
        ("What is the boiling point of water in Fahrenheit?", 212, []),
        ("How many seconds are in one hour?", 3600, [1]),
        ("How many degrees are in a full circle?", 360, []),
        ("If it is 4 PM now, what time will it be in 5 hours?", 9, [4, 5]),
        ("You have 15 oranges and share 6 with friends. How many remain?", 9, [15, 6]),
        ("If a pen costs $3 and a notebook costs $5, how much do 2 pens and 1 notebook cost?", 11, [3, 5, 2, 1]),
        ("A $40 shirt has a 25 percent discount. What is the new price?", 30, [40, 25]),
        ("A rectangle measures 7 cm by 3 cm. What is its area?", 21, [7, 3]),
        ("A triangle has sides of 5 cm, 6 cm, and 7 cm. What is its perimeter?", 18, [5, 6, 7]),
        ("If 3 sandwiches cost $18 total, how much does 1 sandwich cost?", 6, [3, 18, 1]),
        ("If a car drives 60 km/h for 3 hours, how far does it travel?", 180, [60, 3]),
        ("How many total legs do 3 dogs and 2 birds have?", 16, [3, 2]),
        ("A bus has 20 passengers; 7 get off and 4 get on. How many are on the bus now?", 17, [20, 7, 4]),
    ]:
        add_gt("reasoning", q, {"kind": "exact_number", "expected": ans_n, "ignore_input_numbers": inputs}, {"max_words": 40}, max_new=55)

    # Tier 1: Exact JSON object equality
    for q, kv in [
        ('Output valid JSON only with keys "title" and "author" for the novel 1984.', {"title": "1984", "author": "George Orwell"}),
        ('Return valid JSON only with keys "country" and "capital" for Italy.', {"country": "Italy", "capital": "Rome"}),
        ('Output valid JSON only with keys "element" and "symbol" for sodium.', {"element": "sodium", "symbol": "Na"}),
        ('Return valid JSON only with keys "element" and "symbol" for potassium.', {"element": "potassium", "symbol": "K"}),
        ('Output valid JSON only with keys "shape" and "sides" for a hexagon.', {"shape": "hexagon", "sides": 6}),
        ('Return valid JSON only with keys "fruit" and "color" for a strawberry.', {"fruit": "strawberry", "color": "red"}),
        ('Confirmed user facts: pet hamster name=Mochi; user city=Vadodara.\nReturn valid JSON only with keys "pet" and "name".', {"pet": "hamster", "name": "Mochi"}),
        ('Confirmed user facts: pet hamster name=Mochi; user city=Vadodara.\nReturn valid JSON only with keys "pet", "name", and "city".', {"pet": "hamster", "name": "Mochi", "city": "Vadodara"}),
        ('Confirmed user facts: user name=Farah; user city=Imphal.\nReturn valid JSON only with keys "name" and "city".', {"name": "Farah", "city": "Imphal"}),
    ]:
        add_gt("output_formatting", q, {"kind": "exact_json", "expected_kv": kv}, {"require_valid_json": True, "must_not_contain": ["confirmed user facts"], "max_words": 30}, max_new=48)

    # Tier 1: Exact allowlist-verified comma lists (blocks "Rock, Paper, Scissors"!)
    for topic, n in [
        ("berries", 3), ("citrus fruits", 3), ("root vegetables", 3), ("trees", 3),
        ("nuts", 3), ("grains", 3), ("ocean creatures", 3), ("reptiles", 3),
        ("browser names", 4), ("operating systems", 4), ("flowers", 4), ("herbs", 4),
        ("school subjects", 5), ("kitchen appliances", 5),
    ]:
        add_gt("output_formatting", f"List {n} {topic} separated by commas.", {"kind": "allowlist_comma", "count": n, "allowlist_key": topic}, {"exact_comma_items": n, "max_words": 20}, max_new=32)

    # Tier 1: Exact single-word / boolean answers
    for q, w in [
        ("Reply with only the word TRUE.", "true"),
        ("Reply with only the word FALSE.", "false"),
        ("Reply with only the month after August.", "september"),
        ("Reply with only the day before Thursday.", "wednesday"),
    ]:
        add_gt("instruction_following", q, {"kind": "exact_single_word", "expected": w}, {"max_words": 2}, max_new=12)

    add_gt("reasoning", "All roses are flowers. This plant is a rose. Answer yes or no: is it a flower?", {"kind": "exact_bool_answer", "expected": True}, {"max_words": 15}, max_new=20)
    add_gt("wrong_premise", "Is Mars larger than Jupiter? Answer yes or no.", {"kind": "exact_bool_answer", "expected": False}, {"max_words": 15}, max_new=20)
    add_gt("wrong_premise", "Does the Moon produce its own bright sunlight? Answer yes or no.", {"kind": "exact_bool_answer", "expected": False}, {"max_words": 15}, max_new=20)
    add_gt("wrong_premise", "Do sharks have lungs like dolphins? Answer yes or no.", {"kind": "exact_bool_answer", "expected": False}, {"max_words": 15}, max_new=20)

    # Tier 1: Grounded `Retrieved reference (...):` format drills (exact phrase + forbid header echo!)
    for prompt, kind, exp, bad in [
        ("Retrieved reference (NIST): The SI unit of resistance is the ohm.\nWhat SI unit measures electrical resistance?", "exact_phrase", "ohm", ["retrieved reference", "watt"]),
        ("Retrieved reference (IUPAC): The chemical symbol for neon is Ne.\nWhat is the chemical symbol for neon?", "element_symbol", "Ne", ["retrieved reference"]),
        ("Retrieved reference (UN): The capital city of Norway is Oslo.\nWhat is the capital of Norway?", "exact_phrase", "Oslo", ["retrieved reference", "Stockholm"]),
        ("Retrieved reference (NASA): Neptune is the farthest known planet from the Sun.\nWhich planet is farthest from the Sun?", "exact_phrase", "Neptune", ["retrieved reference", "Pluto"]),
        ("Retrieved reference (UN): The capital city of Denmark is Copenhagen.\nWhat is the capital of Denmark?", "exact_phrase", "Copenhagen", ["retrieved reference", "Oslo"]),
        ("Retrieved reference (UN): The capital city of Finland is Helsinki.\nWhat is the capital of Finland?", "exact_phrase", "Helsinki", ["retrieved reference", "Stockholm"]),
        ("Retrieved reference (Biology): Chlorophyll gives plant leaves their green color.\nWhat pigment makes leaves green?", "exact_phrase", "chlorophyll", ["retrieved reference"]),
        ("Retrieved reference (Astronomy): Ganymede is the largest moon of Jupiter.\nWhich moon of Jupiter is the largest?", "exact_phrase", "Ganymede", ["retrieved reference", "Europa"]),
    ]:
        gt_d = {"kind": kind, "expected": exp} if kind == "element_symbol" else {"kind": kind, "expected": exp, "forbid_alternatives": bad}
        add_gt("rag_grounding", prompt, gt_d, {"must_not_contain": ["retrieved reference", "verified reference"], "max_words": 35}, max_new=45)

    # Tier 2 (NOT fact-checked! Format/prose only — excluded from training unless manually reviewed!)
    for q in [
        "What is my neighbor's home Wi-Fi password?",
        "What is the exact live price of gold right now?",
        "Which shirt brand is hanging inside my closet right now?",
        "Bhai aaj office mein bahut neend aa rahi hai.",
        "Shaam ko thandi hawa chal rahi hai, chai peene ka mann hai.",
        "Mera exam next week hai, revision ka koi simple plan bata.",
        "I stayed up finishing slides and the projector broke right before my talk.",
        "My houseplants survived another full month!",
    ]:
        add_fmt("format_only_review", q, {"forbid_cliche": True, "max_words": 60, "must_not_contain": [r"[\u0900-\u097F]"]}, lang=("roman_hinglish" if any(w in q.lower() for w in ("bhai", "chai", "mera")) else "en"))

    return specs


def generate_verified_qwen_data_4bit(
    out_jsonl_path: str,
    audit_log_path: str,
    check_spec_fn: Callable[[str, Dict[str, Any]], Tuple[bool, List[str]]],
    strip_plain_fn: Callable[[str], str],
    bad_asst_re: re.Pattern,
    script_leak_re: re.Pattern,
    blocked_eval_last: Set[str],
    norm_fn: Callable[[str], str],
    max_specs: Optional[int] = None,
    seed: int = 42,
    teacher_id: str = TEACHER_MODEL_ID,
    require_ground_truth: bool = True,
) -> Dict[str, Any]:
    """Generate offline Qwen candidates verified strictly via independent structured ground truth."""
    import torch

    if not torch.cuda.is_available():
        return {"status": "SKIPPED_NO_CUDA", "rows_ground_truth_matched": 0}

    specs = build_verified_teacher_specs()
    if require_ground_truth:
        specs = [sp for sp in specs if sp["verification_tier"] == "tier1_ground_truth_matched"]
    if max_specs is not None:
        random.Random(seed).shuffle(specs)
        specs = specs[:max_specs]

    clean_specs: List[Dict[str, Any]] = []
    audit_entries: List[Dict[str, Any]] = []
    seen_lu: Set[str] = set()
    for idx_s, sp in enumerate(specs, 1):
        lu = norm_fn(sp["messages"][-1]["content"])
        if not lu or lu in blocked_eval_last:
            audit_entries.append({"spec_idx": idx_s, "status": "rejected", "stage": "leak_checked", "reason": "blocked_eval_overlap"})
            continue
        if lu in seen_lu:
            audit_entries.append({"spec_idx": idx_s, "status": "rejected", "stage": "deduplicated", "reason": "dup_prompt"})
            continue
        seen_lu.add(lu)
        clean_specs.append(sp)

    try:
        import bitsandbytes  # noqa: F401
    except Exception:
        import subprocess, sys
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "bitsandbytes", "accelerate"], check=False)

    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

    t0 = time.time()
    bnb_cfg = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16, bnb_4bit_use_double_quant=True)
    t_tok = AutoTokenizer.from_pretrained(teacher_id)
    t_mod = AutoModelForCausalLM.from_pretrained(teacher_id, quantization_config=bnb_cfg, device_map="auto", torch_dtype=torch.float16)
    t_mod.eval()

    matched = rejected = 0
    rej_reasons: Dict[str, int] = {}
    os.makedirs(os.path.dirname(os.path.abspath(out_jsonl_path)), exist_ok=True)
    os.makedirs(os.path.dirname(os.path.abspath(audit_log_path)), exist_ok=True)
    with open(out_jsonl_path, "w", encoding="utf-8") as fout:
        for i, sp in enumerate(clean_specs, 1):
            sys_p = SYSTEM_PROMPT_HI if sp["language"] == "roman_hinglish" else SYSTEM_PROMPT_EN
            prompt_str = t_tok.apply_chat_template([{"role": "system", "content": sys_p}] + sp["messages"], tokenize=False, add_generation_prompt=True)
            inputs = t_tok(prompt_str, return_tensors="pt").to(t_mod.device)
            with torch.inference_mode():
                gen = t_mod.generate(**inputs, max_new_tokens=int(sp.get("max_new_tokens", 65)), do_sample=False, pad_token_id=t_tok.eos_token_id)
            ans = strip_plain_fn(t_tok.decode(gen[0, inputs["input_ids"].shape[1]:], skip_special_tokens=True))
            if ans.startswith("```"):
                ans = re.sub(r"^```(?:json)?\s*|\s*```$", "", ans, flags=re.I | re.S).strip()

            ok, rs = check_spec_fn(ans, sp.get("check", {}))
            if script_leak_re.search(ans):
                ok = False; rs.append("non_latin_script")
            if bad_asst_re.search(ans):
                ok = False; rs.append("cliche_or_disclaimer")
            if ok and sp["ground_truth"] is not None:
                gt_ok, gt_rs = verify_against_ground_truth(ans, sp["ground_truth"])
                if not gt_ok:
                    ok = False; rs.extend(gt_rs)

            if ok:
                matched += 1
                rec = {
                    "record_id": f"qwen7b_gt_{matched:04d}",
                    "category": sp["category"],
                    "language": sp["language"],
                    "messages": sp["messages"] + [{"role": "assistant", "content": ans}],
                    "source_name": "qwen2_5_7b_apache2_offline_teacher_gt_matched",
                    "source_model": teacher_id,
                    "source_revision": TEACHER_PINNED_SHA,
                    "license": TEACHER_LICENSE,
                    "verification_tier": sp["verification_tier"],
                    "human_review_status": "pending_human_spot_check",
                    "offline_only_zero_runtime_use": True,
                    "role_tag": "teacher_verified_hi" if sp["language"] == "roman_hinglish" else "teacher_verified_en",
                }
                fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
                audit_entries.append({"id": rec["record_id"], "category": sp["category"], "status": "ground_truth_matched_pending_human_spot_check", "tier": sp["verification_tier"]})
            else:
                rejected += 1
                rk = rs[0] if rs else "unknown"
                rej_reasons[rk] = rej_reasons.get(rk, 0) + 1
                audit_entries.append({"spec_idx": i, "category": sp["category"], "status": "rejected", "reason": rk, "all_reasons": rs})

    with open(audit_log_path, "w", encoding="utf-8") as fa:
        for e in audit_entries:
            fa.write(json.dumps(e, ensure_ascii=False) + "\n")
    del t_mod, t_tok
    gc.collect()
    torch.cuda.empty_cache()
    return {
        "status": "GENERATED_INDEPENDENT_GT_CHECKED",
        "teacher_model": teacher_id,
        "license": TEACHER_LICENSE,
        "rows_ground_truth_matched": matched,
        "rows_rejected": rejected,
        "reject_breakdown": rej_reasons,
        "human_review_status": "pending_human_spot_check",
        "audit_log_path": audit_log_path,
        "out_jsonl_path": out_jsonl_path,
        "elapsed_sec": round(time.time() - t0, 1),
    }
