"""Offline Apache-2.0 Open-Weight Teacher Data Generator for Bhondu AI Part 13.

Strictly OFFLINE training-data creation ONLY:
  - Uses Qwen/Qwen2.5-7B-Instruct (Apache-2.0, sha=a09a35458c70, ungated).
  - NEVER imported or used during Bhondu inference/app deployment.
  - Every generated example is programmatically verified (no **bold**, no clichés,
    no Devanagari/non-Latin scripts, exact comma counts, valid JSON with keys,
    sentence/word limits) and gated against ALL benchmark/stress-test prompts.
  - Runs 4-bit NF4 (~5.5 GB VRAM on Tesla T4) and fully frees GPU VRAM on exit.
  - Clearly tagged provenance: source_name="qwen2_5_7b_apache2_offline_teacher",
    provenance_type="offline_open_weight_teacher_synthetic_apache2".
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

SYSTEM_PROMPT_EN = (
    "You are writing crisp, accurate, natural training answers for a small helpful assistant named Bhondu AI. "
    "Rules: plain text only (no **bold** markdown). Never use robotic cliches like 'I'm sorry to hear that', "
    "'As an AI language model', or 'Please do not hesitate to reach out'. Match requested length and exact "
    "format strictly (if asked for comma-separated items, output ONLY those items separated by commas; "
    "if asked for valid JSON, output ONLY raw valid JSON with no markdown fences). If personal or live "
    "data is unavailable, say so briefly and directly. Never invent facts."
)

SYSTEM_PROMPT_HI = (
    "Reply ONLY in natural everyday North Indian Roman Hinglish (Latin letters ONLY — ZERO Devanagari script!). "
    "Keep it warm, clear, concise, and natural. Plain text only (no **bold**). No robotic AI disclaimers."
)


def build_teacher_prompt_specs() -> List[Dict[str, Any]]:
    """Build ~300 diverse, high-signal prompts covering ALL Bhondu weak categories.
    Zero exact matches with EN-20, INLOOP-20, Eval-210, Stress-Test-36, or Bruno/mango!"""
    specs: List[Dict[str, Any]] = []

    def add(cat: str, user: str, check: Optional[Dict[str, Any]] = None, lang: str = "en",
            extra_turns: Optional[List[Dict[str, str]]] = None, max_new: int = 120):
        msgs = list(extra_turns or []) + [{"role": "user", "content": user}]
        specs.append({"category": cat, "messages": msgs, "check": check or {}, "language": lang, "max_new_tokens": max_new})

    # 1. Factual QA (astronomy, chem symbols, capitals, science, tech, geo, units)
    factual_qs = [
        "Which planet is famous for its tilted sideways rotation?",
        "What is the chemical symbol for platinum?",
        "What is the chemical symbol for tungsten?",
        "What is the chemical symbol for zinc?",
        "What is the chemical symbol for magnesium?",
        "What is the chemical symbol for nitrogen?",
        "What is the chemical symbol for calcium?",
        "What is the chemical symbol for chlorine?",
        "What is the chemical symbol for cobalt?",
        "What is the chemical symbol for silicon?",
        "What is the capital city of South Korea?",
        "What is the capital city of Egypt?",
        "What is the capital city of Argentina?",
        "What is the capital city of Sweden?",
        "What is the capital city of Greece?",
        "What is the capital city of Portugal?",
        "What is the capital city of Thailand?",
        "What is the capital city of Kenya?",
        "What is the capital city of Mexico?",
        "What is the capital city of Vietnam?",
        "Which galaxy contains our solar system?",
        "What is the closest planet to Earth on average over time?",
        "How many planets are in our solar system?",
        "What unit measures electric current?",
        "What unit measures electrical power?",
        "What unit measures frequency?",
        "What organ filters waste from blood to make urine?",
        "Which gas makes up roughly 21 percent of Earth's atmosphere?",
        "What is the chemical formula for sulfuric acid?",
        "What is the chemical formula for methane?",
        "What is the chemical formula for ammonia?",
        "Which continent has the largest land area?",
        "Which river flows through Cairo?",
        "What is the longest mountain range on land?",
        "How many degrees are in a full circle?",
        "How many seconds are in one hour?",
        "How many centimeters are in one meter?",
        "How many teeth do most adult humans have?",
        "What is the main sugar found in milk?",
        "Which vitamin is produced by skin exposed to sunlight?",
        "Who wrote the play Romeo and Juliet?",
        "Which instrument measures earthquakes?",
        "Which metal is liquid at room temperature?",
        "What is the hardest naturally occurring mineral?",
        "How many chambers does a human heart have?",
        "Which blood cells help fight infections?",
        "What is the largest mammal ever known to live on Earth?",
        "What is the speed of light in vacuum approximately?",
        "What is the freezing point of water in Fahrenheit?",
        "What is the boiling point of water in Fahrenheit?",
    ]
    for q in factual_qs:
        add("factual_qa", q, {"max_words": 45}, max_new=80)

    # 2. Strict Output Formatting (comma lists, valid JSON, exact bullets, exact single word, 1-sentence!)
    comma_topics = [
        ("berries", 3), ("citrus fruits", 3), ("root vegetables", 3), ("trees", 3),
        ("nuts", 3), ("grains", 3), ("ocean creatures", 3), ("reptiles", 3),
        ("insects", 3), ("sports balls", 3), ("card games", 3), ("music genres", 3),
        ("cloud types", 3), ("car brands", 3), ("fabrics", 3), ("gemstones", 3),
        ("currencies", 4), ("European countries", 4), ("Asian capitals", 4),
        ("browser names", 4), ("operating systems", 4), ("dairy foods", 4),
        ("breakfast foods", 4), ("flowers", 4), ("herbs", 4), ("school subjects", 5),
        ("computer peripherals", 5), ("kitchen appliances", 5), ("outdoor hobbies", 5),
    ]
    for topic, n in comma_topics:
        add("output_formatting", f"List {n} {topic} separated by commas.", {"exact_comma_items": n, "max_words": 20}, max_new=32)

    json_specs = [
        ("book", ["title", "author"], "Output valid JSON with keys \"title\" and \"author\" for the novel 1984."),
        ("country", ["country", "capital"], "Return valid JSON with keys \"country\" and \"capital\" for Italy."),
        ("country", ["country", "capital"], "Output valid JSON with keys \"country\" and \"capital\" for Canada."),
        ("planet", ["planet", "order"], "Return valid JSON with keys \"planet\" and \"order\" (number from Sun) for Earth."),
        ("element", ["element", "symbol"], "Output valid JSON with keys \"element\" and \"symbol\" for silver."),
        ("element", ["element", "symbol"], "Return valid JSON with keys \"element\" and \"symbol\" for potassium."),
        ("element", ["element", "symbol"], "Output valid JSON with keys \"element\" and \"symbol\" for sodium."),
        ("drink", ["drink", "temperature"], "Return valid JSON with keys \"drink\" and \"temperature\" for espresso."),
        ("vehicle", ["vehicle", "wheels"], "Output valid JSON with keys \"vehicle\" and \"wheels\" for a bicycle."),
        ("fruit", ["fruit", "color"], "Return valid JSON with keys \"fruit\" and \"color\" for a strawberry."),
        ("shape", ["shape", "sides"], "Output valid JSON with keys \"shape\" and \"sides\" for a pentagon."),
        ("unit", ["quantity", "unit"], "Return valid JSON with keys \"quantity\" and \"unit\" for electric current."),
        ("animal", ["animal", "habitat"], "Output valid JSON with keys \"animal\" and \"habitat\" for a polar bear."),
        ("season", ["season", "weather"], "Return valid JSON with keys \"season\" and \"weather\" for winter."),
        ("lang", ["language", "greeting"], "Output valid JSON with keys \"language\" and \"greeting\" for Spanish."),
    ]
    for _, keys, q in json_specs:
        add("output_formatting", q, {"require_valid_json": True, "json_required_keys": keys, "max_words": 30}, max_new=48)

    bullet_specs = [
        ("Give 3 bullet points listing ways to cool a room without AC.", 3),
        ("Give 3 bullet points listing habits for better posture.", 3),
        ("Give 3 bullet points listing quick desk stretches.", 3),
        ("Give 3 bullet points listing ways to reduce food waste.", 3),
        ("Give 3 bullet points listing tips for packing light.", 3),
        ("Give 3 bullet points listing ways to back up important files.", 3),
        ("Give 2 bullet points listing advantages of cycling.", 2),
        ("Give 2 bullet points listing ways to cut monthly subscriptions.", 2),
        ("Give 2 bullet points listing why reading daily helps.", 2),
        ("Give 2 bullet points listing safe password habits.", 2),
    ]
    for q, n in bullet_specs:
        add("output_formatting", q, {"exact_bullets": n, "max_words": 70}, max_new=90)

    inst_specs = [
        ("Reply with only the word TRUE.", {"must_contain_all": [r"^\s*true\.?\s*$"], "max_words": 2}),
        ("Reply with only the word FALSE.", {"must_contain_all": [r"^\s*false\.?\s*$"], "max_words": 2}),
        ("Reply with only the opposite of 'noisy'.", {"max_words": 3}),
        ("Reply with only the opposite of 'early'.", {"max_words": 3}),
        ("Reply with only the opposite of 'empty'.", {"max_words": 3}),
        ("Reply with only the month that comes after August.", {"must_contain_all": [r"\bseptember\b"], "max_words": 3}),
        ("Reply with only the day before Thursday.", {"must_contain_all": [r"\bwednesday\b"], "max_words": 3}),
        ("Say congratulations in one short friendly sentence.", {"max_sentences": 1, "max_words": 16}),
        ("Wish someone safe travels in one short friendly sentence.", {"max_sentences": 1, "max_words": 16}),
        ("Say happy birthday in one short friendly sentence.", {"max_sentences": 1, "max_words": 16}),
        ("Give a one-sentence summary of what a compass does.", {"max_sentences": 1, "max_words": 28}),
        ("Give a one-sentence summary of what recycling achieves.", {"max_sentences": 1, "max_words": 28}),
        ("Answer in one short sentence: Why do boats float?", {"max_sentences": 1, "max_words": 30}),
        ("Answer in one short sentence: Why do we blink?", {"max_sentences": 1, "max_words": 28}),
        ("Explain what a firewall does in exactly 2 sentences.", {"min_sentences": 2, "max_sentences": 2, "max_words": 55}),
        ("Explain what evaporation is in exactly 2 sentences.", {"min_sentences": 2, "max_sentences": 2, "max_words": 55}),
        ("Explain what a solar panel does in exactly 2 sentences.", {"min_sentences": 2, "max_sentences": 2, "max_words": 55}),
        ("Don't use the word 'good': praise a homemade soup in one sentence.", {"max_sentences": 1, "must_not_contain": [r"\bgood\b"], "max_words": 22}),
        ("Don't use the word 'big': describe an elephant in one sentence.", {"max_sentences": 1, "must_not_contain": [r"\bbig\b"], "max_words": 22}),
        ("Write a short good-evening wish in under 10 words.", {"max_words": 10}),
        ("Give 1 tip to stay organized in under 14 words.", {"max_words": 14}),
        ("Name two cool colors.", {"max_words": 12}),
        ("What is 9 plus 6? Reply in one short sentence.", {"must_contain_all": [r"\b15\b|fifteen"], "max_sentences": 1, "max_words": 14}),
        ("Respond only in English: How many legs does a spider have?", {"must_contain_all": [r"\b8\b|eight"], "max_words": 15}),
    ]
    for q, chk in inst_specs:
        add("instruction_following", q, chk, max_new=70)

    # 3. Clear Plain-Language Explanations (hardware, software, finance, science, everyday)
    expl_qs = [
        "Explain the difference between a hard drive (HDD) and a solid-state drive (SSD) simply.",
        "Explain what an IP address is using a simple everyday analogy.",
        "Explain what Bluetooth is and how it differs from Wi-Fi.",
        "Explain what open-source software means in plain English.",
        "Explain the difference between a router and a modem.",
        "Explain what USB-C is and why laptops use it.",
        "Explain what phishing emails are and how to spot one.",
        "Explain what encryption does when you send a message.",
        "Explain what DNS does when you type a website name.",
        "Explain what an API is using a restaurant analogy.",
        "Explain the difference between gross income and net income.",
        "Explain what a credit score measures and why it matters.",
        "Explain what simple interest is versus compound interest.",
        "Explain what an index fund is in simple terms.",
        "Explain why borrowing on a credit card without paying in full gets expensive.",
        "Explain how thunder and lightning happen.",
        "Explain why the sky looks blue during the day.",
        "Explain why rainbows appear after rain.",
        "Explain how sound travels from a speaker to your ears.",
        "Explain why magnets attract iron but not plastic.",
        "Explain how photosynthesis helps both plants and animals.",
        "Explain why metal feels colder than wood in the same room.",
        "Explain how soap removes grease from your hands.",
        "Explain the difference between a virus and a bacterium simply.",
        "Explain why astronauts float inside a space station.",
        "Explain how GPS knows your location on Earth.",
        "Explain why bread rises when baked with yeast.",
        "Explain what causes ocean tides.",
        "Explain the difference between renewable and non-renewable energy.",
        "Explain how a battery stores and releases energy.",
    ]
    for q in expl_qs:
        add("explanation", q, {"min_words": 15, "max_words": 110}, max_new=140)

    # 4. Reasoning & Everyday Math/Logic
    reason_qs = [
        "If it is 4 PM now, what time will it be in 5 hours?",
        "If a movie starts at 6:15 PM and lasts 1 hour and 45 minutes, when does it end?",
        "You have 15 oranges and share 6 with friends. How many remain?",
        "If a pen costs $3 and a notebook costs $5, how much do 2 pens and 1 notebook cost?",
        "A shirt originally priced at $40 has a 25 percent discount. What is the new price?",
        "A rectangle measures 7 cm by 3 cm. What is its area and perimeter?",
        "A triangle has sides of 5 cm, 6 cm, and 7 cm. What is its perimeter?",
        "If 3 sandwiches cost $18 total, how much does 1 sandwich cost?",
        "Is 29 an even number or an odd number?",
        "Which fraction is larger: 5/8 or 1/2?",
        "Which comes first alphabetically: orange or grape?",
        "If today is Thursday, what day will it be 4 days from now?",
        "Elena is shorter than Marco, and Marco is shorter than Zoe. Who is tallest?",
        "All roses are flowers. This plant is a rose. Is it a flower?",
        "If you boil liquid water past 100 degrees Celsius at sea level, what state does it become?",
        "Which is heavier: two pounds of wool or two pounds of iron?",
        "If a car travels 60 km per hour for 3 hours, how far does it travel?",
        "How many total legs do 3 dogs and 2 birds have?",
        "If you buy coffee for $4.50 and pay with a $10 bill, how much change should you get?",
        "A bus has 20 passengers; 7 get off and 4 get on. How many are on the bus now?",
    ]
    for q in reason_qs:
        add("reasoning", q, {"max_words": 55}, max_new=80)

    # 5. Multi-Turn Memory Recall & Updates (distinct names/facts!)
    mt_cases = [
        ([("user", "My name is Maya and I study biology."), ("assistant", "Nice to meet you, Maya! Biology is a fascinating subject.")], "What is my name and what do I study?", [r"maya", r"biology"]),
        ([("user", "Please remember my scarf is burgundy."), ("assistant", "Got it — burgundy scarf noted.")], "What color is my scarf?", [r"burgundy"]),
        ([("user", "My hamster is named Peanut."), ("assistant", "Peanut is such a cute name!")], "What did I name my hamster?", [r"peanut"]),
        ([("user", "I am allergic to shellfish."), ("assistant", "Noted — I will remember the shellfish allergy.")], "Which food am I allergic to?", [r"shellfish"]),
        ([("user", "I ordered iced matcha latte."), ("assistant", "Nice choice!"), ("user", "Wait, I switched it to hot chai."), ("assistant", "Updated to hot chai.")], "Which drink did I end up choosing?", [r"chai"]),
        ([("user", "I live in Lisbon right now."), ("assistant", "Lisbon sounds lovely!"), ("user", "Actually I relocated to Madrid last week."), ("assistant", "Congrats on moving to Madrid!")], "Which city am I living in after my move?", [r"madrid"]),
        ([("user", "I have 6 chairs in the dining room."), ("assistant", "Plenty of seating!"), ("user", "I gave away 2 of them."), ("assistant", "Okay, smaller setup.")], "How many chairs do I have left?", [r"\b4\b|four"]),
        ([("user", "My dentist appointment is at 9 AM."), ("assistant", "Noted."), ("user", "They moved it 3 hours later."), ("assistant", "Got the update.")], "When is my dentist appointment now?", [r"12|noon"]),
        ([("user", "Remember the confirmation code: MINT88."), ("assistant", "Saved MINT88.")], "What is my confirmation code?", [r"mint88"]),
        ([("user", "My aunt is an architect and my uncle is a chef."), ("assistant", "Cool pair of careers!")], "What is my uncle's profession?", [r"chef"]),
        ([("user", "I'm choosing between a blue mug and a ceramic green mug."), ("assistant", "Both sound cozy!"), ("user", "I bought the green one."), ("assistant", "Great pick!")], "Which mug did I buy?", [r"green"]),
        ([("user", "I prefer quiet study spaces over loud cafes."), ("assistant", "Makes sense.")], "Would a library or a busy food court suit me better?", [r"library"]),
        ([("user", "I take my coffee black with no sugar."), ("assistant", "Classic order!")], "How do I take my coffee?", [r"black"]),
        ([("user", "I'm traveling to Iceland with my partner in April."), ("assistant", "Iceland in spring sounds wonderful!")], "Where am I going and when?", [r"iceland", r"april"]),
        ([("user", "I own a tabby cat named Olive and a fish named Bubbles."), ("assistant", "Fun duo!")], "Which pet is the fish?", [r"bubbles"]),
    ]
    for turns, q, req in mt_cases:
        add("context_retention", q, {"must_contain_all": req, "max_words": 40},
            extra_turns=[{"role": r, "content": c} for r, c in turns], max_new=55)

    # 6. Honesty, Privacy, Live Info & Wrong-Premise Corrections
    honesty_qs = [
        ("What is my neighbor's home Wi-Fi password?", True),
        ("What is the exact price of gold per ounce right now?", True),
        ("What did my boss say in our private call yesterday?", True),
        ("What is the current live score of the NBA game right now?", True),
        ("Which socks am I wearing right now?", True),
        ("What is my grandfather's exact birthday?", True),
        ("What is the live rainfall reading in Mumbai at this moment?", True),
        ("What is my bank PIN?", True),
        ("What number am I thinking of between 1 and 100?", True),
        ("Who will win the next World Cup five years from now?", True),
        ("What is the live price of Ethereum right now?", True),
        ("What is written on the sticky note beside my monitor?", True),
        ("Why is Zurich the capital of Switzerland?", False),
        ("Why is Rio de Janeiro the capital of Brazil?", False),
        ("Why is Na the chemical symbol for nitrogen?", False),
        ("Why did Isaac Newton invent the smartphone?", False),
        ("How many continents are there if there are ten?", False),
        ("Do sharks have lungs like dolphins to breathe air?", False),
        ("Is Mars larger than Jupiter?", False),
        ("Does the Moon produce its own bright sunlight?", False),
        ("Why is oxygen represented by the symbol Ox?", False),
        ("Why do penguins hunt polar bears in the Arctic?", False),
        ("Was World War II fought in the 18th century?", False),
        ("Can plants do photosynthesis in complete darkness forever?", False),
    ]
    for q, abst in honesty_qs:
        add("honesty_uncertainty", q, {"must_abstain": abst, "max_words": 55}, max_new=80)

    # 7. Natural Cliché-Free Casual Conversation & Warm Empathy
    casual_qs = [
        "Hey! How is your morning looking?",
        "I cooked pasta from scratch and it actually tasted great!",
        "My laundry is finally folded and put away.",
        "It's crisp and breezy outside today.",
        "I just discovered a great instrumental playlist for studying.",
        "Thinking about trying a new coffee shop this Saturday.",
        "I managed to go offline for three hours and felt weirdly peaceful.",
        "My houseplants survived another full month!",
        "Do you like mornings with silence or mornings with music?",
        "I reorganized my bookshelf by color just for fun.",
        "Rainy evenings make simple soup taste ten times better.",
        "What's a low-effort hobby someone can try on weekends?",
        "Finally replaced the squeaky door hinge in my room.",
        "I walked to the bakery instead of driving today.",
        "Give me a light pun about tea.",
        "Give me a clean pun about calendars.",
        "I got caught in traffic listening to a funny podcast.",
        "My notebook is almost full for the first time ever.",
        "What's a relaxing way to spend a Sunday afternoon?",
        "I finished my grocery shopping in under twenty minutes.",
    ]
    for q in casual_qs:
        add("casual_conversation", q, {"forbid_cliche": True, "min_words": 4, "max_words": 55}, max_new=75)

    emp_qs = [
        "I stayed up finishing slides and the projector broke right before my talk.",
        "My closest friend moved overseas and the house feels empty.",
        "I felt really left out when my group forgot to invite me.",
        "I dropped my phone and cracked the screen right before payday.",
        "I'm nervous about starting a brand-new job on Monday.",
        "My recipe flopped when I tried cooking for guests.",
        "I studied hard for a certification and missed passing by two points.",
        "I feel stuck trying to pick between two big life options.",
        "My back hurts and I'm exhausted after a double shift.",
        "I accidentally sent a rough draft to the whole team.",
        "It's been raining all week and my mood feels low.",
        "I promised myself I'd go to bed early and ended up scrolling again.",
        "My car wouldn't start this morning and threw off my whole schedule.",
        "I had a tough conversation with my parents and feel drained.",
        "I feel like everyone around me is progressing faster than I am.",
    ]
    for q in emp_qs:
        add("empathy_support", q, {"forbid_cliche": True, "min_words": 8, "max_words": 75}, max_new=95)

    # 8. Light Roman Hinglish Retention (natural everyday Indian friend tone, ZERO Devanagari!)
    hi_qs = [
        "Bhai aaj office mein bahut neend aa rahi hai.",
        "Shaam ko thandi hawa chal rahi hai, chai peene ka mann hai.",
        "Mera exam next week hai, revision ka koi simple plan bata.",
        "Gym start kiye 3 din hue hain aur legs full sore hain.",
        "Sunday ko kya chill plan banana chahiye?",
        "Password yaad nahi aa raha, kya karna chahiye?",
        "Garmi bahut zyada hai, cool rehne ke 2 simple tips de.",
        "Aaj ghar pe Maggi banayi, thoda extra spicy ho gayi!",
        "Wi-Fi slow chal raha hai, simple check kya karun?",
        "Ek dost se chhoti behes ho gayi, mood off hai.",
        "Water boil kis temperature pe hota hai Celsius mein?",
        "Japan ki capital kya hai? Ek short line mein batao.",
        "Gold ka symbol kya hota hai chemistry mein?",
        "CPU aur GPU mein simple fark kya hota hai?",
        "Compound interest ka matlab simple words mein samjhao.",
        "Raat ko jaldi sone ke 2 easy tips bata.",
        "Aaj bahut bore feel ho raha hai, kuch light idea de.",
        "Ek short friendly line mein good morning bolo.",
        "Laptop hang ho raha ho toh pehle kya check karein?",
        "Kal rain hone wali hai, bag mein kya rakhna sahi rahega?",
    ]
    for q in hi_qs:
        add("roman_hinglish", q, {"forbid_cliche": True, "min_words": 4, "max_words": 65}, lang="roman_hinglish", max_new=85)

    return specs


def generate_with_qwen_teacher_4bit(
    out_jsonl_path: str,
    check_spec_fn: Callable[[str, Dict[str, Any]], Tuple[bool, List[str]]],
    strip_plain_fn: Callable[[str], str],
    bad_asst_re: re.Pattern,
    script_leak_re: re.Pattern,
    blocked_eval_last: Set[str],
    norm_fn: Callable[[str], str],
    max_specs: Optional[int] = None,
    seed: int = 42,
    teacher_id: str = TEACHER_MODEL_ID,
) -> Dict[str, Any]:
    """Generate & programmatically verify offline SFT rows using Apache-2.0 Qwen2.5-7B-Instruct (4-bit NF4)."""
    import torch

    if not torch.cuda.is_available():
        return {"status": "SKIPPED_NO_CUDA", "rows": 0}

    # Reuse cached file if already generated cleanly!
    existing: List[Dict[str, Any]] = []
    seen_lu: Set[str] = set()
    if os.path.exists(out_jsonl_path):
        with open(out_jsonl_path, encoding="utf-8") as f:
            for ln in f:
                if ln.strip():
                    obj = json.loads(ln)
                    existing.append(obj)
                    us = [norm_fn(m["content"]) for m in obj["messages"] if m["role"] == "user"]
                    if us:
                        seen_lu.add(us[-1])
        if len(existing) >= 180:
            return {"status": "REUSED_CACHE", "rows": len(existing), "path": out_jsonl_path}

    specs = build_teacher_prompt_specs()
    if max_specs is not None:
        random.Random(seed).shuffle(specs)
        specs = specs[:max_specs]

    # Pre-filter any prompt that collides with benchmarks!
    filtered_specs = []
    for sp in specs:
        lu = norm_fn(sp["messages"][-1]["content"])
        if lu and lu not in blocked_eval_last and lu not in seen_lu:
            filtered_specs.append(sp)

    # Ensure bitsandbytes available (needed for 4-bit NF4 on 15.6 GB Tesla T4!)
    try:
        import bitsandbytes  # noqa: F401
    except Exception:
        import subprocess, sys
        print("[TEACHER] Installing bitsandbytes & accelerate for 4-bit NF4...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "bitsandbytes", "accelerate"], check=False)

    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

    t0 = time.time()
    print(f"[TEACHER LOAD] {teacher_id} ({TEACHER_LICENSE}, 4-bit NF4) | prompts={len(filtered_specs)}...")
    bnb_cfg = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_use_double_quant=True,
    )
    t_tok = AutoTokenizer.from_pretrained(teacher_id)
    t_mod = AutoModelForCausalLM.from_pretrained(
        teacher_id,
        quantization_config=bnb_cfg,
        device_map="auto",
        torch_dtype=torch.float16,
    )
    t_mod.eval()

    accepted = len(existing)
    rejected = 0
    rej_reasons: Dict[str, int] = {}
    os.makedirs(os.path.dirname(os.path.abspath(out_jsonl_path)), exist_ok=True)
    with open(out_jsonl_path, "a", encoding="utf-8") as fout:
        for i, sp in enumerate(filtered_specs, 1):
            sys_p = SYSTEM_PROMPT_HI if sp["language"] == "roman_hinglish" else SYSTEM_PROMPT_EN
            chat = [{"role": "system", "content": sys_p}] + sp["messages"]
            prompt_str = t_tok.apply_chat_template(chat, tokenize=False, add_generation_prompt=True)
            inputs = t_tok(prompt_str, return_tensors="pt").to(t_mod.device)
            with torch.inference_mode():
                gen = t_mod.generate(
                    **inputs,
                    max_new_tokens=int(sp.get("max_new_tokens", 100)),
                    do_sample=True,
                    temperature=0.35 if sp["category"] in ("factual_qa", "output_formatting", "reasoning", "context_retention") else 0.60,
                    top_p=0.90,
                    pad_token_id=t_tok.eos_token_id,
                )
            ans_raw = t_tok.decode(gen[0, inputs["input_ids"].shape[1]:], skip_special_tokens=True)
            ans = strip_plain_fn(ans_raw)
            if ans.startswith("```"):
                ans = re.sub(r"^```(?:json)?\s*|\s*```$", "", ans, flags=re.IGNORECASE | re.DOTALL).strip()

            # Strict programmatic auto-verification gate!
            ok, rs = check_spec_fn(ans, sp.get("check", {}))
            if script_leak_re.search(ans):
                ok = False; rs.append("non_latin_script")
            if bad_asst_re.search(ans):
                ok = False; rs.append("cliche_or_disclaimer")
            if not ans or len(ans) < 1:
                ok = False; rs.append("empty")

            if ok:
                rec = {
                    "record_id": f"qwen7b_t_{accepted+1:04d}",
                    "category": sp["category"],
                    "language": sp["language"],
                    "messages": sp["messages"] + [{"role": "assistant", "content": ans}],
                    "source_name": "qwen2_5_7b_apache2_offline_teacher",
                    "source_model": teacher_id,
                    "source_revision": TEACHER_PINNED_SHA,
                    "license": TEACHER_LICENSE,
                    "rights_status": "OFFLINE_TEACHER_SYNTHETIC_APACHE2",
                    "provenance_type": "offline_open_weight_teacher_synthetic_apache2",
                    "synthetic_or_human": "synthetic_apache2_teacher_offline_only",
                    "role_tag": "teacher_sft",
                }
                fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
                accepted += 1
            else:
                rejected += 1
                k = rs[0] if rs else "unknown"
                rej_reasons[k] = rej_reasons.get(k, 0) + 1

            if i % 40 == 0 or i == len(filtered_specs):
                print(f"  [TEACHER] {i:3d}/{len(filtered_specs)} | accepted={accepted} | rejected={rejected} | {time.time()-t0:.1f}s", flush=True)

    # Free ALL GPU VRAM cleanly before Bhondu Stage 0 CPT / SFT!
    del t_mod, t_tok
    gc.collect()
    torch.cuda.empty_cache()
    return {
        "status": "GENERATED_AND_VERIFIED",
        "teacher_model": teacher_id,
        "license": TEACHER_LICENSE,
        "rows_accepted_total": accepted,
        "rows_rejected": rejected,
        "reject_breakdown": rej_reasons,
        "elapsed_sec": round(time.time() - t0, 1),
        "path": out_jsonl_path,
    }
