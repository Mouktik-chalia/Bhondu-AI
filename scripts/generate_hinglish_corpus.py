"""Deterministic offline structured generator for synthetic Roman Hinglish corpora.

Provides:
  - ``generate_pilot(seed=42)``: preserves Phase 31 500-example pilot API.
  - ``generate_expanded_pilot(count=5000, seed=42)``: Phase 32 5,000-example
    pilot across 10 conversational, educational, Indian context, and multi-turn
    categories.

HONESTY NOTE:
  No external LLM API is configured. Every generated record is deterministic,
  template-composed synthetic data explicitly marked ``origin: "synthetic"``,
  ``is_human_written: false``, and ``generation_method:
  "deterministic_structured_composer_v2"`` (or ``v1`` for the 500-row pilot).
  They are NOT human-written or LLM-generated conversations and are NOT
  approved for commercial training.
"""

from __future__ import annotations

import argparse
import json
import random
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

# ruff: noqa: E501

CATEGORY_TARGETS: dict[str, int] = {
    "everyday_conversations": 150,
    "simple_explanations": 100,
    "questions_and_answers": 100,
    "indian_everyday_contexts": 75,
    "technical_educational": 75,
}

# --- Phase 31 curated pools (kept intact for backward compatibility) ---

_EVERYDAY_OPENERS: tuple[tuple[str, str], ...] = (
    ("Bhai kya haal hai?", "Sab badhiya yaar! Tu bata, aaj ka din kaisa chal raha hai?"),
    ("Good morning! Neend poori hui?", "Haan thodi late soyi thi, but coffee ke baad fresh lag raha hai."),
    ("Aaj mood thoda off lag raha hai.", "Kya hua dost? Chahe toh share kar, halka feel hoga."),
    ("Dinner mein kya plan hai aaj?", "Simple dal chawal ya pulao soch raha hoon, light aur tasty."),
    ("Weekend pe free hai kya?", "Haan Sunday ko mostly free hoon, bata kya scene hai?"),
    ("Mujhe lag raha hai time bohot fast nikal raha hai.", "Sach mein yaar, abhi Monday tha aur dekhte dekhte week khatam."),
    ("Thoda break lena chahiye ab.", "Bilkul, 10 minute walk ya paani pee le, focus wapas aa jayega."),
    ("Tera favorite movie genre kaunsa hai?", "Mujhe mystery aur comedy dono pasand hain, light fun rehta hai."),
    ("Kal jaldi uthna hai yaar.", "Toh phone side pe rakh aur alarm set karke time se so ja."),
    ("Bahut kaam pending hai aaj.", "Ek list bana le aur sabse chhota task pehle finish kar, momentum banega."),
)
_EVERYDAY_CONTEXTS: tuple[tuple[str, str], ...] = (
    ("Office se wapas aa raha hoon.", "Safe travel yaar, ghar pahunch ke message kar dena."),
    ("Library mein baitha hoon padhne.", "Nice! Phone silent pe rakh aur ek solid session maar le."),
    ("Ghar pe bore ho raha hoon.", "Koi short documentary dekh le ya apna playlist sun ke walk kar aa."),
    ("Shaam ko chai peene chalte hain.", "Done deal, paanch baje ke aas paas milte hain."),
    ("Aaj gym jaane ka mann nahi hai.", "Koi na, light stretching kar le, bas consistency mat tod."),
    ("Doston ke saath catch-up plan hai.", "Maza aayega! Long time no see wala vibe hoga."),
    ("Aaj kitchen try karne ka mann hai.", "Awesome, easy recipe se start kar aur mast enjoy kar."),
    ("Baarish ki wajah se traffic slow hai.", "Patience rakh yaar, music chala aur aaram se drive kar."),
    ("Laptop battery low ho rahi hai.", "Jaldi charger laga de nahi toh kaam save kiye bina band ho jayega."),
    ("Thoda relax karne ka time mila.", "Mast, bina guilt ke enjoy kar — rest bhi zaroori hai."),
    ("Subah se meetings hi chal rahi hain.", "Oof, back-to-back calls tiring hoti hain. Short stretch le le."),
    ("Nayi kitab shuru ki hai maine.", "Sahi hai! First chapter kaisa laga, gripping hai?"),
    ("Ek chhota nap lene ka soch raha hoon.", "20 minute ka power nap best hota hai, zyada soya toh lazy lagta hai."),
    ("Room clean kar diya finally.", "Kya baat hai! Clean space se mind bhi clear feel hota hai."),
    ("Garmi kaafi badh gayi hai aaj.", "Haan hydration full rakh, nimbu paani ya coconut water try kar."),
)

