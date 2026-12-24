# Hinglish Human-Review Batch: hinglish_batch_015

Records in this batch: **100**
Cumulative progress before batch: approved=665 | rejected=0 | needs_revision=134 | pending=200 | total=999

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

### 01. `hg_v3_problem_solving_100`
- Category: `problem_solving` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Overwhelmed ho jab sab kuch ek saath toot jaaye.
- Assistant: Deep breath, 1 single controllable fix pick kar, resolve kar, phir next — panic kabhi speed nahi badhata.

### 02. `hg_v3_multi_turn_001`
- Category: `multi_turn` | Words: `44` | Flags: `devanagari=NO, pii=NO`
- User: Weekend pe kahin short trip ka plan hai.
- Assistant: Mast idea! Hills jaane ka mann hai ya nearby lake/fort?
User: Hills, par sirf 2 din hain.
Assistant: Toh travel time max 4-5 ghante rakh, warna aadha weekend gaadi mein nikal jayega.

### 03. `hg_v3_multi_turn_002`
- Category: `multi_turn` | Words: `38` | Flags: `devanagari=NO, pii=NO`
- User: Python seekhna start karna hai scratch se.
- Assistant: Awesome! Daily kitna time de paoge?
User: Around 1 hour roz.
Assistant: Perfect: week 1 basics, week 2 lists/dicts/functions, week 3-4 ek chhota CLI project bana.

### 04. `hg_v3_multi_turn_003`
- Category: `multi_turn` | Words: `39` | Flags: `devanagari=NO, pii=NO`
- User: Diet thodi cleaner karni hai mujhe.
- Assistant: Great start — sabse easy swap kaunsa lagta hai?
User: Late night sugary snacks band karna.
Assistant: Sahi target! Roasted makhana ya fruits ready rakhna taaki craving aaye toh smart backup mile.

### 05. `hg_v3_multi_turn_004`
- Category: `multi_turn` | Words: `37` | Flags: `devanagari=NO, pii=NO`
- User: Room ka look boring lag raha hai.
- Assistant: Budget tight hai ya full makeover?
User: Low budget, bas fresh vibe chahiye.
Assistant: Ek warm lamp, clean bedsheet, aur 2 indoor plants — under ₹1000 mein noticeable difference.

### 06. `hg_v3_multi_turn_005`
- Category: `multi_turn` | Words: `39` | Flags: `devanagari=NO, pii=NO`
- User: Exam revision chart banana hai 5 subjects ke liye.
- Assistant: Kitne din bache hain exams mein?
User: Bas 12 din.
Assistant: 2 days per subject + last 2 days mixed past papers aur weak-topic recap. Balanced aur realistic.

### 07. `hg_v3_multi_turn_006`
- Category: `multi_turn` | Words: `42` | Flags: `devanagari=NO, pii=NO`
- User: Naya laptop lena hai coding ke liye.
- Assistant: Main use web dev hai ya ML/data bhi?
User: Dono thoda-thoda.
Assistant: Minimum 16GB RAM aur 512GB SSD prioritize kar; heavy ML training ke liye cloud GPU (Colab) use kar lena.

### 08. `hg_v3_multi_turn_007`
- Category: `multi_turn` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Mountain trip packing checklist chahiye.
- Assistant: Season kaunsa hai — summer ya winter?
User: Early winter, light thand.
Assistant: Layering best hai: thermal, fleece, windcheater, extra socks, lip balm, aur comfortable grip shoes.

### 09. `hg_v3_multi_turn_008`
- Category: `multi_turn` | Words: `41` | Flags: `devanagari=NO, pii=NO`
- User: Ek side project idea chahiye portfolio ke liye.
- Assistant: Kis domain mein interest hai — web, AI, ya tools?
User: AI + practical daily utility.
Assistant: Local personal notes RAG search tool bana — SQLite FTS5, clean tests, aur zero paid API cost.

### 10. `hg_v3_multi_turn_009`
- Category: `multi_turn` | Words: `41` | Flags: `devanagari=NO, pii=NO`
- User: Is saal 12 books padhne ka goal rakha hai.
- Assistant: Realistic! One book per month. Fiction pasand hai ya non-fiction?
User: Mix — dono alternate karunga.
Assistant: Best approach! Heavy non-fiction ke baad light fiction momentum alive rakhta hai.

### 11. `hg_v3_multi_turn_010`
- Category: `multi_turn` | Words: `39` | Flags: `devanagari=NO, pii=NO`
- User: Friends ko dinner pe bula raha hoon, budget menu bata.
- Assistant: Kitne log aa rahe hain?
User: 6 friends total.
Assistant: One-pot pav bhaji ya veg pulao + raita + simple ice cream. Tasty, filling aur stress-free prep.

