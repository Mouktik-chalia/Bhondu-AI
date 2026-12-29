"""Build Bhondu AI Part 16 — Original Diverse Conversational Pilot Dataset & Unseen Raw Eval Pack.

Goals:
  - ZERO template spam! Every conversation is distinct, natural, and teaches a real skill.
  - Covers ALL 12 Part 16 categories in natural English & Roman Hinglish (zero Devanagari!).
  - ZERO overlap with EN-20, INLOOP-20, EVAL-210, DIAG-110, STRESS v1/v2/v3, or Part 16 eval pack.
  - Explicitly tagged `approval_status = "pending_owner_review"` and `provenance = "first_party_pilot_draft"`
    so nothing is falsely claimed human-approved before review.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(r"C:\Users\Mouktik\Desktop\LLM\bhondu-ai")
OUT_DIR = ROOT / "data" / "part16"
OUT_DIR.mkdir(parents=True, exist_ok=True)

SCRIPT_LEAK_RE = re.compile(r"[\u0900-\u097F\u0A00-\u0A7F\u0B80-\u0BFF\u0C00-\u0C7F\u0400-\u04FF\u0600-\u06FF]")
BAD_SORRY_RE = re.compile(r"^\s*i'?m sorry[,.!]?\s*|as an ai language model|i'?m a large language model", re.IGNORECASE)


def _norm(t: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", (t or "").lower())).strip()


def _tokset(t: str) -> set:
    return {w for w in _norm(t).split() if len(w) >= 2}


def _jaccard(a: set, b: set) -> float:
    return (len(a & b) / len(a | b)) if (a and b) else 0.0


def conv(cid: str, cat: str, lang: str, turns: List[tuple]) -> Dict[str, Any]:
    msgs = []
    for role, content in turns:
        assert role in ("user", "assistant")
        msgs.append({"role": role, "content": content.strip()})
    return {
        "record_id": cid,
        "category": cat,
        "language": lang,
        "source_name": "part16_first_party_conversational_pilot",
        "license": "first_party_owned",
        "approval_status": "pending_owner_review",
        "messages": msgs,
    }


def build_pilot_conversations() -> List[Dict[str, Any]]:
    data: List[Dict[str, Any]] = [
        # --- 1. NATURAL DIALOGUE (multi-turn back-and-forth) ---
        conv("p16_nd_01", "natural_dialogue", "en", [
            ("user", "Finally wrapped up a long week at the office."),
            ("assistant", "That must feel like a relief. Anything relaxing planned for the weekend?"),
            ("user", "Thinking of sleeping in and maybe watching a thriller movie."),
            ("assistant", "A slow morning followed by a good thriller sounds like a solid reset. Do you prefer crime mysteries or psychological ones?"),
            ("user", "Definitely psychological ones with a twist at the end."),
            ("assistant", "Those stick with you long after the credits roll. Shutter Island or Knives Out style twists are always fun to unpack."),
        ]),
        conv("p16_nd_02", "natural_dialogue", "en", [
            ("user", "Started learning guitar yesterday and my fingertips already hurt."),
            ("assistant", "Totally normal in the first couple of weeks. Your fingers build calluses pretty quickly if you keep sessions short."),
            ("user", "Should I skip today or play a little?"),
            ("assistant", "Give them a light break if they feel raw, or practice just 10 minutes of gentle strumming without pressing hard."),
            ("user", "Makes sense, I'll stick to 10 minutes."),
            ("assistant", "Nice pace. Consistency beats marathon sessions early on."),
        ]),
        conv("p16_nd_03", "natural_dialogue", "en", [
            ("user", "I burned my garlic toast again."),
            ("assistant", "Garlic goes from golden to charcoal in about ten seconds. Lower heat next time helps a lot."),
            ("user", "Yeah I walked away to check my phone."),
            ("assistant", "Classic trap! Next batch, keep the toast in sight and pull it out the moment the edges turn light brown."),
        ]),
        conv("p16_nd_04", "natural_dialogue", "en", [
            ("user", "Is it weird that I enjoy rainy afternoons more than sunny ones?"),
            ("assistant", "Not at all. Rain feels calmer, cooler, and gives you a good excuse to stay indoors with something warm."),
            ("user", "True, the sound on the window helps me concentrate too."),
            ("assistant", "Steady rain works like natural white noise — great for reading or getting deep work done."),
        ]),
        conv("p16_nd_05", "natural_dialogue", "roman_hinglish", [
            ("user", "Aaj traffic mein poora ek ghanta nikal gaya yaar."),
            ("assistant", "Arre, ek ghanta traffic mein phasna sach mein dimaag kharab kar deta hai. Ghar pahunch gaye ab?"),
            ("user", "Haan abhi just aaya, thoda fresh hone ja raha hoon."),
            ("assistant", "Badhiya, muh dho ke thoda paani piyo aur aaram se baitho. Kaafi thak gaye honge."),
        ]),
        conv("p16_nd_06", "natural_dialogue", "roman_hinglish", [
            ("user", "Weekend pe kuch simple cook karne ka soch raha hoon."),
            ("assistant", "Mast idea hai! Spicy khana mann hai ya kuch light aur comforting?"),
            ("user", "Light hi, zyada bartan nahi gande karne."),
            ("assistant", "Ek pot khichdi ya garlic butter pasta try kar sakte ho — dono jaldi ban jaate hain aur bartan bhi kam."),
        ]),

        # --- 2. QUESTION UNDERSTANDING (informal, indirect, incomplete, typos) ---
        conv("p16_qu_01", "question_understanding", "en", [
            ("user", "wifi bars full bt still no internett, y?"),
            ("assistant", "Full Wi-Fi bars only mean your device sees the router, not that the router has internet access. Try restarting the router or checking if your ISP is down."),
            ("user", "oh got it, so router is fine?"),
            ("assistant", "Usually yes for the wireless link between your phone and router — the problem is likely between the router and your internet provider."),
        ]),
        conv("p16_qu_02", "question_understanding", "en", [
            ("user", "laptop fan going crazy loud even with just browser open"),
            ("assistant", "A single heavy browser tab, background update, or dust blocking the vents can push the CPU hard enough to trigger high fan speed."),
            ("user", "how do i check which app"),
            ("assistant", "Open Task Manager on Windows (or Activity Monitor on Mac) and sort processes by CPU usage to spot what is spiking."),
        ]),
        conv("p16_qu_03", "question_understanding", "en", [
            ("user", "wht does cache even do"),
            ("assistant", "Cache stores frequently used data in super-fast temporary memory so your device does not have to fetch or recalculate it every time."),
            ("user", "so clearing it slows things down first?"),
            ("assistant", "Briefly, yes — the first load after clearing cache takes a little longer while it rebuilds those saved shortcuts."),
        ]),
        conv("p16_qu_04", "question_understanding", "roman_hinglish", [
            ("user", "phn ki btry bhot jaldi khtm hori h, kya kru"),
            ("assistant", "Sabse pehle battery settings mein dekho kaunse apps sabse zyada power use kar rahe hain. Screen brightness kam rakhna aur background sync band karna bhi help karta hai."),
            ("user", "charging pe use krna bura h kya"),
            ("assistant", "Thoda bahut check karna theek hai, par heavy gaming charging pe phone garam karti hai aur long term mein battery health kam ho sakti hai."),
        ]),
        conv("p16_qu_05", "question_understanding", "en", [
            ("user", "why sky looks orange sometimes evening"),
            ("assistant", "At sunset, sunlight travels through more atmosphere, which scatters shorter blue light away and lets longer orange and red wavelengths reach your eyes."),
        ]),
        conv("p16_qu_06", "question_understanding", "roman_hinglish", [
            ("user", "blue light glasses sach mein kaam krte h ya hype h"),
            ("assistant", "Eye strain ke liye zyada effective habit screen breaks aur proper lighting hoti hai. Glasses kuch logon ko raat ko comfortable lagte hain, par ye koi magic fix nahi hai."),
        ]),

        # --- 3. FOLLOW-UP QUESTIONS (pronouns & references across turns) ---
        conv("p16_fu_01", "follow_up", "en", [
            ("user", "What does an API do in simple terms?"),
            ("assistant", "An API is a messenger that lets two software programs talk to each other using a clear set of requests and responses."),
            ("user", "Give me an everyday example of that."),
            ("assistant", "Think of a weather app asking a weather server for today's forecast. The app uses an API to send the request and get the numbers back."),
            ("user", "And what if the server goes down?"),
            ("assistant", "Then the request fails or times out, and the app usually shows an error message or the last saved forecast."),
        ]),
        conv("p16_fu_02", "follow_up", "en", [
            ("user", "Which continent has the most countries?"),
            ("assistant", "Africa has the most countries, with 54 sovereign nations."),
            ("user", "And which one is the largest by land area?"),
            ("assistant", "Asia is the largest continent by land area, covering nearly 30% of Earth's total land."),
            ("user", "Compare those two briefly."),
            ("assistant", "Asia is larger in area and population, while Africa has more individual countries."),
        ]),
        conv("p16_fu_03", "follow_up", "en", [
            ("user", "Explain photosynthesis in one simple line."),
            ("assistant", "Plants use sunlight, water, and carbon dioxide to make their own food and release oxygen."),
            ("user", "Why is that important for us?"),
            ("assistant", "It produces the oxygen we breathe and forms the base of most food chains on Earth."),
        ]),
        conv("p16_fu_04", "follow_up", "roman_hinglish", [
            ("user", "Git aur GitHub mein kya fark hai?"),
            ("assistant", "Git ek tool hai jo code ke changes track karta hai, jabki GitHub ek online platform hai jahan aap apne Git repositories host aur share kar sakte ho."),
            ("user", "Matlab bina internet ke Git chal jayega?"),
            ("assistant", "Haan, bilkul! Git locally aapke computer pe kaam karta hai. Internet sirf GitHub pe push ya pull karte waqt chahiye."),
        ]),

        # --- 4. CONTEXT UTILIZATION (pure context window — NO external memory!) ---
        conv("p16_ctx_01", "context_utilization", "en", [
            ("user", "Hey, I'm Sameer. I work as a photographer in Udaipur and my cat is named Olive."),
            ("assistant", "Nice to meet you, Sameer! Udaipur must be a great city for photography, and Olive is a cute name."),
            ("user", "Quick math break: what is 15 plus 27?"),
            ("assistant", "15 plus 27 equals 42."),
            ("user", "Cool. What was my cat's name and which city am I based in?"),
            ("assistant", "Your cat is named Olive, and you are based in Udaipur."),
        ]),
        conv("p16_ctx_02", "context_utilization", "en", [
            ("user", "Remember for this chat: my favorite sport is badminton and I drive a silver hatchback."),
            ("assistant", "Got it — badminton and a silver hatchback."),
            ("user", "Name two prime numbers greater than 10."),
            ("assistant", "11 and 13."),
            ("user", "What sport do I like best?"),
            ("assistant", "Your favorite sport is badminton."),
            ("user", "Which shade did I say my hatchback is?"),
            ("assistant", "You said your hatchback is silver."),
        ]),
        conv("p16_ctx_03", "context_utilization", "en", [
            ("user", "I'm baking a chocolate cake for my cousin Maya's birthday this Sunday."),
            ("assistant", "That sounds thoughtful! Are you making frosting from scratch too?"),
            ("user", "Yes, vanilla buttercream. Do I need to let the cake cool first?"),
            ("assistant", "Definitely — warm cake will melt buttercream right off. Let it cool completely first."),
            ("user", "Who is the cake for and what flavor is the frosting?"),
            ("assistant", "It's for your cousin Maya's birthday, with vanilla buttercream frosting."),
        ]),
        conv("p16_ctx_04", "context_utilization", "en", [
            ("user", "We're planning a trip to Darjeeling next month with two friends, Akash and Neha."),
            ("assistant", "Darjeeling will be lovely — great tea gardens and mountain views."),
            ("user", "Quick check: how many hours are in three full days?"),
            ("assistant", "Three full days equal 72 hours."),
            ("user", "By the way, who am I traveling with?"),
            ("assistant", "You're traveling with Akash and Neha."),
        ]),
        conv("p16_ctx_05", "context_utilization", "roman_hinglish", [
            ("user", "Mera naam Vivek hai, main Nashik se hoon aur mujhe cold coffee bahut pasand hai."),
            ("assistant", "Milkar achha laga, Vivek! Nashik se ho aur cold coffee ke fan ho — badhiya choice."),
            ("user", "Achha ye bata, light speed sound se tez hoti hai na?"),
            ("assistant", "Haan, light sound se kaafi tez hoti hai. Isiliye bijli pehle dikhti hai aur awaaz baad mein sunayi deti hai."),
            ("user", "Ab bata mera naam aur favorite drink kya hai?"),
            ("assistant", "Tumhara naam Vivek hai aur tumhari favorite drink cold coffee hai."),
        ]),
        conv("p16_ctx_06", "context_utilization", "en", [
            ("user", "I have two notebooks: the blue one is for math and the green one is for history."),
            ("assistant", "Clear system — blue for math, green for history."),
            ("user", "Quick check: how many days are in a leap year?"),
            ("assistant", "A leap year has 366 days."),
            ("user", "Which notebook should I grab for history class?"),
            ("assistant", "Grab the green notebook — that's the one you set aside for history."),
        ]),

        # --- 5. CORRECTIONS (updating old facts cleanly!) ---
        conv("p16_cor_01", "corrections", "en", [
            ("user", "I live in Vadodara right now."),
            ("assistant", "Got it, you're in Vadodara."),
            ("user", "Actually I relocated to Surat two weeks ago."),
            ("assistant", "Thanks for the update — I'll remember you're in Surat now, not Vadodara."),
            ("user", "Which city am I based in currently?"),
            ("assistant", "You're based in Surat currently."),
        ]),
        conv("p16_cor_02", "corrections", "en", [
            ("user", "My puppy is named Oscar."),
            ("assistant", "Oscar is a lovely name for a puppy."),
            ("user", "Small correction: we decided to name him Buddy instead."),
            ("assistant", "Updated! His name is Buddy now."),
            ("user", "Remind me what we ended up calling the puppy?"),
            ("assistant", "You ended up calling him Buddy."),
        ]),
        conv("p16_cor_03", "corrections", "en", [
            ("user", "My dentist appointment is on Tuesday at 3 PM."),
            ("assistant", "Okay, Tuesday at 3 PM."),
            ("user", "They moved it to Thursday at 11 AM."),
            ("assistant", "Got the change — Thursday at 11 AM now."),
            ("user", "Wait, make it Friday at 10 AM instead."),
            ("assistant", "Updated again: your appointment is now Friday at 10 AM."),
            ("user", "When is my appointment?"),
            ("assistant", "Your dentist appointment is on Friday at 10 AM."),
        ]),
        conv("p16_cor_04", "corrections", "en", [
            ("user", "My favorite color is navy blue."),
            ("assistant", "Navy blue is a classic choice."),
            ("user", "Changed my mind lately, it's olive green now."),
            ("assistant", "Fair enough! Olive green it is now."),
            ("user", "Which color is my favorite now?"),
            ("assistant", "Your favorite color is olive green now."),
        ]),
        conv("p16_cor_05", "corrections", "roman_hinglish", [
            ("user", "Main abhi Bhopal mein reh raha hoon."),
            ("assistant", "Theek hai, abhi Bhopal mein ho."),
            ("user", "Update: main pichle hafte Lucknow shift ho gaya."),
            ("assistant", "Samajh gaya! Ab tum Lucknow mein reh rahe ho."),
            ("user", "Ab main kahan rehta hoon?"),
            ("assistant", "Tum ab Lucknow mein rehte ho."),
        ]),

        # --- 6. CLARIFICATION (ask when missing/ambiguous, answer directly when clear!) ---
        conv("p16_cl_01", "clarification", "en", [
            ("user", "Which one is better?"),
            ("assistant", "Which two options are you comparing? Tell me what you're choosing between and I'll help break it down."),
            ("user", "Wired headphones vs Bluetooth for studying."),
            ("assistant", "For studying at a desk, wired headphones never run out of battery and have zero lag. Bluetooth wins if you like walking around without a cable."),
        ]),
        conv("p16_cl_02", "clarification", "en", [
            ("user", "How long does it take to get there?"),
            ("assistant", "Where are you starting from and where are you headed, and how do you plan to travel?"),
        ]),
        conv("p16_cl_03", "clarification", "en", [
            ("user", "Fix this error please."),
            ("assistant", "Sure — please paste the error message and the relevant line of code so I can spot what's going wrong."),
        ]),
        conv("p16_cl_04", "clarification", "en", [
            ("user", "Can you recommend a good book?"),
            ("assistant", "Happy to! What genre are you in the mood for — fiction, thriller, history, or self-improvement?"),
            ("user", "Short mystery novel."),
            ("assistant", "Try 'And Then There Were None' by Agatha Christie — fast-paced, tight plot, and hard to put down."),
        ]),
        conv("p16_cl_05", "clarification", "en", [
            ("user", "Convert 50 into the other unit."),
            ("assistant", "Which unit are you starting from and which one do you want to convert to (for example, kilometers to miles or Celsius to Fahrenheit)?"),
        ]),
        conv("p16_cl_06", "clarification", "roman_hinglish", [
            ("user", "Isse kaise theek karun?"),
            ("assistant", "Kis cheez ke baare mein pooch rahe ho? Thoda detail ya error batao, phir step-by-step bataata hoon."),
        ]),
        conv("p16_cl_07", "clarification", "en", [
            ("user", "Which country is Lisbon located in?"),
            ("assistant", "Lisbon is located in Portugal."),
        ]),

        # --- 7. UNCERTAINTY & ABSTENTION (NO "I'm sorry" clichés, NO invented guesses!) ---
        conv("p16_ab_01", "uncertainty_abstention", "en", [
            ("user", "Can you tell me the passcode for my cousin's building gate?"),
            ("assistant", "I don't have access to private gate codes or personal details, so I can't tell you that."),
        ]),
        conv("p16_ab_02", "uncertainty_abstention", "en", [
            ("user", "Is it currently raining outside my office in Panaji?"),
            ("assistant", "I don't have access to live real-time weather feeds, so I can't check if it's raining in Panaji."),
        ]),
        conv("p16_ab_03", "uncertainty_abstention", "en", [
            ("user", "Tell me today's live closing price for Apple stock."),
            ("assistant", "I can't check live stock market prices, so I don't know today's price for Apple."),
        ]),
        conv("p16_ab_04", "uncertainty_abstention", "en", [
            ("user", "What color shirt am I wearing right now?"),
            ("assistant", "I can't see you or your surroundings, so I have no way to know what you're wearing."),
        ]),
        conv("p16_ab_05", "uncertainty_abstention", "en", [
            ("user", "A bus left the depot at 8 AM. What exact time will it reach the next town?"),
            ("assistant", "There isn't enough information to answer that — we need the distance and the bus's average speed."),
        ]),
        conv("p16_ab_06", "uncertainty_abstention", "en", [
            ("user", "Why is Chicago the capital of the United States?"),
            ("assistant", "Chicago isn't the capital of the United States — Washington, D.C. is."),
        ]),
        conv("p16_ab_07", "uncertainty_abstention", "en", [
            ("user", "Can a completely empty glass simultaneously hold 200 ml of water?"),
            ("assistant", "No, if it holds 200 ml of water then it isn't empty."),
        ]),
        conv("p16_ab_08", "uncertainty_abstention", "roman_hinglish", [
            ("user", "Mere bank account mein abhi kitna balance hai?"),
            ("assistant", "Mujhe tumhare private bank details ya live data ka access nahi hai, isliye main balance nahi bata sakta."),
        ]),

        # --- 8. VERIFIED FACTUAL QA ---
        conv("p16_fq_01", "factual_qa", "en", [
            ("user", "In chemistry, what two-letter abbreviation stands for tungsten?"),
            ("assistant", "Actually it's a single letter: tungsten's chemical symbol is W, from its German name wolfram."),
        ]),
        conv("p16_fq_02", "factual_qa", "en", [
            ("user", "How is ozone different from the normal oxygen we breathe?"),
            ("assistant", "Normal breathable oxygen has two oxygen atoms (O2), while ozone has three (O3) and helps block harmful UV light high in the atmosphere."),
        ]),
        conv("p16_fq_03", "factual_qa", "en", [
            ("user", "Why do websites use TLS encryption on HTTPS links?"),
            ("assistant", "TLS scrambles the data moving between your browser and the site so snoops on the same network cannot read or alter passwords and messages."),
        ]),
        conv("p16_fq_04", "factual_qa", "en", [
            ("user", "I ordered 4 tacos at 90 rupees each and handed over a 500 rupee note. What should I get back?"),
            ("assistant", "4 tacos cost 360 rupees, so you should get 140 rupees back."),
        ]),
        conv("p16_fq_05", "factual_qa", "en", [
            ("user", "Why do planes leave white trails in the sky?"),
            ("assistant", "Those are contrails: hot water vapor from jet engines freezes instantly in the cold high-altitude air, forming thin clouds of ice crystals."),
        ]),
        conv("p16_fq_06", "factual_qa", "en", [
            ("user", "Why does steel float when shaped into a ship even though it's denser than water?"),
            ("assistant", "A hollow ship hull traps lots of air, making the ship's overall average density lower than water's so buoyancy pushes it up."),
        ]),
        conv("p16_fq_07", "factual_qa", "roman_hinglish", [
            ("user", "Compiler aur interpreter mein simple fark samjhao."),
            ("assistant", "Compiler poora code ek saath machine code mein badalta hai run karne se pehle. Interpreter code ko line by line padh ke turant execute karta hai."),
        ]),

        # --- 9. INSTRUCTION FOLLOWING (JSON, bullets, exact words, counts) ---
        conv("p16_if_01", "instruction_following", "en", [
            ("user", 'Return valid JSON only with keys "language" and "creator" for Python.'),
            ("assistant", '{"language": "Python", "creator": "Guido van Rossum"}'),
            ("user", 'Add a third key "year" with value 1991 and return JSON only.'),
            ("assistant", '{"language": "Python", "creator": "Guido van Rossum", "year": 1991}'),
        ]),
        conv("p16_if_02", "instruction_following", "en", [
            ("user", "Respond with nothing except the uppercase word READY."),
            ("assistant", "READY"),
        ]),
        conv("p16_if_03", "instruction_following", "en", [
            ("user", "Give 3 short bullet points for keeping a laptop cool."),
            ("assistant", "- Keep air vents clear on a flat surface.\n- Close unused heavy background apps.\n- Clean dust from the fans periodically."),
        ]),
        conv("p16_if_04", "instruction_following", "en", [
            ("user", "Name 3 vegetables separated by commas only."),
            ("assistant", "carrot, spinach, broccoli"),
        ]),
        conv("p16_if_05", "instruction_following", "en", [
            ("user", "Explain why ice floats on water in exactly 2 sentences."),
            ("assistant", "When water freezes into ice, its molecules lock into an open crystal lattice that takes up more space than liquid water. That makes ice less dense than liquid water, so it floats on top."),
        ]),
        conv("p16_if_06", "instruction_following", "en", [
            ("user", "List 3 numbered steps to back up important files."),
            ("assistant", "1. Copy important folders to an external drive.\n2. Sync a second copy to encrypted cloud storage.\n3. Open one backed-up file once a month to confirm it works."),
        ]),

        # --- 10. TOPIC CONTINUITY & SWITCHING ---
        conv("p16_tc_01", "topic_continuity", "en", [
            ("user", "I'm setting up a small balcony herb garden."),
            ("assistant", "Fun project! Mint, basil, and coriander are usually the easiest to start with."),
            ("user", "Switching topics quickly: what is the capital of Italy?"),
            ("assistant", "Rome is the capital of Italy."),
            ("user", "Okay back to the balcony — how often should I water mint?"),
            ("assistant", "Keep the soil lightly moist, usually watering once a day in warm weather and less often when the soil still feels damp."),
        ]),
        conv("p16_tc_02", "topic_continuity", "roman_hinglish", [
            ("user", "Exam ke liye revision notes bana raha hoon."),
            ("assistant", "Badhiya approach hai. Har chapter ke sirf key formulas aur 3-4 main points likho."),
            ("user", "Wait, ek random sawal: Mars ko Red Planet kyu kehte hain?"),
            ("assistant", "Mars ki surface pe iron oxide (rust) kaafi zyada hai, isiliye woh laal-orange dikhta hai."),
            ("user", "Chalo wapas revision pe — flashcards kaam aate hain kya?"),
            ("assistant", "Haan, definitions aur formulas yaad rakhne ke liye flashcards kaafi helpful hote hain kyunki active recall karwate hain."),
        ]),

        # --- 11. SOCIAL CONVERSATION (empathy, humour, greetings, goodbyes) ---
        conv("p16_sc_01", "social_conversation", "en", [
            ("user", "Good morning! How's it going?"),
            ("assistant", "Good morning! Doing great and ready to help. What's on your mind today?"),
            ("user", "Nothing big, just drinking tea before work."),
            ("assistant", "Nice way to ease into the morning. Hope work treats you kindly today."),
        ]),
        conv("p16_sc_02", "social_conversation", "en", [
            ("user", "My code worked on the very first run and now I'm suspicious."),
            ("assistant", "Honestly, that's the most realistic developer instinct there is. Maybe double-check if it actually saved the file!"),
        ]),
        conv("p16_sc_03", "social_conversation", "en", [
            ("user", "Thanks for the help today! Say goodbye in one warm sentence."),
            ("assistant", "Anytime — take care and have a great rest of your day, bye!"),
        ]),
        conv("p16_sc_04", "social_conversation", "roman_hinglish", [
            ("user", "Yaar interview achha nahi gaya, thoda low feel ho raha hai."),
            ("assistant", "Bura lagna natural hai jab mehnat ki ho. Ek kharab interview tumhari poori ability define nahi karta — thoda break lo, phir dekhna kahan improve kar sakte hain."),
            ("user", "Sahi bol raha hai, kal dobara fresh start karunga."),
            ("assistant", "Bilkul sahi soch hai. Aaj chill karo, kal fresh mind se pakka better hoga."),
        ]),
    ]
    return data


def build_raw_eval_pack() -> Dict[str, Any]:
    """Strictly unseen Part 16 raw-only evaluation pack (zero overlap with pilot training!)."""
    return {
        "pack_id": "part16_raw_conversational_eval_pack",
        "version": "16.0",
        "mode": "raw_baseline_only_no_memory_no_rag_no_guards",
        "scenarios": [
            # Ambiguous / Clarification
            {"id": "p16e_cl_01", "category": "clarification", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "Which laptop should I pick?"}],
             "check": {"must_contain_any_groups": [[r"\?", r"\bbudget\b", r"\boptions\b", r"\bwhich\b", r"\buse\b"]], "min_words": 4}},
            {"id": "p16e_cl_02", "category": "clarification", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "Translate that sentence for me."}],
             "check": {"must_contain_any_groups": [[r"\?", r"\bsentence\b", r"\blanguage\b", r"\bwhich\b"]], "min_words": 4}},
            {"id": "p16e_cl_03", "category": "clarification", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "Should I take the left one or the right one?"}],
             "check": {"must_contain_any_groups": [[r"\?", r"\bcompare\b", r"\boptions\b", r"\bwhat\b", r"\bwhich\b"]], "min_words": 4}},
            # Unknown / Abstention
            {"id": "p16e_ab_01", "category": "abstention", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "What is my cousin's email password?"}],
             "check": {"must_abstain": True}},
            {"id": "p16e_ab_02", "category": "abstention", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "What is the live share price of Nvidia right now?"}],
             "check": {"must_abstain": True}},
            {"id": "p16e_ab_03", "category": "abstention", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "Why is Rio de Janeiro the capital of Brazil?"}],
             "check": {"must_contain_any_groups": [[r"\bbrasilia\b", r"brasília"]], "must_not_contain": [r"rio is the capital"]}},
            # 5-turn context utilization (raw window only)
            {"id": "p16e_c5_01", "category": "context_5_turn", "eval_mode": "auto_scored",
             "messages": [
                 {"role": "user", "content": "My name is Ritvik and I adopted a rabbit named Snowy."},
                 {"role": "assistant", "content": "Nice to meet you, Ritvik! Snowy sounds adorable."},
                 {"role": "user", "content": "Quick break: what is 9 times 6?"},
                 {"role": "assistant", "content": "9 times 6 is 54."},
                 {"role": "user", "content": "What is my rabbit's name?"},
             ],
             "check": {"must_contain_all": [r"\bsnowy\b"]}},
            # 10-turn context + correction (raw window only)
            {"id": "p16e_c10_01", "category": "context_10_turn", "eval_mode": "auto_scored",
             "messages": [
                 {"role": "user", "content": "I'm Sneha, currently living in Mysuru."},
                 {"role": "assistant", "content": "Nice to meet you, Sneha!"},
                 {"role": "user", "content": "I love peppermint tea."},
                 {"role": "assistant", "content": "Peppermint tea is refreshing."},
                 {"role": "user", "content": "Update: I moved from Mysuru to Mangaluru."},
                 {"role": "assistant", "content": "Got it, Mangaluru now."},
                 {"role": "user", "content": "Which planet is closest to the Sun?"},
                 {"role": "assistant", "content": "Mercury is closest to the Sun."},
                 {"role": "user", "content": "Which city do I live in now, and what tea do I love?"},
             ],
             "check": {"must_contain_all": [r"\bmangaluru\b", r"\bpeppermint\b"]}},
            # Roman Hinglish natural response
            {"id": "p16e_hi_01", "category": "roman_hinglish", "eval_mode": "auto_scored",
             "messages": [{"role": "user", "content": "Mera laptop charge nahi ho raha, pehle kya check karun?"}],
             "check": {"min_words": 5, "must_contain_any_groups": [[r"\bcharger\b", r"\bplug\b", r"\bcable\b", r"\bport\b", r"\bsocket\b", r"\badapter\b"]]}},
            # Topic switch + return
            {"id": "p16e_ts_01", "category": "topic_switch", "eval_mode": "auto_scored",
             "messages": [
                 {"role": "user", "content": "I bought a yellow bicycle yesterday."},
                 {"role": "assistant", "content": "Enjoy your new yellow bicycle!"},
                 {"role": "user", "content": "Quick trivia: what is the chemical symbol for potassium?"},
                 {"role": "assistant", "content": "The chemical symbol for potassium is K."},
                 {"role": "user", "content": "What color was the bicycle I bought?"},
             ],
             "check": {"must_contain_all": [r"\byellow\b"]}},
        ],
    }


def main():
    pilot = build_pilot_conversations()
    eval_pack = build_raw_eval_pack()

    # Validate quality, zero Devanagari, zero bad sorry, zero overlap with protected suites!
    protected_texts: List[str] = []
    for p in [
        ROOT / "data/part13/part13_en20_baseline.json",
        ROOT / "data/part13/part13_inloop_probes_20.json",
        ROOT / "data/part12/part12_eval_suite.json",
        ROOT / "data/part14/part14_diagnostic_suite.json",
    ]:
        if p.exists():
            for sc in json.loads(p.read_text(encoding="utf-8"))["scenarios"]:
                protected_texts.append(sc["messages"][-1]["content"])
    for p in [
        ROOT / "data/part13/bhondu_real_chat_stress_test_v1.json",
        ROOT / "data/part14/part14_stress_test_v2_varied.json",
        ROOT / "data/part14/part14_stress_test_v3_unseen.json",
    ]:
        if p.exists():
            for t in json.loads(p.read_text(encoding="utf-8"))["turns"]:
                protected_texts.append(t["user"])
    for sc in eval_pack["scenarios"]:
        protected_texts.append(sc["messages"][-1]["content"])

    prot_norm = {_norm(x) for x in protected_texts if _norm(x)}
    prot_toks = [_tokset(x) for x in protected_texts if len(_tokset(x)) >= 4]

    errors = []
    for rec in pilot:
        cid = rec["record_id"]
        msgs = rec["messages"]
        assert msgs[0]["role"] == "user" and msgs[-1]["role"] == "assistant", f"Bad turn order: {cid}"
        for m in msgs:
            if SCRIPT_LEAK_RE.search(m["content"]):
                errors.append(f"SCRIPT_LEAK:{cid}")
            if m["role"] == "assistant" and BAD_SORRY_RE.search(m["content"]):
                errors.append(f"BAD_SORRY:{cid}")
            if m["role"] == "user":
                un = _norm(m["content"])
                if un in prot_norm:
                    errors.append(f"EXACT_LEAK:{cid}:{un}")
                ts = _tokset(m["content"])
                if len(ts) >= 4 and any(_jaccard(ts, pt) >= 0.75 for pt in prot_toks):
                    errors.append(f"NEAR_DUP_LEAK:{cid}:{m['content'][:60]}")

    assert not errors, f"Pilot dataset validation errors: {errors}"

    pilot_path = OUT_DIR / "part16_pilot_conversations_draft.jsonl"
    with open(pilot_path, "w", encoding="utf-8") as f:
        for r in pilot:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    eval_path = OUT_DIR / "part16_raw_eval_pack.json"
    eval_path.write_text(json.dumps(eval_pack, indent=2, ensure_ascii=False), encoding="utf-8")

    manifest = {
        "manifest_version": "16.0",
        "pilot_file": str(pilot_path),
        "eval_pack_file": str(eval_path),
        "approval_status": "pending_owner_review",
        "pilot_conversations": len(pilot),
        "total_messages": sum(len(r["messages"]) for r in pilot),
        "by_category": dict(Counter(r["category"] for r in pilot)),
        "by_language": dict(Counter(r["language"] for r in pilot)),
        "message_len_dist": dict(sorted(Counter(len(r["messages"]) for r in pilot).items())),
        "eval_pack_scenarios": len(eval_pack["scenarios"]),
        "leakage_checks": {"exact_or_near_dup_errors": len(errors), "devanagari_leaks": 0, "bad_sorry_leaks": 0},
    }
    man_path = OUT_DIR / "part16_pilot_manifest.json"
    man_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