_EXPLANATION_TOPICS: tuple[tuple[str, str], ...] = (
    ("gravity", "Gravity ek invisible pull hai jo har object ko Earth ki taraf kheenchta hai. Isiliye ball upar phenko toh neeche aati hai."),
    ("photosynthesis", "Photosynthesis wo process hai jisse plants sunlight, paani aur CO2 se apna khana banate hain aur oxygen release karte hain."),
    ("inflation", "Inflation ka simple matlab hai prices ka dheere-dheere badhna. Jo cheez pehle sasti thi, waqt ke saath thodi mehangi ho jaati hai."),
    ("cache memory", "Cache ek super-fast chhoti memory hoti hai jo CPU frequently used data ko turant access karne ke liye rakhta hai."),
    ("compound interest", "Compound interest mein sirf original amount pe nahi, balki pichhle interest pe bhi interest milta hai — isliye growth snowball jaisi hoti hai."),
    ("clouds", "Jab paani heat hoke vapour ban kar upar jaata hai aur thanda hota hai, toh tiny droplets milke clouds banate hain."),
    ("API", "API ek messenger ki tarah hai jo do software apps ko aapas mein baat karne aur data share karne mein madad karta hai."),
    ("ecosystem", "Ecosystem ek community hai jisme plants, animals aur environment sab ek doosre pe depend karke balance banate hain."),
    ("recursion", "Recursion matlab ek function apne aap ko chhoti problem solve karne ke liye call karta hai jab tak base case na aa jaaye."),
    ("electricity", "Electricity tiny particles (electrons) ke flow se banti hai jo wires ke through appliances ko power deti hai."),
)
_EXPLANATION_FRAMES: tuple[str, ...] = (
    "Mujhe {topic} simple words mein explain kar.",
    "{topic} kya hota hai yaar? Easy example de.",
    "Bhai {topic} samajhna thoda tough lag raha hai, short mein bata.",
    "Ek beginner ko {topic} kaise samjhaoge?",
    "Simple Hinglish mein {topic} ka concept clear kar de.",
    "Short note de {topic} ke baare mein.",
    "Real life analogy ke saath {topic} bata.",
    "Kya {topic} literally 2 lines mein samajh aa sakta hai?",
    "Exam revision ke liye {topic} recap kar de.",
    "Difference aur meaning bata {topic} ka.",
)

_QA_ITEMS: tuple[tuple[str, str], ...] = (
    ("Healthy sleep kitne hours ki honi chahiye?", "Mostly adults ke liye 7 se 9 ghante ki consistent sleep ideal maani jaati hai."),
    ("Focus improve karne ka easiest tip kya hai?", "Pomodoro try kar: 25 minute sirf ek task, phir 5 minute break. Phone doosre room mein rakh."),
    ("Paani peena kyun zaroori hai?", "Hydration se energy, digestion aur concentration better rehta hai, especially garmi mein."),
    ("Notes banana effective kaise banayein?", "Long paragraphs copy karne ki jagah bullet points aur apne words mein key ideas likh."),
    ("Time management mein pehla step kya hai?", "Aaj ke top 3 priorities likh le aur baaki cheezein baad ke liye park kar de."),
    ("Daily reading habit kaise start karein?", "Bas roz 10 pages ya 15 minute se start kar. Consistency size se zyada important hai."),
    ("Public speaking ka dar kaise kam karein?", "Pehle mirror ya phone camera ke saamne chhota practice kar, phir friends ke saamne bol."),
    ("Budget track karne ka simple tareeka?", "Income aur daily kharche ek simple sheet ya notebook mein weekly log karte ja."),
    ("Stress kam karne ke liye quick trick?", "Deep breathing try kar: 4 seconds inhale, 4 hold, 4 exhale. Turant calm feel hota hai."),
    ("Nayi skill jaldi kaise seekhein?", "Theory ke saath chhota practical project bana; hands-on practice se retention double hoti hai."),
)
_QA_FOLLOWUPS: tuple[str, ...] = (
    "Quick answer dena:",
    "Honestly bata,",
    "Practical tip ke saath bata,",
    "Seedha point pe aa:",
    "Ek beginner ke liye:",
    "Short aur useful version:",
    "Aaj se follow karne ke liye:",
    "Agar time kam ho toh:",
    "Without overcomplicating:",
    "Simple checklist style mein:",
)