### 12. `hg_v3_multi_turn_011`
- Category: `multi_turn` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Morning workout habit start karni hai.
- Assistant: Home bodyweight ya gym?
User: Home pe 20 min.
Assistant: Push-ups, squats, planks, jumping jacks — 3 rounds. Raat ko mat aur shoes ready rakh dena.

### 13. `hg_v3_multi_turn_012`
- Category: `multi_turn` | Words: `41` | Flags: `devanagari=NO, pii=NO`
- User: Git branch messy ho gayi hai commits se.
- Assistant: Already shared/pushed hai ya sirf local?
User: Sirf local hai abhi.
Assistant: Interactive rebase ya fresh branch pe cherry-pick se clean kar sakta hai — pehle backup branch bana lena.

### 14. `hg_v3_multi_turn_013`
- Category: `multi_turn` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Technical interview next week hai.
- Assistant: Language aur role bata de.
User: Python backend intern.
Assistant: HTTP basics, REST design, SQL joins/indexes, dict/list complexity, aur apne 2 projects ka clear walkthrough revise kar.

### 15. `hg_v3_multi_turn_014`
- Category: `multi_turn` | Words: `41` | Flags: `devanagari=NO, pii=NO`
- User: Focus playlist banana hai coding ke liye.
- Assistant: Lyrics wale tracks distract karte hain kya?
User: Haan, words sunke typing break hoti hai.
Assistant: Lo-fi beats, ambient synth, ya video-game soundtracks best hain — steady rhythm bina lyric interference.

### 16. `hg_v3_multi_turn_015`
- Category: `multi_turn` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Phone photos backup ka simple plan?
- Assistant: Kitna GB data hai roughly?
User: Around 80 GB.
Assistant: Monthly ek copy external SSD pe rakh + selective favorites cloud mein sync kar (3-2-1 rule).

### 17. `hg_v3_multi_turn_016`
- Category: `multi_turn` | Words: `37` | Flags: `devanagari=NO, pii=NO`
- User: Balcony ke liye low-maintenance plant suggest kar.
- Assistant: Direct sunlight kitni der aati hai?
User: Subah sirf 2 ghante.
Assistant: Money plant, snake plant ya ZZ plant best fit hain — kam paani aur forgiving nature.

### 18. `hg_v3_multi_turn_017`
- Category: `multi_turn` | Words: `42` | Flags: `devanagari=NO, pii=NO`
- User: First time dal tadka try kar raha hoon.
- Assistant: Toor dal hai ya moong?
User: Toor dal.
Assistant: 30 min soak karke 3-4 whistles cook kar, aur ghee mein jeera, lahsun, hing + red chilli ka fresh tadka end mein daal.

### 19. `hg_v3_multi_turn_018`
- Category: `multi_turn` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Study desk ergonomic banana hai.
- Assistant: Laptop alone use karta hai ya external monitor?
User: Sirf laptop.
Assistant: Laptop stand + affordable external keyboard/mouse le le; neck strain almost turant kam ho jaata hai.

### 20. `hg_v3_multi_turn_019`
- Category: `multi_turn` | Words: `41` | Flags: `devanagari=NO, pii=NO`
- User: Time kahan ja raha hai samajh nahi aa raha.
- Assistant: Ek chhota audit try karega?
User: Haan, kaise karoon?
Assistant: 3 din har 2 ghante ek line likh ki kya kar raha tha — instant hidden time-leaks dikh jaate hain.

### 21. `hg_v3_multi_turn_020`
- Category: `multi_turn` | Words: `43` | Flags: `devanagari=NO, pii=NO`
- User: Podcast start karne ka idea hai college friends ke saath.
- Assistant: Niche sochi hai ya general chat?
User: Student life + tech myths.
Assistant: Pehle 3 test episodes phone mic se quiet room mein record kar; gear khareedne se pehle consistency test kar.

### 22. `hg_v3_multi_turn_021`
- Category: `multi_turn` | Words: `37` | Flags: `devanagari=NO, pii=NO`
- User: Coffee brewing ghar pe upgrade karni hai.
- Assistant: Instant se shift kar rahe ho?
User: Haan, kuch affordable chahiye.
Assistant: French press ya South Indian filter steel set try kar — rich flavor aur zero pod waste.

### 23. `hg_v3_multi_turn_022`
- Category: `multi_turn` | Words: `43` | Flags: `devanagari=NO, pii=NO`
- User: GitHub README ko cleaner banana hai.
- Assistant: Abhi kya missing lag raha hai?
User: Users ko run karne ka quick step nahi milta.
Assistant: Top pe 3-line Quick Start block daal (install, run, test) — first impression turant crisp ho jaata hai.

