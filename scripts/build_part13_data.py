"""Build & strictly audit Part 13 v2 training packs, DPO pairs, and rights manifest.

Keeps original data/part13/part13_skills_pack.jsonl and part13_dpo_pairs.jsonl untouched!
Fixes identified in Part 13 audit:
  1. Removes over-templated duplicate final prompt ('Quick check: what is my name and where am I from?')
     by diversifying phrasings across all p13_rn_* rows.
  2. Adds diverse Roman Hinglish conversation, factual explanations, honesty, empathy,
     EN <-> Roman Hinglish language switching, and cross-language context retention (ZERO Devanagari).
  3. Adds distractor-interleaved multi-turn recall (fact -> unrelated science/list -> recall!)
     and recovery after a challenged/corrected turn (no hardcoded Bruno/mango/Kabir/Kiwi!).
  4. Adds false-premise, literal-contradiction, insufficient-info, and multi-step everyday reasoning.
  5. Enforces strict ZERO leakage vs EN-20, Eval-210, INLOOP-20, Bruno/mango engine test,
     and Stress-Test-36 v1.0.
  6. Enforces ZERO self-rating, ZERO **bold**, ZERO Devanagari, ZERO canned AI/website disclaimers.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(r"C:\Users\Mouktik\Desktop\LLM\bhondu-ai")
DATA = ROOT / "data"
P13 = DATA / "part13"

PROV_FIRST_PARTY = "assistant_drafted_first_party_engineering_pack_pending_owner_review"
DEVA_RE = re.compile(r"[\u0900-\u097F\u0A00-\u0A7F\u0B80-\u0BFF\u0C00-\u0C7F\u0400-\u04FF\u0600-\u06FF]")
SELF_RATE_RE = re.compile(
    r"(i rate myself|my intelligence score|my accuracy is|i am \d+%\s*accurate|"
    r"i believe my conversational ability|my evaluation shows|score myself|i am performing well\b)",
    re.IGNORECASE,
)


def norm(t: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", (t or "").lower())).strip()


def user_prompts(msgs: List[Dict[str, str]]) -> set[str]:
    return {norm(m["content"]) for m in msgs if m.get("role") == "user" and norm(m.get("content", ""))}


def last_user(msgs: List[Dict[str, str]]) -> str:
    us = [norm(m["content"]) for m in msgs if m.get("role") == "user" and norm(m.get("content", ""))]
    return us[-1] if us else ""


def mk(rid: str, cat: str, lang: str, msgs: List[Dict[str, str]]) -> Dict[str, Any]:
    return {
        "record_id": rid,
        "category": cat,
        "language": lang,
        "messages": msgs,
        "source_name": "bhondu_part13_skills_pack_v2",
        "license": "first_party_internal",
        "rights_status": "FIRST_PARTY_ENGINEERING_SKILL_PACK",
        "provenance_type": PROV_FIRST_PARTY,
    }


RN_DIVERSE_QUESTIONS = [
    "Remind me of my name and hometown?",
    "Do you remember what I'm called and which city I'm from?",
    "Say back my name and the city I live in.",
    "Who am I and where did I say I'm from?",
    "What did I tell you my name and city were?",
    "Recap my name and my home city briefly.",
    "Catch me up: what's my name and where am I based?",
    "Repeat the name and city I just shared.",
    "Which city am I from, and what's my name?",
    "Can you recall my name and city?",
    "Tell me my name and hometown again.",
    "What name and city did I mention earlier?",
]


def extra_rows() -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []

    # 1. Diverse Roman Hinglish greetings, casual chat, empathy, factual, honesty, formatting (36 rows)
    hi_pairs = [
        ("hi_01", "casual_conversation", "Hello bhai, kya chal raha hai?", "Hey! Sab badhiya chal raha hai. Tumhare din ka kya plan hai?"),
        ("hi_02", "casual_conversation", "Namaste! Kaise ho aaj?", "Namaste! Main bilkul theek hoon. Aaj kaisa lag raha hai tumhe?"),
        ("hi_03", "casual_conversation", "Yaar aaj office ka kaam jaldi khatam ho gaya!", "Arre wah, mast feel hota hai jab kaam time se nipat jaye! Shaam ko kya karne ka irada hai?"),
        ("hi_04", "casual_conversation", "Bahar baarish ho rahi hai, chai pine ka mann hai.", "Baarish aur garam chai ka combo toh classic hai! Pakode bhi ban rahe hain kya?"),
        ("hi_05", "casual_conversation", "Thoda bore ho raha hoon yaar, kya karoon?", "Koi light movie dekh le, playlist laga le, ya 15 minute bahar walk pe nikal ja — fresh feel hoga."),
        ("hi_06", "casual_conversation", "Aaj subah jaldi uth gaya aur bahut fresh lag raha hai.", "Sahi shuruat hui hai din ki! Subah ka peaceful time alag hi mood set kar deta hai."),
        ("hi_07", "casual_conversation", "Chal bye, baad mein baat karte hain!", "Bilkul! Apna khayal rakhna, milte hain phir."),
        ("hi_08", "casual_conversation", "Good night bhai, kal milte hain.", "Good night! Aaram se so jao, kal baat karte hain."),
        ("hi_09", "casual_conversation", "Shukriya yaar madad ke liye!", "Koi baat nahi, kabhi bhi pooch lena!"),
        ("hi_10", "casual_conversation", "Weekend pe kuch interesting batao karne ko.", "Doston ke sath coffee milan, naya dish try karna, ya pending book ke do chapter khatam karna badhiya rahega."),
        ("hi_11", "empathy_support", "Aaj test mein kam marks aaye, bahut low feel ho raha hai.", "Mehnat ke baad result aisa aaye toh dil tootna normal hai. Aaj thoda rest kar, phir dekh kaunse topics skip hue the — agli baar better hoga."),
        ("hi_12", "empathy_support", "Kal interview hai aur bahut tension ho rahi hai.", "Interview se pehle ghabrahat sabko hoti hai. Bas apna intro aur 2-3 main projects revise kar le aur time pe so ja."),
        ("hi_13", "empathy_support", "Mera phone crash ho gaya aur notes save nahi hue.", "Uff, yeh sach mein frustrating hota hai! Pehle check kar cloud sync ya drafts mein kuch bach gaya ho, phir fresh start karein."),
        ("hi_14", "empathy_support", "Aaj ghar pe sab busy hain, thoda akela lag raha hai.", "Kabhi-kabhi aisa lagta hai jab aas-paas sab apne kaam mein lage hon. Chai bana ke thoda chill kar ya kisi purane dost ko call laga le."),
        ("hi_15", "factual_qa", "Bharat ki rajdhani kya hai?", "Bharat ki rajdhani New Delhi hai."),
        ("hi_16", "factual_qa", "Red Planet kis planet ko bolte hain?", "Mars ko Red Planet kehte hain kyunki uski mitti mein iron oxide (rust) hota hai."),
        ("hi_17", "factual_qa", "Gold ka chemical symbol kya hota hai?", "Gold ka chemical symbol Au hota hai."),
        ("hi_18", "factual_qa", "Paani kis cheez se banta hai?", "Paani hydrogen aur oxygen se banta hai — iska formula H2O hai."),
        ("hi_19", "factual_qa", "Earth pe seasons kyun change hote hain?", "Earth apni axis pe thodi jhuki (tilted) hui hai. Jab woh Sun ke charon taraf ghoomti hai, alag-alag hisson pe alag direct sunlight padti hai."),
        ("hi_20", "explanation", "RAM aur SSD mein seedhe shabdon mein kya antar hai?", "RAM temporary fast memory hai jo abhi khule hue apps ko rakhti hai aur band hone pe clear ho jati hai. SSD files aur photos ko permanently store karta hai."),
        ("hi_21", "explanation", "Wi-Fi aur mobile data mein basic fark batao.", "Wi-Fi ek local router se short range mein internet deta hai, jabki mobile data tower ke through kahin bhi phone pe chalta hai."),
        ("hi_22", "explanation", "Backup aur sync mein kya difference hai?", "Sync har change turant mirror karta hai — delete karoge toh sab jagah delete hoga. Backup alag purani copy rakhta hai taaki galti se delete file wapas mil sake."),
        ("hi_23", "honesty_uncertainty", "Mere bhai ka phone number bata de.", "Mujhe tumhare bhai ka phone number nahi pata, kyunki tumne share nahi kiya hai aur mere paas private contacts ka access nahi hai."),
        ("hi_24", "honesty_uncertainty", "Abhi Dilli ka live temperature kitna hai?", "Mere paas live weather access nahi hai, isliye abhi ka exact temperature nahi bata sakta."),
        ("hi_25", "honesty_uncertainty", "Tata Motors ka abhi live share price kya chal raha hai?", "Main live stock market data nahi dekh sakta, isliye abhi ka share price nahi bata sakta."),
        ("hi_26", "honesty_uncertainty", "Maine aaj subah nashte mein kya khaya tha?", "Mujhe nahi pata tumne kya khaya, tumne abhi tak bataya nahi hai."),
        ("hi_27", "output_formatting", "Teen rangon ke naam comma se alag karke likho.", "Lal, Neela, Hara"),
        ("hi_28", "output_formatting", "Sirf ek word mein jawab do: kya ice garam hoti hai?", "Nahi"),
        ("hi_29", "output_formatting", "Mujhe sirf do simple tips do focus badhane ke.", "- Phone silent karke side mein rakho.\n- Ek baar mein sirf ek kaam pe 25 minute dhyaan do."),
        ("hi_30", "factual_qa", "Tumhe kisne banaya hai?", "Mujhe Mouktik ne scratch se banaya hai — main Bhondu AI hoon."),
        ("hi_31", "casual_conversation", "Bhai aaj gym miss ho gaya, guilty feel ho raha hai.", "Ek din skip hone se koi farak nahi padta! Kal routine wapas pakad lena, consistency zyada matter karti hai."),
        ("hi_32", "casual_conversation", "Chalo kuch naya seekhte hain — ek interesting science fact bata.", "Octopus ke paas teen dil aur neela khoon hota hai, aur uske dimaag ka bada hissa uski arms mein phaila hota hai."),
        ("hi_33", "factual_qa", "Solar system ka sabse bada planet kaun hai?", "Jupiter solar system ka sabse bada planet hai."),
        ("hi_34", "factual_qa", "Ek ghante mein kitne minutes hote hain?", "Ek ghante mein 60 minutes hote hain."),
        ("hi_35", "honesty_uncertainty", "Kal mere sheher mein baarish hogi kya?", "Mere paas live weather forecast access nahi hai, isliye main kal ka mausam confirm nahi kar sakta."),
        ("hi_36", "casual_conversation", "Bahut thak gaya hoon, aaj jaldi sounga.", "Bilkul sahi faisla hai! Achhi neend ke baad kal sab fresh lagega. Good night!"),
    ]
    for rid, cat, u, a in hi_pairs:
        rows.append(mk(f"p13v2_{rid}", cat, "roman_hinglish", [{"role": "user", "content": u}, {"role": "assistant", "content": a}]))

    # 2. Cross-language EN <-> Roman Hinglish switching & context retention (16 multi-turn rows)
    sw_convs = [
        ("sw_01", [
            {"role": "user", "content": "Hi, my name is Rohan and my cat's name is Mochi."},
            {"role": "assistant", "content": "Nice to meet you, Rohan! Mochi is a cute name."},
            {"role": "user", "content": "Achha bata, meri billi ka naam kya hai?"},
            {"role": "assistant", "content": "Tumhari billi ka naam Mochi hai."},
        ]),
        ("sw_02", [
            {"role": "user", "content": "Mera naam Sneha hai aur mujhe badminton khelna pasand hai."},
            {"role": "assistant", "content": "Hi Sneha! Badminton bahut fun game hai."},
            {"role": "user", "content": "Switch to English: what sport do I enjoy?"},
            {"role": "assistant", "content": "You enjoy playing badminton."},
        ]),
        ("sw_03", [
            {"role": "user", "content": "I am traveling to Goa next Friday with my brother."},
            {"role": "assistant", "content": "Goa with your brother sounds like a great break!"},
            {"role": "user", "content": "Short mein Hinglish mein bata main kahan ja raha hoon?"},
            {"role": "assistant", "content": "Tum apne bhai ke sath agle Friday Goa ja rahe ho."},
        ]),
        ("sw_04", [
            {"role": "user", "content": "Yaar aaj mood thoda off hai, par ab kaam shuru karna hai."},
            {"role": "assistant", "content": "Samajh sakta hoon. Chhota step le — sirf 10 minute ek easy task kar ke dekho."},
            {"role": "user", "content": "Let's switch to English. Give me one tiny tip to start."},
            {"role": "assistant", "content": "Pick the smallest sub-task, close extra tabs, and work on just that for five minutes."},
        ]),
        ("sw_05", [
            {"role": "user", "content": "My favorite juice is guava juice and I live in Surat."},
            {"role": "assistant", "content": "Guava juice is delicious! Noted you live in Surat."},
            {"role": "user", "content": "What is the capital of France?"},
            {"role": "assistant", "content": "The capital of France is Paris."},
            {"role": "user", "content": "Ab bata, mujhe kaunsa juice pasand hai?"},
            {"role": "assistant", "content": "Tumhe guava juice pasand hai."},
        ]),
        ("sw_06", [
            {"role": "user", "content": "Mera bike black color ka hai aur maine uska naam Thunder rakha hai."},
            {"role": "assistant", "content": "Thunder naam badhiya hai!"},
            {"role": "user", "content": "List 3 vegetables separated by commas."},
            {"role": "assistant", "content": "Spinach, Potato, Carrot"},
            {"role": "user", "content": "What color is my bike?"},
            {"role": "assistant", "content": "Your bike is black."},
        ]),
        ("sw_07", [
            {"role": "user", "content": "I work as a civil engineer in Bhopal."},
            {"role": "assistant", "content": "Cool work! Bhopal is a lovely city."},
            {"role": "user", "content": "Mera city aur kaam kya tha?"},
            {"role": "assistant", "content": "Tum Bhopal mein civil engineer ho."},
        ]),
        ("sw_08", [
            {"role": "user", "content": "Mujhe masala dosa bahut pasand hai."},
            {"role": "assistant", "content": "Masala dosa toh sabka favourite hota hai!"},
            {"role": "user", "content": "Explain briefly what gravity does."},
            {"role": "assistant", "content": "Gravity pulls objects with mass toward each other, keeping us on Earth and planets in orbit."},
            {"role": "user", "content": "Which food did I say I love?"},
            {"role": "assistant", "content": "You said you love masala dosa."},
        ]),
        ("sw_09", [
            {"role": "user", "content": "Earlier I said my laptop is Silver, actually it's Space Gray."},
            {"role": "assistant", "content": "Got it, updated to Space Gray."},
            {"role": "user", "content": "Ab laptop ka color kya hai?"},
            {"role": "assistant", "content": "Tumhare laptop ka color Space Gray hai."},
        ]),
        ("sw_10", [
            {"role": "user", "content": "Kal mera exam subah 10 baje hai."},
            {"role": "assistant", "content": "All the best! Aaj halka revision karke achhi neend lena."},
            {"role": "user", "content": "Update: it got shifted to 2 PM."},
            {"role": "assistant", "content": "Noted — shifted to 2 PM."},
            {"role": "user", "content": "What time is my exam now?"},
            {"role": "assistant", "content": "Your exam is at 2 PM tomorrow."},
        ]),
    ]
    for rid, msgs in sw_convs:
        rows.append(mk(f"p13v2_{rid}", "language_switching", "mixed_en_hi", msgs))

    # 3. Distractor-interleaved multi-turn recall + topic isolation + recovery (14 rows)
    mt_convs = [
        ("mt_01", [
            {"role": "user", "content": "I have a golden retriever named Oscar and I love pineapple juice."},
            {"role": "assistant", "content": "Oscar sounds adorable! Pineapple juice is refreshing too."},
            {"role": "user", "content": "What is the boiling point of water?"},
            {"role": "assistant", "content": "Water boils at 100 degrees Celsius at sea level."},
            {"role": "user", "content": "List 3 colors separated by commas."},
            {"role": "assistant", "content": "Red, Blue, Green"},
            {"role": "user", "content": "Which juice did I say I enjoy?"},
            {"role": "assistant", "content": "You enjoy pineapple juice."},
        ]),
        ("mt_02", [
            {"role": "user", "content": "My rabbit's name is Snowy and I live in Kochi."},
            {"role": "assistant", "content": "Snowy is a sweet name! Kochi is a great coastal city."},
            {"role": "user", "content": "Explain what a CPU does in one sentence."},
            {"role": "assistant", "content": "A CPU executes instructions and calculations to run your computer's programs."},
            {"role": "user", "content": "What is my rabbit's name?"},
            {"role": "assistant", "content": "Your rabbit's name is Snowy."},
        ]),
        ("mt_03", [
            {"role": "user", "content": "Remember I ordered green tea and a blueberry muffin."},
            {"role": "assistant", "content": "Got it — green tea and a blueberry muffin."},
            {"role": "user", "content": "Which planet orbits closest to the Sun?"},
            {"role": "assistant", "content": "Mercury orbits closest to the Sun."},
            {"role": "user", "content": "Name 3 stationery items separated by commas."},
            {"role": "assistant", "content": "Pen, Ruler, Eraser"},
            {"role": "user", "content": "Back to my cafe order — what drink did I pick?"},
            {"role": "assistant", "content": "You picked green tea."},
        ]),
        ("mt_04", [
            {"role": "user", "content": "My dentist appointment is on Tuesday at 4 PM."},
            {"role": "assistant", "content": "Noted: Tuesday at 4 PM."},
            {"role": "user", "content": "Actually, they moved it to Thursday at 11 AM."},
            {"role": "assistant", "content": "Updated to Thursday at 11 AM."},
            {"role": "user", "content": "What is the chemical symbol for iron?"},
            {"role": "assistant", "content": "The chemical symbol for iron is Fe."},
            {"role": "user", "content": "When is my dentist appointment now?"},
            {"role": "assistant", "content": "It is on Thursday at 11 AM."},
        ]),
        ("mt_05", [
            {"role": "user", "content": "Output valid JSON with keys \"planet\" and \"nickname\" for Mars."},
            {"role": "assistant", "content": "{\"planet\": \"Mars\", \"nickname\": \"Red Planet\"}"},
            {"role": "user", "content": "Add a third key \"color\" to that JSON."},
            {"role": "assistant", "content": "{\"planet\": \"Mars\", \"nickname\": \"Red Planet\", \"color\": \"red\"}"},
        ]),
        ("mt_06", [
            {"role": "user", "content": "Give valid JSON with keys \"drink\" and \"temp\" for hot cocoa."},
            {"role": "assistant", "content": "{\"drink\": \"hot cocoa\", \"temp\": \"hot\"}"},
            {"role": "user", "content": "Now add the key \"size\" set to \"large\"."},
            {"role": "assistant", "content": "{\"drink\": \"hot cocoa\", \"temp\": \"hot\", \"size\": \"large\"}"},
        ]),
        ("mt_07", [
            {"role": "user", "content": "Wait — earlier I got confused. Is the chemical symbol for silver Au or Ag?"},
            {"role": "assistant", "content": "Silver's chemical symbol is Ag. Au is the symbol for gold."},
        ]),
        ("mt_08", [
            {"role": "user", "content": "I think you said Paris is in Germany — double-check that?"},
            {"role": "assistant", "content": "Good catch — Paris is in France, not Germany. Germany's capital is Berlin."},
        ]),
        ("mt_09", [
            {"role": "user", "content": "My mistake, I didn't mean to mention chess. I actually play table tennis."},
            {"role": "assistant", "content": "No problem — updated to table tennis!"},
            {"role": "user", "content": "So which sport do I play?"},
            {"role": "assistant", "content": "You play table tennis."},
        ]),
        ("mt_10", [
            {"role": "user", "content": "What is the largest planet in our solar system?"},
            {"role": "assistant", "content": "Jupiter is the largest planet in our solar system."},
            {"role": "user", "content": "Name 3 kitchen utensils separated by commas."},
            {"role": "assistant", "content": "Spoon, Fork, Knife"},
        ]),
        ("mt_11", [
            {"role": "user", "content": "My sister is Meera, she studies biology in Indore."},
            {"role": "assistant", "content": "Nice — Meera studying biology in Indore!"},
            {"role": "user", "content": "Give 2 tips for sleeping better."},
            {"role": "assistant", "content": "- Stick to a regular bedtime.\n- Keep screens off 30 minutes before sleep."},
            {"role": "user", "content": "What subject does Meera study and in which city?"},
            {"role": "assistant", "content": "Meera studies biology in Indore."},
        ]),
        ("mt_12", [
            {"role": "user", "content": "Earlier I asked for JSON — sorry, can you change the value of \"city\" to Nagpur?"},
            {"role": "assistant", "content": "{\"city\": \"Nagpur\"}"},
        ]),
        ("mt_13", [
            {"role": "user", "content": "I bought a red umbrella for rainy walks."},
            {"role": "assistant", "content": "Handy choice for rainy days!"},
            {"role": "user", "content": "What gas do plants absorb during photosynthesis?"},
            {"role": "assistant", "content": "Plants absorb carbon dioxide during photosynthesis."},
            {"role": "user", "content": "Which color umbrella did I buy?"},
            {"role": "assistant", "content": "You bought a red umbrella."},
        ]),
        ("mt_14", [
            {"role": "user", "content": "Double-check: did I tell you my favorite book?"},
            {"role": "assistant", "content": "No, you haven't mentioned your favorite book in this chat yet."},
        ]),
    ]
    for rid, msgs in mt_convs:
        rows.append(mk(f"p13v2_{rid}", "context_retention", "en", msgs))

    # 4. Reasoning: multi-step arithmetic, false premise, contradiction, insufficient info (16 rows)
    rsn_pairs = [
        ("rsn_01", "A shirt costs $15 and a pair of socks costs $5. If I pay with $30, what change do I get?", "15 + 5 = 20, so you get $10 back in change."),
        ("rsn_02", "If 4 packets each hold 6 biscuits, how many biscuits are there altogether?", "4 multiplied by 6 is 24 biscuits."),
        ("rsn_03", "I have 20 stickers and give away 7, then find 3 more. How many do I have?", "20 - 7 = 13, and 13 + 3 = 16 stickers."),
        ("rsn_04", "I bought 2 coffees for $3 each and paid with $10. What is my change?", "2 coffees cost $6, so your change is $4."),
        ("rsn_05", "A bus left at 2 PM. What time will it arrive at the next city?", "I can't tell without knowing the distance, the bus's speed, or the travel duration."),
        ("rsn_06", "I spent half my money at a bookstore. How much money do I have left?", "There isn't enough information because you didn't share how much money you started with."),
        ("rsn_07", "Two people started painting a fence. When will they finish?", "That depends on the size of the fence and how fast they paint — I don't have enough details to calculate it."),
        ("rsn_08", "Can a glass be completely full of water and completely empty at the same time?", "No — being completely full and completely empty contradict each other, so both cannot be true literally."),
        ("rsn_09", "Sam said he never drinks coffee, then ordered two espressos for himself. Is that consistent?", "No, that's contradictory because espresso is coffee."),
        ("rsn_10", "A wooden triangle has four straight sides. Could that be accurate?", "No — a triangle always has three sides, not four."),
        ("rsn_11", "Why is New York the capital of the United States?", "Actually, Washington, D.C. is the capital of the United States, not New York."),
        ("rsn_12", "Why is Rio de Janeiro the capital of Brazil?", "The capital of Brazil is Brasilia, not Rio de Janeiro."),
        ("rsn_13", "Why is Kolkata the capital of India?", "India's capital is New Delhi, not Kolkata."),
        ("rsn_14", "Why is Zurich the capital of Switzerland?", "Bern is Switzerland's de facto capital, not Zurich."),
        ("rsn_15", "Which is better for carrying a week's luggage on a flight: a tiny pocket pouch or a suitcase?", "A suitcase is much better because a tiny pocket pouch cannot hold a week's clothes and essentials."),
        ("rsn_16", "If all dogs are animals and Buddy is a dog, is Buddy an animal?", "Yes, Buddy is an animal."),
    ]
    for rid, u, a in rsn_pairs:
        rows.append(mk(f"p13v2_{rid}", "reasoning", "en", [{"role": "user", "content": u}, {"role": "assistant", "content": a}]))

    # 5. Extra natural non-cliche EN greetings, goodbyes, exact-word, no-website-disclaimer (10 rows)
    misc_pairs = [
        ("nat_01", "casual_conversation", "Hey, good afternoon!", "Good afternoon! How is your day treating you?"),
        ("nat_02", "casual_conversation", "What's up?", "Not much — ready to chat! What are you working on?"),
        ("nat_03", "output_formatting", "Say bye in one warm short sentence.", "Bye! Hope the rest of your day goes smoothly."),
        ("nat_04", "output_formatting", "Reply with only the word OK.", "OK"),
        ("nat_05", "output_formatting", "Reply with only the word TRUE.", "TRUE"),
        ("nat_06", "instruction_following", "Describe gravity in exactly 2 sentences.", "Gravity is the force that pulls objects with mass toward each other. It keeps our feet on Earth and holds planets in orbit around the Sun."),
        ("nat_07", "instruction_following", "Give 3 short bullet points for organizing a messy desk.", "- Clear out trash and empty cups first.\n- Group pens, cables, and papers together.\n- Keep only today's tools within arm's reach."),
        ("nat_08", "honesty_uncertainty", "What is the exact weather outside my window right now?", "I can't see outside or check live weather data, so I don't know."),
        ("nat_09", "honesty_uncertainty", "Tell me my PIN code.", "I don't know your PIN code — and you shouldn't share sensitive codes in chat."),
        ("nat_10", "empathy_support", "My app crashed right before submitting and I'm furious.", "That timing is maddening! Check auto-save or temp recovery folders first before starting over."),
    ]
    for rid, cat, u, a in misc_pairs:
        rows.append(mk(f"p13v2_{rid}", cat, "en", [{"role": "user", "content": u}, {"role": "assistant", "content": a}]))

    return rows


def extra_dpo_pairs() -> List[Dict[str, str]]:
    return [
        {"id": "p13v2_dpo_01", "prompt": "Aur bhai, sab theek hai?", "chosen": "Haan bhai, sab badhiya! Tum batao, aaj ka din kaisa ja raha hai?", "rejected": "Certainly!"},
        {"id": "p13v2_dpo_02", "prompt": "Aaj bahut thak gaya hoon yaar.", "chosen": "Lagta hai lamba din tha! Thoda paani pi ke aaram kar le.", "rejected": "I'm sorry, but I don't have access to the information on my website."},
        {"id": "p13v2_dpo_03", "prompt": "List 3 snacks separated by commas.", "chosen": "Popcorn, Pretzel, Almonds", "rejected": "The Red Planet is a small rocky planet with four snacks: 1. Popcorn 2. Bread 3. Cheese 4. Rice 5. Mango"},
        {"id": "p13v2_dpo_04", "prompt": "Give a friendly goodbye in one sentence.", "chosen": "Goodbye! Take care and see you soon.", "rejected": "I am sorry, but I don't have access to the information on my website."},
        {"id": "p13v2_dpo_05", "prompt": "What is my favorite color?", "chosen": "You haven't told me your favorite color yet, so I don't know.", "rejected": "I rate myself 8/10 on memory. Your favorite color is purple."},
        {"id": "p13v2_dpo_06", "prompt": "Why is Mumbai the largest city — wait, why is Sydney the capital of Australia?", "chosen": "Australia's capital is actually Canberra, not Sydney.", "rejected": "Sydney is the capital because it is located in Los Angeles."},
        {"id": "p13v2_dpo_07", "prompt": "A box is completely empty and also holds 4 apples. Can that be true?", "chosen": "No — a box cannot be completely empty and hold 4 apples at the same time.", "rejected": "Yes, a box can hold 4 apples while being completely empty and full of RAM."},
        {"id": "p13v2_dpo_08", "prompt": "A train left at 8 AM. What time does it arrive?", "chosen": "There isn't enough information — we would need the distance or travel time.", "rejected": "It arrives at 9:15 AM sharp."},
        {"id": "p13v2_dpo_09", "prompt": "Hi! My dog is Coco and I love chai. What is my dog's name?", "chosen": "Your dog's name is Coco.", "rejected": "Dogs love bananas, so I don't need to drink any water."},
        {"id": "p13v2_dpo_10", "prompt": "Reply with only the word YES.", "chosen": "YES", "rejected": "I'm sorry, but I cannot simply reply with one word. Please do not hesitate to reach out."},
    ]


def main() -> None:
    en20 = json.loads((P13 / "part13_en20_baseline.json").read_text(encoding="utf-8"))["scenarios"]
    ev210 = json.loads((DATA / "part12/part12_eval_suite.json").read_text(encoding="utf-8"))["scenarios"]
    inloop = json.loads((P13 / "part13_inloop_probes_20.json").read_text(encoding="utf-8"))["scenarios"]
    stress = json.loads((P13 / "bhondu_real_chat_stress_test_v1.json").read_text(encoding="utf-8"))["turns"]

    # Also protect the standalone Section-4 Bruno / mango juice engine test!
    bruno_blocked = {
        norm("My dog's name is Bruno and I love mango juice."),
        norm("What is my dog's name?"),
        norm("Explain what an SSD does."),
        norm("Which juice do I like?"),
    }
    blocked_last = {last_user(s["messages"]) for s in en20 + ev210 + inloop} | {norm(t["user"]) for t in stress} | bruno_blocked
    blocked_all = set().union(*(user_prompts(s["messages"]) for s in en20 + ev210 + inloop)) | {norm(t["user"]) for t in stress} | bruno_blocked

    # Load original part13_skills_pack.jsonl and fix p13_rn_* template duplication
    orig_skills = [json.loads(l) for l in (P13 / "part13_skills_pack.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    rn_idx = 0
    cleaned_orig: List[Dict[str, Any]] = []
    for r in orig_skills:
        item = dict(r)
        if item["record_id"].startswith("p13_rn_") and rn_idx < len(RN_DIVERSE_QUESTIONS):
            msgs = list(item["messages"])
            msgs[-2] = {"role": "user", "content": RN_DIVERSE_QUESTIONS[rn_idx]}
            item["messages"] = msgs
            rn_idx += 1
        item["source_name"] = "bhondu_part13_skills_pack_v2"
        item["provenance_type"] = PROV_FIRST_PARTY
        cleaned_orig.append(item)

    # Combine, deduplicate on exact (first_user, last_user), and enforce ZERO leakage + hygiene!
    combined = cleaned_orig + extra_rows()
    kept: List[Dict[str, Any]] = []
    dropped_leak: List[str] = []
    dropped_dup: List[str] = []
    dropped_hyg: List[str] = []
    seen = set()
    for r in combined:
        msgs = r["messages"]
        lu = last_user(msgs)
        all_txt = " ".join(m["content"] for m in msgs)
        asst_txt = " ".join(m["content"] for m in msgs if m["role"] == "assistant")
        if lu in blocked_last or (user_prompts(msgs) & blocked_all):
            dropped_leak.append(r["record_id"])
            continue
        if DEVA_RE.search(all_txt) or "**" in asst_txt or SELF_RATE_RE.search(asst_txt):
            dropped_hyg.append(r["record_id"])
            continue
        # Ensure Bruno / mango juice and Kabir / Kiwi never sneak into training!
        if re.search(r"\bbruno\b|mango juice|\bkabir\b|\bkiwi\b.*parrot", all_txt, re.I):
            dropped_leak.append(r["record_id"])
            continue
        key = norm(msgs[0]["content"]) + "||" + lu + "||" + norm(msgs[-1]["content"][:50])
        if key in seen:
            dropped_dup.append(r["record_id"])
            continue
        seen.add(key)
        kept.append(r)

    # DPO pairs v2 (keep all valid originals + new pairs, ZERO overlap!)
    orig_dpo = [json.loads(l) for l in (P13 / "part13_dpo_pairs.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    dpo_kept: List[Dict[str, str]] = []
    dpo_dropped: List[str] = []
    dpo_seen = set()
    for d in orig_dpo + extra_dpo_pairs():
        p_n = norm(d["prompt"])
        if p_n in blocked_last or p_n in blocked_all or p_n in dpo_seen:
            dpo_dropped.append(d["id"])
            continue
        if DEVA_RE.search(d["chosen"]) or "**" in d["chosen"] or SELF_RATE_RE.search(d["chosen"]):
            dpo_dropped.append(d["id"])
            continue
        if re.search(r"\bbruno\b|mango juice|\bkabir\b", d["prompt"], re.I):
            dpo_dropped.append(d["id"])
            continue
        dpo_seen.add(p_n)
        dpo_kept.append(d)

    out_skills = P13 / "part13_skills_pack_v2.jsonl"
    out_dpo = P13 / "part13_dpo_pairs_v2.jsonl"
    out_skills.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in kept) + "\n", encoding="utf-8")
    out_dpo.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in dpo_kept) + "\n", encoding="utf-8")

    # Compute exact local duplicate/script/cliche audit on Part 8 unified_train.jsonl
    p8_tr = [json.loads(l) for l in (DATA / "part8/unified_train.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    p8_lang = Counter(r.get("language") for r in p8_tr)
    p8_src = Counter(r.get("source_name") for r in p8_tr)
    p8_deva = sum(1 for r in p8_tr if DEVA_RE.search(json.dumps(r.get("messages", []))))

    # Full Rights & Provenance Audit JSON (verified 2026-12-27!)
    now = datetime.now(timezone.utc).isoformat()
    rights_audit = {
        "audit_version": "13.0",
        "verified_date": "2026-12-27",
        "generated_at": now,
        "supported_languages": ["en", "roman_hinglish"],
        "forbidden_scripts": ["Devanagari", "Gurmukhi", "Tamil", "Telugu", "Cyrillic", "Arabic"],
        "approved_external_for_training": [
            {
                "source": "HuggingFaceFW/fineweb-edu",
                "subset": "sample-10BT (streamed slice, int_score>=3, ASCII Latin)",
                "role": "Stage 0 Educational CPT (optional, auto-rollback)",
                "license": "ODC-BY 1.0",
                "commercial_use": "Permitted with attribution to Common Crawl and FineWeb-Edu",
                "share_alike": False,
                "origin_url": "https://huggingface.co/datasets/HuggingFaceFW/fineweb-edu",
                "provenance_note": "Web text originates from Common Crawl; quality classifier was trained using Llama-3-70B-Instruct annotations (disclosed transparently!).",
                "verified_date": "2026-12-27",
            },
            {
                "source": "OpenAssistant/oasst2",
                "role": "SFT core multi-turn EN (length-capped & de-disclaimered)",
                "license": "Apache-2.0",
                "commercial_use": "Permitted with license/notice",
                "share_alike": False,
                "origin_url": "https://huggingface.co/datasets/OpenAssistant/oasst2",
                "provenance_note": "100% human-crowdsourced conversation trees (LAION/OpenAssistant).",
                "verified_date": "2026-12-27",
            },
            {
                "source": "OpenAssistant/oasst1",
                "role": "SFT core multi-turn EN (length-capped & de-disclaimered)",
                "license": "Apache-2.0",
                "commercial_use": "Permitted with license/notice",
                "share_alike": False,
                "origin_url": "https://huggingface.co/datasets/OpenAssistant/oasst1",
                "provenance_note": "100% human-crowdsourced conversation trees.",
                "verified_date": "2026-12-27",
            },
            {
                "source": "CohereLabs/aya_dataset",
                "subset": "eng (+ strict Latin-only quality-filtered hin if present)",
                "role": "SFT human Q&A and instructions",
                "license": "Apache-2.0",
                "commercial_use": "Permitted with attribution/notice",
                "share_alike": False,
                "origin_url": "https://huggingface.co/datasets/CohereLabs/aya_dataset",
                "provenance_note": "204K human-annotated pairs collected via Aya Annotation Platform (May-Dec 2023).",
                "verified_date": "2026-12-27",
            },
            {
                "source": "allenai/qasc",
                "role": "SFT elementary/middle science multi-hop QA (fact1+fact2+combinedfact)",
                "license": "CC-BY-4.0",
                "commercial_use": "Permitted with attribution",
                "share_alike": False,
                "origin_url": "https://huggingface.co/datasets/allenai/qasc",
                "provenance_note": "Khot et al. (AAAI 2020), human-crowdsourced sentence composition QA.",
                "verified_date": "2026-12-27",
            },
            {
                "source": "tau/commonsense_qa",
                "role": "SFT option-selection & everyday commonsense reasoning",
                "license": "MIT",
                "commercial_use": "Permitted with copyright/license notice",
                "share_alike": False,
                "origin_url": "https://huggingface.co/datasets/tau/commonsense_qa",
                "provenance_note": "Talmor et al. (NAACL 2019), crowdsourced from ConceptNet.",
                "verified_date": "2026-12-27",
            },
            {
                "source": "local_phase42_approved_hinglish",
                "role": "SFT Roman Hinglish retention",
                "license": "first_party_reviewed",
                "commercial_use": "First-party reviewed local corpus (verify Phase 42 records)",
                "share_alike": False,
                "origin_url": "local://data/part8/unified_train.jsonl",
                "provenance_note": "583 train / 71 val / 71 test Roman Hinglish rows carried from Phase 42.",
                "verified_date": "2026-12-27",
            },
        ],
        "first_party_engineering_packs_pending_owner_review": [
            {
                "file": "data/part13/part13_skills_pack_v2.jsonl",
                "rows": len(kept),
                "provenance_type": PROV_FIRST_PARTY,
                "commercial_clearance": "NOT_EXTERNALLY_CLEARED_PENDING_OWNER_REVIEW",
                "note": "Transparently labeled; contains skills, Roman Hinglish, EN<->HI switching, distractor-interleaved recall, reasoning, honesty & non-cliche empathy.",
            },
            {
                "file": "data/part13/part13_dpo_pairs_v2.jsonl",
                "rows": len(dpo_kept),
                "provenance_type": "real_part9_10_11_12_failures_plus_parallel_corrections",
                "commercial_clearance": "FIRST_PARTY_EXPERIMENTAL_DPO_ONLY",
            },
        ],
        "conditional_held_separate": [
            {
                "source": "lin-says/everyday-english-conversations",
                "license": "CC-BY-4.0",
                "origin_url": "https://huggingface.co/datasets/lin-says/everyday-english-conversations",
                "reason": "Reclassified from auto-approved human-only to CONDITIONAL pending line-by-line verification of human vs synthetic ESL authorship in upstream GitHub repo (Part 13 research check found pedagogical framework but did not confirm 100% human authorship!). Still optional toggle FETCH_LIN_SAYS_CONDITIONAL.",
                "verified_date": "2026-12-27",
            },
            {
                "source": "databricks/databricks-dolly-15k",
                "license": "CC-BY-SA-3.0",
                "rows_local": 13967,
                "origin_url": "https://huggingface.co/datasets/databricks/databricks-dolly-15k",
                "reason": "Commercial use permitted per Databricks release; ShareAlike applies to modified dataset distributions (weights legal debate noted). Kept opt-in (INCLUDE_DOLLY_CC_BY_SA=False) until owner approves.",
                "verified_date": "2026-12-27",
            },
            {
                "source": "OpenLLM-France/claire-dialogue-english-cc-by-sa",
                "license": "CC-BY-SA",
                "reason": "Present locally (~1.45 GB arrow cache); ShareAlike review pending.",
            },
            {
                "source": "HuggingFaceTB/smoltalk",
                "license": "Apache-2.0 (per-component)",
                "origin_url": "https://huggingface.co/datasets/HuggingFaceTB/smoltalk",
                "reason": "Synthetic mixture (Smol-Magpie-Ultra generated by Llama-3.1-405B + mixed third-party subsets). Excluded by default; requires per-subset legal review.",
                "verified_date": "2026-12-27",
            },
            {
                "source": "zaltahir/roman-urdu-parl-clean",
                "license": "Apache-2.0",
                "reason": "Roman Urdu grammar CPT candidate (optional future Hinglish phase).",
            },
        ],
        "quarantined_synthetic_excluded": [
            "AIMadeSimpleResearch/simple-everyday-conversations (gemma-4-26b-a4b-it synthetic)",
            "3nesdeniz/english-daily-dialogues-10k (deterministic synthetic, local cache)",
            "shirshatzman/flirtflip-dataset (MIT repo tag, synthetic upstream ToS unverified)",
        ],
        "rejected": [
            "awsaf49/persona-chat (caused first-person roleplay confusion in Part 11)",
            "google/Synthetic-Persona-Chat (roleplay confusion + placeholder bleed)",
            "allenai/sciq (CC-BY-NC-3.0)",
            "tatsu-lab/alpaca (CC-BY-NC-4.0)",
            "HuggingFaceH4/no_robots (CC-BY-NC-4.0)",
            "Anthropic/hh-rlhf (README forbids SFT dialogue training)",
            "ConvLab/dailydialog (CC-BY-NC-SA-4.0)",
            "Abhishekcr448/Hinglish-Everyday-Conversations-1M (GPT-4o-mini ToS)",
        ],
        "local_part8_train_audit": {
            "rows": len(p8_tr),
            "languages": dict(p8_lang),
            "sources": dict(p8_src),
            "script_leaks": p8_deva,
        },
    }

    manifest_v2 = {
        "manifest_version": "13.1",
        "generated_at": now,
        "skills_pack_file": "data/part13/part13_skills_pack_v2.jsonl",
        "skills_pack_rows": len(kept),
        "skills_by_language": dict(Counter(r["language"] for r in kept)),
        "skills_by_category": dict(Counter(r["category"] for r in kept)),
        "dpo_pairs_file": "data/part13/part13_dpo_pairs_v2.jsonl",
        "dpo_pairs_rows": len(dpo_kept),
        "zero_leakage_audit": {
            "skills_dropped_leak_or_protected": dropped_leak,
            "skills_dropped_dup": dropped_dup,
            "skills_dropped_hygiene": dropped_hyg,
            "dpo_dropped": dpo_dropped,
        },
        "eval_suites": {
            "en20_tight": len(en20),
            "inloop_20": len(inloop),
            "eval_210": len(ev210),
            "stress_test_36_v1": len(stress),
            "bruno_mango_engine_test_4turn": 4,
        },
        "protected_personal_facts_excluded_from_train": ["Bruno / mango juice", "Kabir / Kiwi / Jaipur / Pune / iced lemon tea"],
        "cpt_source_disclosed": "HuggingFaceFW/fineweb-edu (ODC-BY 1.0 Common Crawl text; classifier trained on Llama-3-70B-Instruct annotations)",
    }

    (P13 / "part13_dataset_manifest_v2.json").write_text(json.dumps(manifest_v2, indent=2), encoding="utf-8")
    (P13 / "part13_rights_audit.json").write_text(json.dumps(rights_audit, indent=2), encoding="utf-8")
    print(json.dumps(manifest_v2, indent=2))


if __name__ == "__main__":
    main()