_INDIAN_CONTEXTS: tuple[tuple[str, str], ...] = (
    ("Mumbai local train", "Peak hours mein rush bohot hota hai, toh bag aage rakh aur gate ke paas dhyaan se khada reh."),
    ("monsoon chai aur pakode", "Baarish shuru hote hi ghar mein masala chai aur garam pakode ka mood alag hi ban jaata hai."),
    ("Diwali safai", "Har ghar mein festival se pehle deep cleaning chalti hai — purani cheezein sort karke donate karna best idea hai."),
    ("summer load shedding", "Power cut ke liye phone aur power bank pehle se charged rakhna kaafi kaam aata hai."),
    ("train journey snacks", "Long train travel mein home-cooked paratha ya dry snacks hygiene aur taste dono ke liye safe rehte hain."),
    ("street food hygiene", "Chaat ya momos khate waqt clean stall aur fresh filtered water wala place choose karna smart hai."),
    ("wedding season shopping", "Last minute rush se bachne ke liye outfits aur matching accessories do hafte pehle finalize kar le."),
    ("cricket match screening", "Doston ke saath match dekhne ka maza hi kuch aur hai — snacks ready rakhna mat bhoolna."),
    ("exam result day", "Marks important hain, par ek result poori life decide nahi karta. Calm reh aur next step plan kar."),
    ("auto fare bargaining", "Ride lene se pehle meter ya fixed fare confirm kar lena always better rehta hai."),
    ("hostel mess food", "Kabhi-kabhi simple khana bhi comforting lagta hai; fruits aur sprouts side mein rakh le."),
    ("festival travel booking", "Diwali ya Holi ke tickets mahine bhar pehle book kar le, nahi toh waiting list tension deti hai."),
    ("morning walk in park", "Subah ki hawa fresh hoti hai aur park mein thoda chalne se mood poora din active rehta hai."),
    ("UPI payment check", "Payment karne se pehle receiver ka naam aur amount hamesha dobara check kar lena chahiye."),
    ("family dinner discussion", "Ghar walon ke saath baithke bina phone ke dinner karna sabse simple quality time hai."),
)
_INDIAN_FRAMES: tuple[str, ...] = (
    "{ctx} ke baare mein koi smart tip bata.",
    "Yaar {ctx} handle karne ka easy tareeka kya hai?",
    "India mein {ctx} ka experience kaisa rehta hai?",
    "{ctx} ke time kis baat ka dhyan rakhna chahiye?",
    "Short suggestion de {ctx} ke liye.",
)

_TECH_TOPICS: tuple[tuple[str, str], ...] = (
    ("Python lists vs tuples", "Lists mutable hoti hain (badal sakte ho), jabki tuples immutable hoti hain (ek baar ban gayi toh fix)."),
    ("Git commit hygiene", "Har logical change ka chhota clear commit message likh, taaki debugging aur rollback easy rahe."),
    ("SQLite FTS5", "SQLite FTS5 ek fast built-in full-text search index hai jo local devices pe BM25 ranking deta hai."),
    ("BPE tokenizer", "Byte-level BPE frequent character pairs ko merge karke words aur subwords ko compact token IDs banata hai."),
    ("overfitting", "Jab model training data ratt leta hai aur unseen validation data pe fail hota hai, usko overfitting kehte hain."),
    ("gradient clipping", "Gradient clipping bade gradients ko cap karta hai taaki training ke dauran loss explode na ho."),
    ("unit testing", "Unit tests chhote functions ko isolate karke check karte hain, jisse bugs jaldi pakde jaate hain."),
    ("temperature sampling", "Low temperature output ko predictable banata hai, aur high temperature zyada creative/random variety deta hai."),
    ("mixed precision FP16", "FP16 GPU memory kam use karta hai aur speed badhata hai, aur GradScaler numerical underflow se bachata hai."),
    ("context window", "Context window wo max token count hai jo model ek single forward pass mein dekh sakta hai."),
    ("weight tying", "Weight tying mein input token embedding aur output lm_head same matrix share karte hain, jisse params kam hote hain."),
    ("cosine learning rate schedule", "Cosine schedule warmup ke baad learning rate ko smoothly kam karta hai, jo stable convergence mein help karta hai."),
    ("deduplication before splitting", "Exact duplicates ko train/val/test split se pehle hatana zaroori hai warna validation leakage ho jaata hai."),
    ("cross-entropy loss", "Cross-entropy measure karta hai ki model ki predicted probability distribution actual next token se kitni door hai."),
    ("perplexity", "Perplexity cross-entropy loss ka exp() hai; kam perplexity ka matlab model next token pe kam confused hai."),
)
_TECH_FRAMES: tuple[str, ...] = (
    "Explain {topic} in simple Hinglish.",
    "Bhai {topic} kyun use karte hain? Short mein bata.",
    "This concept samajhna kaafi easy hai kya: {topic}?",
    "Interview ke liye {topic} ka crisp answer de.",
    "ML beginner ko {topic} kaise explain karoge?",
)