### 24. `hg_v3_multi_turn_023`
- Category: `multi_turn` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Cycling commute start karoon office ke liye?
- Assistant: Distance kitna hai one-way?
User: About 5 km flat road.
Assistant: Perfect distance! Helmet, front/rear lights aur spare t-shirt office mein rakhna mat bhoolna.

### 25. `hg_v3_multi_turn_024`
- Category: `multi_turn` | Words: `40` | Flags: `devanagari=NO, pii=NO`
- User: Monthly grocery bill kam karna hai.
- Assistant: Sabse zyada spend kis category mein ja raha hai?
User: Snacks aur packaged drinks.
Assistant: Wahi biggest easy win hai — weekly bulk fruits/makhana replace kar de, health aur wallet dono happy.

### 26. `hg_v3_multi_turn_025`
- Category: `multi_turn` | Words: `43` | Flags: `devanagari=NO, pii=NO`
- User: Coding project mein tests likhna boring lag raha hai.
- Assistant: Kahan se overwhelm ho raha hai?
User: Samajh nahi aata pehle kya test karoon.
Assistant: Sirf core happy path + 2 nasty edge cases (empty input, bad value) likh. Confidence instantly double hoga.

### 27. `hg_v3_multi_turn_026`
- Category: `multi_turn` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Winter skincare simple routine chahiye.
- Assistant: Skin dry lagti hai ya oily?
User: Kaafi dry aur tight.
Assistant: Gentle non-foaming cleanser, moisturizer immediately after wash, aur subah sunscreen — bas 3 steps.

### 28. `hg_v3_multi_turn_027`
- Category: `multi_turn` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Weekend pe parents ke saath kuch fun plan?
- Assistant: Indoor cozy ya light outdoor?
User: Light outdoor preferred.
Assistant: Subah botanical garden/park walk + unki favorite breakfast spot — calm aur memorable.

### 29. `hg_v3_multi_turn_028`
- Category: `multi_turn` | Words: `42` | Flags: `devanagari=NO, pii=NO`
- User: Resume mein project bullets weak lag rahe hain.
- Assistant: Ek sample line dikha de.
User: 'Made a search app using SQLite.'
Assistant: Stronger: 'Built local SQLite FTS5 search engine with BM25 ranking, sub-50ms queries, and 15 unit tests.'

### 30. `hg_v3_multi_turn_029`
- Category: `multi_turn` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Password reuse band karna hai finally.
- Assistant: Kitne major accounts hain approx?
User: 15-20 main wale.
Assistant: Ek trusted password manager mein 5 top accounts (email, bank, GitHub) aaj migrate kar, baaki weekend pe.

### 31. `hg_v3_multi_turn_030`
- Category: `multi_turn` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Rainy season mein clothes dry nahi ho rahe.
- Assistant: Balcony covered hai?
User: Haan, par humidity high hai.
Assistant: Extra spin cycle chala, clothes rack fan ke saamne rakh aur gap chhod ke hang kar.

### 32. `hg_v3_multi_turn_031`
- Category: `multi_turn` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Daily news follow karni hai bina doomscroll kiye.
- Assistant: Kitna time allocate karna chahta hai?
User: 15 min subah bas.
Assistant: Ek concise morning digest newsletter/RSS padh, live breaking-news alerts off rakh.

### 33. `hg_v3_multi_turn_032`
- Category: `multi_turn` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Dog ko basic sit command sikhaani hai.
- Assistant: Treat motivated hai kya?
User: Bohot zyada!
Assistant: Treat nose ke upar slightly peeche move kar — jaise hi hips floor touch karein, 'Sit!' bolke reward de.

### 34. `hg_v3_multi_turn_033`
- Category: `multi_turn` | Words: `39` | Flags: `devanagari=NO, pii=NO`
- User: SQL basics revise karne hain 2 din mein.
- Assistant: Focus queries pe hai ya schema design?
User: Queries aur joins.
Assistant: SELECT/WHERE/GROUP BY/HAVING + INNER/LEFT JOIN + subqueries ko ek real sample table pe practice kar.

### 35. `hg_v3_multi_turn_034`
- Category: `multi_turn` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Laptop trackpad occasionally freeze ho raha hai.
- Assistant: Driver update check kiya?
User: Abhi nahi.
Assistant: Device Manager mein touchpad driver update/reinstall kar, aur dust/moisture surface wipe kar.

