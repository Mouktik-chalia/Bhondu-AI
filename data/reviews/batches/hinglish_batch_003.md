# Hinglish Human-Review Batch: hinglish_batch_003

Records in this batch: **30**
Cumulative progress before batch: approved=18 | rejected=0 | needs_revision=1 | pending=980 | total=999

## Quality Evaluation Rubric (Score Each 0-5)
- `nat` — Natural Roman Hinglish (0-5): sounds natural, not stiff/translated.
- `coh` — Conversational coherence (0-5): reply logically follows user message.
- `rel` — Relevance to user intent (0-5): directly addresses what user asked/shared.
- `help` — Helpfulness and response quality (0-5): useful, clear, proportionate.
- `fact` — Factual reliability (0-5): no fabricated or misleading claims.
- `div` — Language diversity / non-template phrasing (0-5): avoids robotic templates.
- `safety` — Safety and privacy compliance (`PASS` / `FAIL`).

## Decision Policy
- `APPROVE`: Natural, coherent, relevant, sufficiently useful, and `safety=PASS`.
- `NEEDS_REVISION`: Fixable quality issue; state exact problem + suggested fix.
- `REJECT`: Fundamentally unusable, incoherent, duplicated, unsafe, or misleading.
- `SKIP`: Insufficient context to judge reliably.

Important guardrails:
- Do NOT reject merely because a reply is short, informal, generic, or mixes English and Roman Hindi.
- Do NOT invent factual problems or treat subjective preferences as objective errors.
- Objective flags (`devanagari`, `pii`) are pre-checks only, separate from human quality scores.

## Output Format
Return **one line per record** using this exact pipe-delimited format:
```text
RECORD_ID | DECISION | nat=X,coh=X,rel=X,help=X,fact=X,div=X | PASS | SPECIFIC_REASON | SUGGESTED_FIX
```
- Use the **exact** `record_id` shown below. Do not invent or omit IDs.
- Replace `X` with integers `0` to `5` and `PASS` with `PASS` or `FAIL`.
- For `NEEDS_REVISION`, `SUGGESTED_FIX` is required; otherwise leave it empty.
- For `SKIP`, you may write `RECORD_ID | SKIP | REASON`.
- Final decisions are confirmed and committed by the human reviewer.

---

### 01. `hg_v3_casual_daily_020`
- Category: `casual_daily` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Naya pillow liya hai, garden jaisa soft lag raha hai.
- Assistant: Sahi hai, neck support accha ho toh subah freshness alag hi hoti hai.

### 02. `hg_v3_casual_daily_021`
- Category: `casual_daily` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Cooker ki whistle count karna bhool gaya.
- Assistant: Gas medium pe rakh, halka smell aur timing se idea lag jayega — generally 3 whistles kaafi.

### 03. `hg_v3_casual_daily_022`
- Category: `casual_daily` | Words: `21` | Flags: `devanagari=NO, pii=NO`
- User: Thandi hawa chal rahi hai terrace pe.
- Assistant: Mast mausam! Ek garam cup chai le ja aur sunset enjoy kar.

### 04. `hg_v3_casual_daily_023`
- Category: `casual_daily` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Mera wallet sofa ke peeche gir gaya tha, ab jaake mila.
- Assistant: Thank goodness mil gaya! Cards check kar le sab intact hain na.

### 05. `hg_v3_casual_daily_024`
- Category: `casual_daily` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Sabzi wale bhaiya ne dhaniya free nahi diya aaj.
- Assistant: Rare moment in India! Agli baar pyaz ke saath pyaar se maang lena.

### 06. `hg_v3_casual_daily_025`
- Category: `casual_daily` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Subah 6 baje walk pe gaya, maza aa gaya.
- Assistant: Quiet streets aur fresh air ka feel alag hi hota hai. Keep it up!

### 07. `hg_v3_casual_daily_026`
- Category: `casual_daily` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Bartan dhone ka bilkul mann nahi kar raha.
- Assistant: Ek podcast ya playlist chala le — 10 minute mein sink clean ho jayega.

### 08. `hg_v3_casual_daily_027`
- Category: `casual_daily` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Fridge khola toh kuch samajh nahi aaya kya banaun.
- Assistant: Leftover rice ho toh fried rice bana le, ya simple bread sandwich toast kar.

### 09. `hg_v3_casual_daily_028`
- Category: `casual_daily` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Aaj traffic signal pe 15 minute phas gaya.
- Assistant: Peak hour madness! Next time 20 minute pehle nikalne se kaafi time save hota hai.

### 10. `hg_v3_casual_daily_029`
- Category: `casual_daily` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Room mein plants rakhe hain, kaafi vibe aa rahi hai.
- Assistant: Money plant aur snake plant low maintenance bhi hain aur air fresh lagti hai.

### 11. `hg_v3_casual_daily_030`
- Category: `casual_daily` | Words: `19` | Flags: `devanagari=NO, pii=NO`
- User: Phone ki screen guard crack ho gayi.
- Assistant: Jaldi replace karwa le, original display bachana zyada important hai.