# --- Phase 32 expanded 10-category pools (5,000 distinct examples) ---

_V2_CATEGORIES: tuple[str, ...] = (
    "casual_daily",
    "friend_to_friend",
    "qa_detailed",
    "explanations_teaching",
    "college_student",
    "tech_programming",
    "shopping_money",
    "problem_solving",
    "multi_turn",
    "code_switching",
)

_V2_SUBJECTS: dict[str, tuple[str, ...]] = {
    "casual_daily": (
        "morning routine", "chai break", "evening walk", "grocery run", "laundry day",
        "cooking pasta", "weekend sleep-in", "traffic jam", "weather change", "power nap",
        "desk cleanup", "playlist update", "light dinner", "late night reading", "water reminder",
        "balcony sunset", "cold coffee", "rainy afternoon", "alarm snooze", "stretch session",
    ),
    "friend_to_friend": (
        "movie night", "road trip plan", "birthday surprise", "bad day vent", "new haircut",
        "cricket banter", "gym partner", "cafe meetup", "late reply joke", "music recommendation",
        "weekend trek", "game night", "nostalgic school story", "career switch chat", "book swap",
        "meme share", "coffee debate", "holiday plan", "fitness goal", "catch-up call",
    ),
    "qa_detailed": (
        "healthy sleep schedule", "effective note taking", "memory retention", "deep focus",
        "habit building", "public speaking confidence", "email etiquette", "burnout recovery",
        "time blocking", "active listening", "journaling routine", "goal tracking",
        "fast typing practice", "reading comprehension", "decision fatigue", "digital detox",
        "morning sunlight", "hydration habits", "ergonomic setup", "calm breathing",
    ),
    "explanations_teaching": (
        "gravity", "photosynthesis", "inflation", "compound interest", "ecosystem",
        "electricity", "supply and demand", "water cycle", "sound waves", "friction",
        "solar eclipses", "immune system", "plate tectonics", "probability", "vaccination",
        "magnetism", "greenhouse effect", "osmosis", "nutrition labels", "carbon footprint",
    ),
    "college_student": (
        "semester exams", "group project", "attendance shortage", "lab viva", "assignment deadline",
        "internship search", "resume polish", "library seat", "canteen chai", "hostel roommate",
        "lecture notes", "backlog plan", "hackathon team", "placement prep", "scholarship form",
        "fest volunteering", "early 8am class", "thesis draft", "mock interview", "peer study",
    ),
    "tech_programming": (
        "Python decorators", "Git rebasing", "SQLite indexing", "REST APIs", "unit tests",
        "async await", "virtual environments", "Docker containers", "regex patterns", "JSON schemas",
        "binary search", "hash maps", "recursion depth", "caching strategies", "logging levels",
        "type hints", "list comprehensions", "HTTP status codes", "memory leaks", "CI pipelines",
    ),
    "shopping_money": (
        "monthly budget", "online sale trap", "UPI double-check", "price comparison", "refund tracking",
        "emergency fund", "subscription audit", "cashback math", "warranty card", "grocery list",
        "EMI calculation", "second-hand laptop", "festive discount", "splitting bills", "saving habit",
        "hidden delivery fees", "return window", "bulk buying", "travel pass", "expense sheet",
    ),
    "problem_solving": (
        "missed train backup", "slow Wi-Fi debug", "bug reproduction", "forgotten deadline",
        "schedule conflict", "noisy workspace", "laptop overheating", "broken build fix",
        "low motivation slump", "team miscommunication", "overloaded to-do list", "exam panic",
        "file recovery", "battery drain", "unclear requirement", "sleep debt",
        "budget shortfall", "stuck concept", "priority clash", "procrastination loop",
    ),
    "multi_turn": (
        "weekend outing", "Python learning path", "diet plan reset", "room makeover",
        "exam revision chart", "laptop upgrade", "trip packing list", "side project idea",
        "reading challenge", "budget dinner menu", "morning workout", "Git workflow fix",
        "interview prep", "playlist curation", "photo backup", "plant care basics",
        "cooking dal tadka", "study desk setup", "time audit", "podcast launch",
    ),
    "code_switching": (
        "deadline stress", "API latency", "coffee craving", "exam confidence",
        "team standup", "weather mood", "code review", "weekend vibe",
        "travel plan", "budget check", "learning curve", "focus mode",
        "design feedback", "gym consistency", "new feature", "late night debug",
        "book summary", "playlist mood", "career clarity", "small wins",
    ),
}