### 36. `hg_v3_multi_turn_035`
- Category: `multi_turn` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Budget birthday party plan karni hai ghar pe.
- Assistant: Theme ya casual hangout?
User: Casual with music & games.
Assistant: DIY taco/pasta bar, fairy lights, curated playlist aur 2 fast party games — instant hit!

### 37. `hg_v3_multi_turn_036`
- Category: `multi_turn` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Evening chai ke saath light snack option?
- Assistant: Spicy pasand hai ya crunchy mild?
User: Crunchy mild.
Assistant: Roasted chana, murmura bhel, ya lightly salted makhana.

### 38. `hg_v3_multi_turn_037`
- Category: `multi_turn` | Words: `37` | Flags: `devanagari=NO, pii=NO`
- User: Coding speed improve karni hai editor mein.
- Assistant: Abhi kaunsa editor use kar raha hai?
User: VS Code.
Assistant: Multi-cursor (`Alt+Click`/`Ctrl+D`), Quick Open (`Ctrl+P`), aur rename symbol (`F2`) master kar le.

### 39. `hg_v3_multi_turn_038`
- Category: `multi_turn` | Words: `40` | Flags: `devanagari=NO, pii=NO`
- User: Sleep timing 2am se 11:30pm shift karni hai.
- Assistant: Ek hafta gradual plan ok hai?
User: Haan, easy step chahiye.
Assistant: Har 2 din mein 30 min pehle bed, evening caffeine band, aur subah bright sunlight zaroor le.

### 40. `hg_v3_multi_turn_039`
- Category: `multi_turn` | Words: `41` | Flags: `devanagari=NO, pii=NO`
- User: Apartment shift karne ka plan hai next month.
- Assistant: Packing start kar di kya?
User: Nahi, abhi boxes bhi nahi liye.
Assistant: Aaj se rarely-used books/winter wear box kar, aur har box pe room + contents clearly label kar.

### 41. `hg_v3_multi_turn_040`
- Category: `multi_turn` | Words: `37` | Flags: `devanagari=NO, pii=NO`
- User: Photography phone se improve karni hai.
- Assistant: Landscape pasand hai ya portraits?
User: Street aur candid.
Assistant: Gridlines on kar (rule of thirds), soft golden-hour light use kar aur subject pe tap-expose adjust kar.

### 42. `hg_v3_multi_turn_041`
- Category: `multi_turn` | Words: `37` | Flags: `devanagari=NO, pii=NO`
- User: Presentation audience engage nahi ho rahi.
- Assistant: Slide density kaisi hai?
User: Har slide pe full paragraphs hain.
Assistant: Text 70% trim kar, ek bold takeaway + visual rakho aur har 5 min ek quick question poocho.

### 43. `hg_v3_multi_turn_042`
- Category: `multi_turn` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Laptop cooling pad actually help karta hai?
- Assistant: Bottom vents kaunsi side hain?
User: Seedha bottom pe.
Assistant: Haan, elevated airflow 3-7°C drop de sakta hai; pehle vents dust-clean karna mat bhoolna.

### 44. `hg_v3_multi_turn_043`
- Category: `multi_turn` | Words: `43` | Flags: `devanagari=NO, pii=NO`
- User: Beginner running plan chahiye stamina ke liye.
- Assistant: Abhi non-stop kitna daud pata hai?
User: Sirf 2-3 minute.
Assistant: Run-walk intervals best hain (1 min jog, 2 min brisk walk × 8). 4 weeks mein easily 20 min steady jog!

### 45. `hg_v3_multi_turn_044`
- Category: `multi_turn` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Group email lengthy ho gaya hai.
- Assistant: Decision pending hai kya?
User: Haan, final date lock karni hai.
Assistant: Top pe **TL;DR** line daal: 'Need confirmation on Tue vs Thu by 5pm.'

### 46. `hg_v3_multi_turn_045`
- Category: `multi_turn` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Kitchen knives safe store karni hain.
- Assistant: Drawer space hai?
User: Chhota drawer hai.
Assistant: Blade guards ya magnetic wall strip use kar — edge bhi sharp rehta hai aur haath bhi safe.

### 47. `hg_v3_multi_turn_046`
- Category: `multi_turn` | Words: `38` | Flags: `devanagari=NO, pii=NO`
- User: Machine learning math overwhelming lag rahi hai.
- Assistant: Goal research paper hai ya building models?
User: Practical models build karna.
Assistant: Linear algebra intuition (vectors/dot products), gradients (chain rule) aur probability basics pe pehle focus kar.