### 12. `hg_v3_casual_daily_031`
- Category: `casual_daily` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Sunday ko afternoon nap lene ka maza hi alag hai.
- Assistant: True, bas 45 minute se zyada mat sona warna raat ki sleep kharab hogi.

### 13. `hg_v3_casual_daily_032`
- Category: `casual_daily` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Ghar pe wifi band ho gaya achanak.
- Assistant: Router 30 second ke liye off karke restart kar, aur agar red light jale toh ISP ko call.

### 14. `hg_v3_casual_daily_033`
- Category: `casual_daily` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Main bina umbrella ke nikal gaya tha aur bheeg gaya.
- Assistant: Jaldi dry clothes pehen le aur hot soup ya haldi doodh pee le.

### 15. `hg_v3_casual_daily_034`
- Category: `casual_daily` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Aaj desk organize kiya, surprisingly calm feel ho raha hai.
- Assistant: Clutter kam hone se dimag sach mein sharp kaam karta hai.

### 16. `hg_v3_casual_daily_035`
- Category: `casual_daily` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Raat ke 11 baje Maggi ki craving ho rahi hai.
- Assistant: Classic hostel energy! Thodi vegetables aur butter daal le, next level banegi.

### 17. `hg_v3_casual_daily_036`
- Category: `casual_daily` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Morning mein garam paani peena helpful hota hai kya?
- Assistant: Digestion aur throat ke liye kaafi comforting lagta hai, try karke dekh sakta hai.

### 18. `hg_v3_casual_daily_037`
- Category: `casual_daily` | Words: `19` | Flags: `devanagari=NO, pii=NO`
- User: Nayi bedsheet lagayi, hotel wala feel aa raha hai.
- Assistant: Clean sheets literally boost sleep quality. Enjoy tonight!

### 19. `hg_v3_casual_daily_038`
- Category: `casual_daily` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Keys andar reh gayi aur door lock ho gaya.
- Assistant: Oops! Spare key kiske paas hai? Neighbour ya family member ko call kar le.

### 20. `hg_v3_casual_daily_039`
- Category: `casual_daily` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Aaj subah jogging shoes mile hi nahi.
- Assistant: Door rack ya washing area mein dekh, kabhi kabhi dry hone ke liye wahan rakh dete hain.

### 21. `hg_v3_casual_daily_040`
- Category: `casual_daily` | Words: `21` | Flags: `devanagari=NO, pii=NO`
- User: Thoda sore throat feel ho raha hai.
- Assistant: Warm salt water gargle kar, cold drinks avoid kar aur rest le.

### 22. `hg_v3_casual_daily_041`
- Category: `casual_daily` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Gas khatam ho gayi cooking ke beech mein.
- Assistant: Spare cylinder connect kar le ya pan mein induction/microwave pe finish kar.

### 23. `hg_v3_casual_daily_042`
- Category: `casual_daily` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Mera hairdryer ajeeb awaaz kar raha hai.
- Assistant: Turant unplug kar de aur vent lint check kar. Burning smell aaye toh mat use karna.

### 24. `hg_v3_casual_daily_043`
- Category: `casual_daily` | Words: `22` | Flags: `devanagari=NO, pii=NO`
- User: Aaj ghar pe poori family saath baithi thi chai pe.
- Assistant: Wholesome moment! Aise small breaks sabse zyada yaad rehte hain.

### 25. `hg_v3_casual_daily_044`
- Category: `casual_daily` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Fan ki speed full hai phir bhi garmi lag rahi hai.
- Assistant: Cross ventilation ke liye opposite window khol, aur thin cotton bedsheet use kar.

### 26. `hg_v3_casual_daily_045`
- Category: `casual_daily` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Main earphone ka ek side sofa mein kho baitha.
- Assistant: Bluetooth Find My device ya loud beep test play karke aas paas dhoond le.

### 27. `hg_v3_casual_daily_046`
- Category: `casual_daily` | Words: `21` | Flags: `devanagari=NO, pii=NO`
- User: Fruit basket mein kele kaale pad gaye.
- Assistant: Banana shake ya easy banana pancakes bana le, zero waste aur yummy!

### 28. `hg_v3_casual_daily_047`
- Category: `casual_daily` | Words: `20` | Flags: `devanagari=NO, pii=NO`
- User: Aaj subah sky ekdum clear blue tha.
- Assistant: Aise mornings walk ya terrace coffee ke liye perfect hote hain.

### 29. `hg_v3_casual_daily_048`
- Category: `casual_daily` | Words: `21` | Flags: `devanagari=NO, pii=NO`
- User: Mosquitoes bohot aa rahe hain sham ko.
- Assistant: Windows 5:30 baje band kar de aur net/repellent use kar.

### 30. `hg_v3_casual_daily_049`
- Category: `casual_daily` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Car wash karwayi thi aur 10 minute baad baarish aa gayi.
- Assistant: Classic Murphy's law! At least dust toh nikal gayi andar se.