_V2_USER_TEMPLATES: tuple[str, ...] = (
    "Yaar, {subj} ke baare mein tera honest take kya hai?",
    "Simple Hinglish mein {subj} ko practical tarike se samjha.",
    "Bhai aaj {subj} ne dimag kharab kar diya, smart approach bata.",
    "Short mein {subj} ka best checklist de sakta hai kya?",
    "Agar beginner ho toh {subj} kahan se start karna chahiye?",
    "Real life example ke saath {subj} clear kar de please.",
    "Mujhe {subj} pe ek quick, useful suggestion chahiye.",
    "Honestly, {subj} handle karne ka sabse easy rule kya hai?",
    "Is {subj} really worth overthinking, ya simple step kaafi hai?",
    "Ek dost ki tarah {subj} pe grounded advice de.",
    "Kal ke liye {subj} kaise plan karun bina stress ke?",
    "Common mistakes in {subj} kya hoti hain jo avoid karni chahiye?",
    "Thoda crisp overview de {subj} ka, zyada jargon mat daalna.",
    "Can you break down {subj} step by step in casual Hinglish?",
    "Mujhe {subj} ko 2 minutes mein samajhna hai — main point bata.",
    "Koi practical hack bata {subj} ko smoother banane ke liye.",
    "When it comes to {subj}, pehla action kya hona chahiye?",
    "Main {subj} mein stuck hoon, ek fresh angle se soch ke bata.",
    "Aaj se {subj} pe better routine banana ho toh kya karun?",
    "Quick reality check chahiye {subj} ke baare mein.",
    "Friends ko explain karna hai {subj} — relatable version de.",
    "Agar time sirf 15 minutes ho, toh {subj} mein kya focus karun?",
    "Log {subj} mein kahan confuse ho jaate hain mostly?",
    "No fluff please — {subj} ke liye 2-3 solid points bata.",
    "Mera mindset {subj} ko lekar thoda scattered hai, help kar.",
)

_V2_ASSISTANT_STYLES: tuple[str, ...] = (
    "Dekh, {subj} ke liye sabse pehla rule hai cheezon ko simple rakhna. Ek chhota clear step pick kar, uspe 15-20 minute focus kar, aur phir review kar. Consistency flashy plans se zyada kaam karti hai.",
    "Simple baat hai: {subj} tab manageable lagta hai jab tu usse chhote parts mein tod deta hai. Main priority pehle nipta, baaki distractions side mein rakh, aur apna progress note karta reh.",
    "Honestly, {subj} mein perfection chase karne ka koi fayda nahi. Start messy par clear intent ke saath — jo work kar raha hai usse double down kar, jo slow lag raha hai usse trim kar de.",
    "Easy checklist: pehle exact goal define kar ({subj}), ek realistic time slot block kar, aur beech mein unnecessary context switching band rakh. End mein ek line mein seekh likh lena.",
    "Bhai {subj} ko overcomplicate mat kar. Basic fundamentals strong rakh, real examples se verify kar, aur agar koi doubt aaye toh turant chhota test ya experiment karke confirm kar le.",
    "Smart move yehi hai ki {subj} mein backup plan ready rakhe. Pehle risk ya bottleneck identify kar, phir low-effort solution try kar — aadhi tension wahin khatam ho jaati hai.",
    "Beginner ke liye {subj} ka best approach hands-on hota hai. Sirf read ya scroll mat kar; ek tiny practical try maar, feedback dekh, aur agli baar slightly improve kar.",
    "Seedha point: {subj} mein rhythm banana zaroori hai. Roz thoda kar, ek hi din mein hero banne ki koshish mat kar — steady pace hamesha long-term jeet ti hai.",
    "Ek relatable analogy le: {subj} bilkul road trip jaisa hai. Destination pata ho aur fuel check ho toh traffic mein bhi panic nahi hota; bas agle turn pe focus rakh.",
    "Agar time tight ho toh {subj} ka 80/20 rule use kar — sirf wo 1-2 kaam kar jo sabse zyada impact laate hain. Baaki polish baad mein aaram se add ho sakti hai.",
)