### 48. `hg_v3_multi_turn_047`
- Category: `multi_turn` | Words: `40` | Flags: `devanagari=NO, pii=NO`
- User: Family WhatsApp forward fact-check kaise karoon politely?
- Assistant: Tone respectful rakhna important hai na?
User: Bilkul, argue nahi karna.
Assistant: Soft reply bhej: 'Interesting tha, maine check kiya toh official update thoda alag nikla — link ye raha.'

### 49. `hg_v3_multi_turn_048`
- Category: `multi_turn` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Old smartphone drawer mein pada hai.
- Assistant: Abhi on hota hai?
User: Haan, battery decent hai.
Assistant: Dedicated music player, backup hotspot, webcam, ya offline ebook reader ban sakta hai.

### 50. `hg_v3_multi_turn_049`
- Category: `multi_turn` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Morning breakfast boring lag raha hai daily.
- Assistant: Sweet prefer ya savory?
User: Savory quick.
Assistant: Rotate kar: poha, besan chilla, upma, egg bhurji toast — 15 min max aur boring zero.

### 51. `hg_v3_multi_turn_050`
- Category: `multi_turn` | Words: `42` | Flags: `devanagari=NO, pii=NO`
- User: Public park jog pe stray dogs chase karte hain.
- Assistant: Fast sprint maar dete ho kya?
User: Haan, panic mein bhaagta hoon.
Assistant: Running slow karke calm walk pe switch kar, direct eye contact avoid kar aur route slightly adjust kar.

### 52. `hg_v3_multi_turn_051`
- Category: `multi_turn` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Video call background messy hai.
- Assistant: Time 2 minute bacha hai meeting mein.
User: Haan quick fix bata!
Assistant: Clean plain wall ke saamne rotate kar ya light background blur on kar de.

### 53. `hg_v3_multi_turn_052`
- Category: `multi_turn` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Coding project folder structure messy ho gaya hai.
- Assistant: Language Python hai?
User: Haan.
Assistant: `src/<pkg>/`, `tests/`, `scripts/`, `configs/`, `docs/` standard layout adopt kar.

### 54. `hg_v3_multi_turn_053`
- Category: `multi_turn` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Summer travel pe sunburn avoid karna hai.
- Assistant: Afternoon outdoor zyada hai?
User: Haan, 12-4pm sight-seeing.
Assistant: Broad-spectrum SPF 30+, cap, sunglasses, aur har 2 ghante reapply + shade breaks.

### 55. `hg_v3_multi_turn_054`
- Category: `multi_turn` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Habit tracker streak toot jaaye toh demotivate ho jaata hoon.
- Assistant: Ek simple rule adopt karega?
User: Bata kaunsa?
Assistant: 'Never miss twice' — ek off day life hai; agle din wapas aa jao, guilt zero.

### 56. `hg_v3_multi_turn_055`
- Category: `multi_turn` | Words: `39` | Flags: `devanagari=NO, pii=NO`
- User: Git commit message style clean kaise rakhein?
- Assistant: Short imperative verb use karte ho?
User: Mostly 'update stuff' likh deta hoon.
Assistant: Switch to `'Add input validation to manifest loader'` — git log padhte waqt superpowers feel hoti hain.

### 57. `hg_v3_multi_turn_056`
- Category: `multi_turn` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Cold/flu recovery mein energy low hai.
- Assistant: Fever utar chuka hai?
User: Haan, bas weakness hai.
Assistant: Light warm meals (khichdi/soup), hydration, proper sleep aur 2-3 din heavy workouts skip kar.

### 58. `hg_v3_multi_turn_057`
- Category: `multi_turn` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Phone storage WhatsApp se full ho gaya.
- Assistant: Backup rakha hai kya?
User: Haan, Drive pe.
Assistant: WhatsApp -> Storage and data -> Manage storage mein bade forwarded videos sort karke clear kar.

### 59. `hg_v3_multi_turn_058`
- Category: `multi_turn` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Weekend workshop attend karne ka soch raha hoon.
- Assistant: Paid hai ya free?
User: ₹500 entry fee.
Assistant: Agenda + instructor credibility + hands-on output check kar; agar ek usable skill mile toh totally worth it.

### 60. `hg_v3_multi_turn_059`
- Category: `multi_turn` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Home desk pe cables jungle lag rahe hain.
- Assistant: Power strip floor pe hai?
User: Haan.
Assistant: Desk ke neeche cable tray + Velcro ties laga de — cleaning aur visual calm instantly upgrade.

### 61. `hg_v3_multi_turn_060`
- Category: `multi_turn` | Words: `37` | Flags: `devanagari=NO, pii=NO`
- User: Interview ke baad nervousness replay ho rahi hai.
- Assistant: Koi major blunder hua kya?
User: Bas ek answer slightly messy tha.
Assistant: Normal hai! 3 quick learnings note kar aur ab outcome pe stress chhod de.