def _compose_record(
    rec_id: str,
    category: str,
    user: str,
    assistant: str,
    seed: int,
    created_at: str,
    generation_method: str = "deterministic_template_composer_v1",
) -> dict[str, Any]:
    return {
        "id": rec_id,
        "category": category,
        "user": user,
        "assistant": assistant,
        "text": f"User: {user}\nAssistant: {assistant}",
        "language": "roman_hinglish",
        "script": "latin",
        "origin": "synthetic",
        "is_human_written": False,
        "generation_method": generation_method,
        "seed": seed,
        "created_at": created_at,
        "license_name": "first_party_synthetic_unapproved",
        "approval_status": "pending_review",
    }


def generate_pilot(seed: int = 42) -> list[dict[str, Any]]:
    """Generate the Phase 31 deterministic 500-example Roman Hinglish pilot."""
    rng = random.Random(seed)
    now = datetime.now(UTC).isoformat()
    records: list[dict[str, Any]] = []
    seen_texts: set[str] = set()

    def add_unique(cat: str, user: str, assistant: str, idx: int) -> None:
        text_key = f"{user}||{assistant}".lower()
        if text_key in seen_texts:
            raise RuntimeError(f"Duplicate generated record in {cat}: {user!r}")
        seen_texts.add(text_key)
        records.append(
            _compose_record(
                rec_id=f"hg_syn_{cat[:4]}_{idx:04d}",
                category=cat,
                user=user,
                assistant=assistant,
                seed=seed,
                created_at=now,
                generation_method="deterministic_template_composer_v1",
            )
        )

    pairs_ev = [(o, c) for o in _EVERYDAY_OPENERS for c in _EVERYDAY_CONTEXTS]
    rng.shuffle(pairs_ev)
    for i, ((u1, a1), (u2, a2)) in enumerate(
        pairs_ev[: CATEGORY_TARGETS["everyday_conversations"]]
    ):
        add_unique("everyday_conversations", f"{u1} {u2}", f"{a1} {a2}", i)

    pairs_ex = [(t, f) for t in _EXPLANATION_TOPICS for f in _EXPLANATION_FRAMES]
    rng.shuffle(pairs_ex)
    for i, ((topic, ans), frame) in enumerate(pairs_ex[: CATEGORY_TARGETS["simple_explanations"]]):
        add_unique("simple_explanations", frame.format(topic=topic), ans, i)

    pairs_qa = [(qa, p) for qa in _QA_ITEMS for p in _QA_FOLLOWUPS]
    rng.shuffle(pairs_qa)
    for i, ((q, a), prefix) in enumerate(pairs_qa[: CATEGORY_TARGETS["questions_and_answers"]]):
        add_unique("questions_and_answers", f"{prefix} {q}", a, i)

    pairs_in = [(c, f) for c in _INDIAN_CONTEXTS for f in _INDIAN_FRAMES]
    rng.shuffle(pairs_in)
    for i, ((ctx, ans), frame) in enumerate(
        pairs_in[: CATEGORY_TARGETS["indian_everyday_contexts"]]
    ):
        add_unique("indian_everyday_contexts", frame.format(ctx=ctx), ans, i)

    pairs_te = [(t, f) for t in _TECH_TOPICS for f in _TECH_FRAMES]
    rng.shuffle(pairs_te)
    for i, ((topic, ans), frame) in enumerate(
        pairs_te[: CATEGORY_TARGETS["technical_educational"]]
    ):
        add_unique("technical_educational", frame.format(topic=topic), ans, i)

    return records