### 62. `hg_v3_multi_turn_061`
- Category: `multi_turn` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: New notebook choose karni hai journaling ke liye.
- Assistant: Ruled, dotted ya plain?
User: Koi preference nahi.
Assistant: Dotted subtle flexible hoti hai — writing, checklists aur rough diagrams sab neat lagte hain.

### 63. `hg_v3_multi_turn_062`
- Category: `multi_turn` | Words: `46` | Flags: `devanagari=NO, pii=NO`
- User: Online shopping scam se parent ko kaise protect karein?
- Assistant: Sabse common trap OTP/QR hi hai na?
User: Haan, wahi dar rehta hai.
Assistant: Ek simple golden line yaad dilwa: 'Bank ya delivery wala kabhi OTP, PIN ya money-receive scan nahi maangta.'

### 64. `hg_v3_multi_turn_063`
- Category: `multi_turn` | Words: `39` | Flags: `devanagari=NO, pii=NO`
- User: Python script bohot slow run ho rahi hai loop pe.
- Assistant: Kitne items process ho rahe hain?
User: Almost 1 million.
Assistant: Pehle profile kar (`time.perf_counter`), phir vectorized ops (NumPy) ya set/dict lookup try kar.

### 65. `hg_v3_multi_turn_064`
- Category: `multi_turn` | Words: `37` | Flags: `devanagari=NO, pii=NO`
- User: Evening walk ke baad legs stiff lag rahe hain.
- Assistant: Walking ke baad stretch karte ho?
User: Seedha baith jaata hoon.
Assistant: Bas 3 minute calf aur hamstring static stretch add kar — stiffness dramatically kam hogi.

### 66. `hg_v3_multi_turn_065`
- Category: `multi_turn` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Office commute mein fuel cost badh rahi hai.
- Assistant: Colleague same route pe rehta hai kya?
User: Haan, 2 log nearby hain.
Assistant: Weekly rotating carpool try kar — fuel aur parking cost literally 1/3rd.

### 67. `hg_v3_multi_turn_066`
- Category: `multi_turn` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Study desk lighting aankhon ko harsh lag rahi hai.
- Assistant: Overhead white tube light hai?
User: Haan.
Assistant: Warm-neutral angled desk lamp add kar aur monitor brightness room ke ambient light se match kar.

### 68. `hg_v3_multi_turn_067`
- Category: `multi_turn` | Words: `38` | Flags: `devanagari=NO, pii=NO`
- User: Group trip photo sharing chaos ho raha hai.
- Assistant: Sab WhatsApp pe bhej rahe hain?
User: Haan, quality compress ho gayi.
Assistant: Ek shared Google Photos / Drive album link bana do — original resolution aur ek jagah safe.

### 69. `hg_v3_multi_turn_068`
- Category: `multi_turn` | Words: `40` | Flags: `devanagari=NO, pii=NO`
- User: Beginner guitar practice fingers hurt kar rahe hain.
- Assistant: Kitne din hue start kiye?
User: Sirf 1 week.
Assistant: Normal hai! Calluses 2-3 weeks mein bante hain; daily 15 min short sessions rakh instead of 1 ghanta nonstop.

### 70. `hg_v3_multi_turn_069`
- Category: `multi_turn` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Daily water bottle clean nahi lag rahi smell se.
- Assistant: Narrow neck bottle hai?
User: Haan.
Assistant: Warm water + mild soap + bottle brush (aur occasional baking soda soak), phir cap open karke air dry.

### 71. `hg_v3_multi_turn_070`
- Category: `multi_turn` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: College fest anchor script likhni hai.
- Assistant: Formal academic hai ya lively casual?
User: Lively casual.
Assistant: Crisp welcome, 1 relatable campus joke, smooth speaker intros, aur high-energy transition lines.

### 72. `hg_v3_multi_turn_071`
- Category: `multi_turn` | Words: `37` | Flags: `devanagari=NO, pii=NO`
- User: Late night screen time kam nahi ho raha.
- Assistant: Bed ke paas charging socket hai?
User: Haan, pillow ke paas.
Assistant: Charger room ke opposite corner pe shift kar aur ek physical book nightstand pe rakh.

### 73. `hg_v3_multi_turn_072`
- Category: `multi_turn` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Python `dict` order preserve hota hai kya?
- Assistant: 3.7+ use kar rahe ho?
User: Haan, 3.11.
Assistant: Bilkul! Python 3.7+ mein insertion order guaranteed language specification hai.