def generate_expanded_pilot(count: int = 5000, seed: int = 42) -> list[dict[str, Any]]:
    """Generate ``count`` (default 5,000) distinct synthetic Roman Hinglish records."""
    if count < 1:
        raise ValueError(f"count must be >= 1, got {count}.")
    rng = random.Random(seed)
    now = datetime.now(UTC).isoformat()

    # Build a deterministic Cartesian pool of 10 x 20 x 25 = 5,000 unique (cat, subj, user_tpl)
    # tuples so every single record has a distinct prompt + varied assistant style!
    candidates: list[tuple[str, str, str]] = []
    for cat in _V2_CATEGORIES:
        for subj in _V2_SUBJECTS[cat]:
            for u_tpl in _V2_USER_TEMPLATES:
                candidates.append((cat, subj, u_tpl))

    if count > len(candidates):
        raise ValueError(f"Requested {count} exceeds unique template capacity ({len(candidates)}).")

    rng.shuffle(candidates)
    selected = candidates[:count]

    records: list[dict[str, Any]] = []
    for idx, (cat, subj, u_tpl) in enumerate(selected):
        user_msg = u_tpl.format(subj=subj)
        style_tpl = _V2_ASSISTANT_STYLES[(idx + rng.randrange(len(_V2_ASSISTANT_STYLES))) % len(_V2_ASSISTANT_STYLES)]
        assistant_msg = style_tpl.format(subj=subj)

        if cat == "multi_turn":
            followup_u = "Samajh gaya yaar, ismein sabse common trap kya hota hai?"
            followup_a = (
                f"Mostly log {subj} mein hurry karte hain aur basic review skip kar dete hain. "
                "Ek 2-minute check end mein add kar le, quality turant upar chali jaati hai."
            )
            text = (
                f"User: {user_msg}\nAssistant: {assistant_msg}\n"
                f"User: {followup_u}\nAssistant: {followup_a}"
            )
        else:
            text = f"User: {user_msg}\nAssistant: {assistant_msg}"

        records.append(
            {
                "id": f"hg_v2_{cat[:4]}_{idx:05d}",
                "category": cat,
                "user": user_msg,
                "assistant": assistant_msg,
                "text": text,
                "language": "roman_hinglish",
                "script": "latin",
                "origin": "synthetic",
                "is_human_written": False,
                "generation_method": "deterministic_structured_composer_v2",
                "seed": seed,
                "created_at": now,
                "license_name": "first_party_synthetic_unapproved",
                "approval_status": "pending_review",
            }
        )

    return records


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate deterministic synthetic Roman Hinglish pilot datasets."
    )
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--mode", choices=("pilot500", "pilot5000"), default="pilot500")
    parser.add_argument("--count", type=int, default=5000)
    parser.add_argument("--output-dir", type=Path, default=Path("data/synthetic/hinglish"))
    args = parser.parse_args(argv)

    if args.mode == "pilot5000":
        records = generate_expanded_pilot(count=args.count, seed=args.seed)
        jsonl_name = f"pilot_{len(records)}.jsonl"
        meta_name = f"pilot_{len(records)}_metadata.json"
        method = "deterministic_structured_composer_v2"
    else:
        records = generate_pilot(seed=args.seed)
        jsonl_name = "pilot_500.jsonl"
        meta_name = "pilot_500_metadata.json"
        method = "deterministic_template_composer_v1"

    args.output_dir.mkdir(parents=True, exist_ok=True)
    jsonl_path = args.output_dir / jsonl_name
    meta_path = args.output_dir / meta_name

    with jsonl_path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in records:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    counts: dict[str, int] = {}
    for row in records:
        counts[row["category"]] = counts.get(row["category"], 0) + 1

    meta = {
        "schema_version": 2 if args.mode == "pilot5000" else 1,
        "total_records": len(records),
        "seed": args.seed,
        "origin": "synthetic",
        "is_human_written": False,
        "generation_method": method,
        "approval_status": "pending_review",
        "category_counts": counts,
        "output_file": str(jsonl_path),
    }
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Generated {len(records)} synthetic Roman Hinglish records -> {jsonl_path}")
    print(f"Categories: {counts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