### 74. `hg_v3_multi_turn_073`
- Category: `multi_turn` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Kitchen spices jar label nahi hain.
- Assistant: Kitne jars roughly?
User: 12-15 hain.
Assistant: Masking tape + permanent marker se 5 minute mein label kar — cooking time mein guesswork zero.

### 75. `hg_v3_multi_turn_074`
- Category: `multi_turn` | Words: `38` | Flags: `devanagari=NO, pii=NO`
- User: Office feedback meeting mein nervous feel ho raha hai.
- Assistant: First quarterly review hai kya?
User: Haan.
Assistant: Apne key wins, metrics aur 1-2 learning areas note karke ja — calm prepared energy kaafi positive lagti hai.

### 76. `hg_v3_multi_turn_075`
- Category: `multi_turn` | Words: `37` | Flags: `devanagari=NO, pii=NO`
- User: Car windshield inside fog ho rahi hai rain mein.
- Assistant: AC defogger on kiya?
User: Warm air chala di thi.
Assistant: AC + fresh-air intake (recirculation OFF) windshield defog mode pe 2× faster clear karta hai.

### 77. `hg_v3_multi_turn_076`
- Category: `multi_turn` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Project deadline miss hone ka risk dikh raha hai.
- Assistant: Kitna % work done hai?
User: Around 60%.
Assistant: Abhi early flag kar: what's done, blocker, aur realistic revised ETA — surprise delay se 10× better.

### 78. `hg_v3_multi_turn_077`
- Category: `multi_turn` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Shoes rack ke bahar dust zyada jam rahi hai.
- Assistant: Open entryway hai?
User: Haan.
Assistant: Ek sturdy doormat outside + quick 2-min brush wipe routine rakho.

### 79. `hg_v3_multi_turn_079`
- Category: `multi_turn` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Sunday meal prep try karni hai pehli baar.
- Assistant: Kitne weekday lunches target hain?
User: 4 lunches.
Assistant: Cooked rice/quinoa + 1 dal/gravy + chopped salad veggies separate boxes mein rakho — fresh mix daily.

### 80. `hg_v3_multi_turn_080`
- Category: `multi_turn` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Long reading chair uncomfortable hai back ke liye.
- Assistant: Lumbar gap feel ho raha hai?
User: Haan, lower back ache.
Assistant: Ek rolled small towel ya lumbar cushion lower back curve pe support de de.

### 81. `hg_v3_multi_turn_081`
- Category: `multi_turn` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Laptop screen pe fingerprints aur dust.
- Assistant: Glass cleaner spray kar sakte hain kya?
User: No idea, pooch raha tha.
Assistant: Harsh cleaners avoid kar! Lightly damp microfiber cloth (water only) gentle circular wipe.

### 82. `hg_v3_multi_turn_082`
- Category: `multi_turn` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Team demo mein live internet risky lag raha hai.
- Assistant: Offline backup ready hai?
User: Abhi nahi.
Assistant: Ek short screen-recorded backup video zaroor save rakh — live glitch aaye toh smooth save!

### 83. `hg_v3_multi_turn_083`
- Category: `multi_turn` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Chai cold ho jaati hai work karte waqt.
- Assistant: Ceramic open mug hai?
User: Haan.
Assistant: Insulated lid tumbler ya smaller half-cups use kar taaki hamesha garam piyo.

### 84. `hg_v3_multi_turn_084`
- Category: `multi_turn` | Words: `41` | Flags: `devanagari=NO, pii=NO`
- User: Friend se advice li par usne harsh bol diya.
- Assistant: Truthful tha ya bas rude?
User: Truthful, par blunt tone.
Assistant: Message aur tone alag karke dekh — useful insight rakh le aur calmly communicate kar ki softer tone prefer hai.

### 85. `hg_v3_multi_turn_085`
- Category: `multi_turn` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Browser bookmarks 500+ cluttered hain.
- Assistant: Purane search karte ho kabhi?
User: Almost never.
Assistant: Sabko `Archive_2026` folder mein move kar aur sirf top 10 active sites bookmark bar pe rakh.

### 86. `hg_v3_multi_turn_086`
- Category: `multi_turn` | Words: `41` | Flags: `devanagari=NO, pii=NO`
- User: New workout shoes slightly tight feel ho rahe hain.
- Assistant: Toe box pinch kar raha hai?
User: Haan, running ke baad.
Assistant: Feet exercise mein swell hote hain — half-size up exchange kar le, blisters aur nail pain bach jayega.

### 87. `hg_v3_multi_turn_087`
- Category: `multi_turn` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: CSV export mein leading zeros phone/ID se ud gaye.
- Assistant: Excel open karne ke baad?
User: Haan.
Assistant: Text column type explicit select kar import pe (`'00123` ya `dtype=str` pandas mein).

### 88. `hg_v3_multi_turn_088`
- Category: `multi_turn` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Morning rush mein umbrella bhool jaata hoon.
- Assistant: Daily bag fixed hai?
User: Haan, same backpack.
Assistant: Compact foldable umbrella permanently side pocket mein rakh de.

### 89. `hg_v3_multi_turn_089`
- Category: `multi_turn` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Podcast listen karte waqt points bhool jaata hoon.
- Assistant: Hands-free walk pe sunte ho?
User: Haan.
Assistant: Stop karke 1 quick voice note khud ko record kar le — timestamps ke saath solid recall.

### 90. `hg_v3_multi_turn_090`
- Category: `multi_turn` | Words: `38` | Flags: `devanagari=NO, pii=NO`
- User: Git stash pop se conflict aa gaya.
- Assistant: Stash entry save rahi kya?
User: Haan, auto-dropped nahi hui.
Assistant: Conflict resolve karke verify kar; `git stash list` se safe cleanup tabhi kar jab tests green hon.

### 91. `hg_v3_multi_turn_091`
- Category: `multi_turn` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Balcony railing pe rust spots aa rahe hain.
- Assistant: Small surface patches hain?
User: Haan, abhi mild.
Assistant: Wire brush se clean kar, anti-rust primer + outdoor enamel paint coat laga do.

### 92. `hg_v3_multi_turn_092`
- Category: `multi_turn` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Notebook notes aur digital tasks sync nahi hote.
- Assistant: Weekly merge karte ho?
User: Kabhi nahi.
Assistant: Har Friday 10 min analog notes scan karke pending tasks digital calendar mein transfer kar.

### 93. `hg_v3_multi_turn_093`
- Category: `multi_turn` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Exam answer sheet length vs quality?
- Assistant: Time limit tight hoti hai?
User: Haan, 3 hours.
Assistant: Accurate structured bullets + neat diagrams beats 3 pages of fluffy repetition every time.

### 94. `hg_v3_multi_turn_094`
- Category: `multi_turn` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Evening energy crash 5pm pe hota hai.
- Assistant: Lunch heavy carb tha kya?
User: Mostly white rice aur gravy.
Assistant: Protein/salad balance add kar lunch mein aur 5pm pe light walk + water break le.

### 95. `hg_v3_multi_turn_095`
- Category: `multi_turn` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Old laptop donate/sell karna hai safely.
- Assistant: Personal files delete kar di?
User: Sirf recycle bin empty kiya.
Assistant: Factory reset + full disk wipe zaroor kar taaki personal data recoverable na rahe.

### 96. `hg_v3_multi_turn_096`
- Category: `multi_turn` | Words: `38` | Flags: `devanagari=NO, pii=NO`
- User: Coding error traceback 40 lines ka hai.
- Assistant: Kahan se padhna start karte ho?
User: Top se padh raha hoon.
Assistant: **Bottom line** se start kar (actual exception + your own file path), library frames baad mein dekh.

### 97. `hg_v3_multi_turn_097`
- Category: `multi_turn` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Room heater winter mein dry throat deta hai.
- Assistant: Ventilation bilkul band rehta hai?
User: Haan.
Assistant: Thodi window crack open rakh (safety + oxygen) aur ek bowl water room mein rakh humidity balance ke liye.

### 98. `hg_v3_multi_turn_098`
- Category: `multi_turn` | Words: `39` | Flags: `devanagari=NO, pii=NO`
- User: Side project pe 3 weeks se stall hoon.
- Assistant: Scope bahut bada ho gaya kya?
User: Haan, features add hote gaye.
Assistant: MVP shrink kar — sirf 1 working core flow aaj ship kar, baaki v2 backlog mein daal.

### 99. `hg_v3_multi_turn_099`
- Category: `multi_turn` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Kitchen exhaust fan humming loud.
- Assistant: Grease buildup kab clean kiya tha?
User: Almost 1 year pehle.
Assistant: Power off karke warm soapy soak se mesh filter clean kar — airflow better aur noise kam.

### 100. `hg_v3_multi_turn_100`
- Category: `multi_turn` | Words: `37` | Flags: `devanagari=NO, pii=NO`
- User: Daily learning consistency maintain kaise karein?
- Assistant: Har week new topic switch kar dete ho?
User: Thoda haan.
Assistant: Single 30-day theme lock kar aur daily progress 1 line log mein likh — compounding visible hogi.
