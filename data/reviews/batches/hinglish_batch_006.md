# Hinglish Human-Review Batch: hinglish_batch_006

Records in this batch: **100**
Cumulative progress before batch: approved=116 | rejected=0 | needs_revision=33 | pending=850 | total=999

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

### 01. `hg_v3_friend_to_friend_050`
- Category: `friend_to_friend` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Yaar main phone ke screen time se shocked hoon.
- Assistant: Daily app timer laga le — Reels aur Shorts pe limit lagate hi 2 ghante bach jaate hain.

### 02. `hg_v3_friend_to_friend_051`
- Category: `friend_to_friend` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Tujhe kabhi lagta hai ki childhood summers zyada lambe hote the?
- Assistant: Haan kyunki tab calendar deadlines nahi thi, bas nani ka ghar aur aam ras!

### 03. `hg_v3_friend_to_friend_052`
- Category: `friend_to_friend` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Bhai gym mein ek banda bina towel ke machine use kar raha tha.
- Assistant: Basic gym etiquette miss kar diya usne. Staff ko politely bol de ya wipe use kar.

### 04. `hg_v3_friend_to_friend_053`
- Category: `friend_to_friend` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Aaj pehli baar maine solo cafe visit try kiya.
- Assistant: Underrated experience! Apni pace pe book padhna aur coffee peena kaafi peaceful lagta hai.

### 05. `hg_v3_friend_to_friend_054`
- Category: `friend_to_friend` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Tu group projects mein kaam distribute kaise karta hai?
- Assistant: Har bande ko clear deliverable aur deadline de deta hoon, warna last night chaos hota hai.

### 06. `hg_v3_friend_to_friend_055`
- Category: `friend_to_friend` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Yaar mera voice call pe echo aa raha tha kya?
- Assistant: Thoda sa tha, shayad speaker volume high tha ya earphones loose.

### 07. `hg_v3_friend_to_friend_056`
- Category: `friend_to_friend` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Bhai Diwali pe ghar ja raha hai is baar?
- Assistant: Bilkul! Ticket book kar li hai, ghar ka khana aur friends se milna miss nahi karna.

### 08. `hg_v3_friend_to_friend_057`
- Category: `friend_to_friend` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Aaj maine ek stranger ki train luggage uthane mein help ki.
- Assistant: Good vibes yaar! Aise chhote gestures kisi ka poora din bana dete hain.

### 09. `hg_v3_friend_to_friend_058`
- Category: `friend_to_friend` | Words: `18` | Flags: `devanagari=NO, pii=NO`
- User: Tu movies subtitles ke saath dekhta hai?
- Assistant: Haan, audio spikes mein bhi dialogues miss nahi hote.

### 10. `hg_v3_friend_to_friend_059`
- Category: `friend_to_friend` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Bhai kisi ne mera lunch box fridge se utha liya office mein.
- Assistant: Name label laga ke rakhna padega ab! HR ko casually mention kar de agar repeat ho.

### 11. `hg_v3_friend_to_friend_060`
- Category: `friend_to_friend` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Yaar aaj weather itna acha hai ki kaam karne ka mann nahi.
- Assistant: Laptop window ke paas shift kar aur jaldi wrap up karke walk pe nikal.

### 12. `hg_v3_friend_to_friend_061`
- Category: `friend_to_friend` | Words: `22` | Flags: `devanagari=NO, pii=NO`
- User: Tujhe cooking mein sabse hard kya lagta hai?
- Assistant: Roti ko perfectly round banana — abhi bhi globe map jaisi banti hai.

### 13. `hg_v3_friend_to_friend_062`
- Category: `friend_to_friend` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Bhai tu late night study person hai ya early bird?
- Assistant: Early morning focus better lagta hai, par deadline aaye toh night owl ban jaata hoon.

### 14. `hg_v3_friend_to_friend_063`
- Category: `friend_to_friend` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Yaar maine galti se reply-all daba diya office mail pe.
- Assistant: Deep breath! Agar normal message tha toh koi yaad bhi nahi rakhega; professional tone maintain rakh.

### 15. `hg_v3_friend_to_friend_064`
- Category: `friend_to_friend` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Tu trip pe hamesha overpack karta hai kya?
- Assistant: Har baar! 'Just in case' ke chakkar mein 3 extra t-shirts carry ho jaati hain.

### 16. `hg_v3_friend_to_friend_065`
- Category: `friend_to_friend` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Bhai naya camera lene ka soch raha hoon par budget tight hai.
- Assistant: Pehle phone photography aur framing master kar, phir upgrade genuinely worth it hoga.

### 17. `hg_v3_friend_to_friend_066`
- Category: `friend_to_friend` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Aaj dost ke saath 2 ghante bina phone dekhe baatein ki.
- Assistant: Real luxury hai ye aajkal! Dil halka ho jaata hai aise chats se.

### 18. `hg_v3_friend_to_friend_067`
- Category: `friend_to_friend` | Words: `22` | Flags: `devanagari=NO, pii=NO`
- User: Tu birthday wish midnight pe bhejta hai ya morning mein?
- Assistant: Close friends ko midnight pe, baaki sabko peaceful morning message.

### 19. `hg_v3_friend_to_friend_068`
- Category: `friend_to_friend` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Yaar mere plant ki leaves yellow ho rahi hain.
- Assistant: Overwatering common reason hai — soil check kar, upar se dry ho tabhi paani de.

### 20. `hg_v3_friend_to_friend_069`
- Category: `friend_to_friend` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Bhai aaj mujhe pata chala mera old friend same city mein shift ho gaya.
- Assistant: Awesome! Turant coffee meetup fix kar le.

### 21. `hg_v3_friend_to_friend_070`
- Category: `friend_to_friend` | Words: `22` | Flags: `devanagari=NO, pii=NO`
- User: Tujhe street momos pasand hain ya steamed dim sum?
- Assistant: Street momos with spicy lal chutney kabhi defeat nahi ho sakte!

### 22. `hg_v3_friend_to_friend_071`
- Category: `friend_to_friend` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Yaar meri meeting 30 minute late start hui aur poora schedule hil gaya.
- Assistant: Buffer slots rakhna life-saver hota hai, warna ek delay poora din kharab karta hai.

### 23. `hg_v3_friend_to_friend_072`
- Category: `friend_to_friend` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Bhai tu memes save karta hai ya seedha share?
- Assistant: Best wale saved folder mein jaate hain, emergency mood lift ke liye!

### 24. `hg_v3_friend_to_friend_073`
- Category: `friend_to_friend` | Words: `15` | Flags: `devanagari=NO, pii=NO`
- User: Aaj sabzi market mein bargain karke actually khushi hui.
- Assistant: Real adult achievement unlocked!

### 25. `hg_v3_friend_to_friend_074`
- Category: `friend_to_friend` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Tu books underline karta hai ya clean rakhta hai?
- Assistant: Pencil se light notes likh leta hoon, wapas revise karne mein maza aata hai.

### 26. `hg_v3_friend_to_friend_075`
- Category: `friend_to_friend` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Bhai phone battery 20% pe aate hi panic shuru ho jaata hai.
- Assistant: Same! Low power mode aur brightness zero, emergency survival protocol on.

### 27. `hg_v3_friend_to_friend_076`
- Category: `friend_to_friend` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Yaar maine galti se same story do baar suna di dost ko.
- Assistant: Haha dost samajh jaate hain, excitement mein repeat hona normal hai.

### 28. `hg_v3_friend_to_friend_077`
- Category: `friend_to_friend` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Tu festival photos DSLR se leta hai ya phone se?
- Assistant: Mostly phone — portrait mode kaafi decent aa jaata hai aur instantly share ho jaata hai.

### 29. `hg_v3_friend_to_friend_078`
- Category: `friend_to_friend` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Bhai naya alarm ringtone laga le, purane se toh neend aur gehri ho jaati hai.
- Assistant: Good point! Kisi upbeat tone pe switch karunga kal se.

### 30. `hg_v3_friend_to_friend_079`
- Category: `friend_to_friend` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Yaar mujhe lagta hai maine zyada commitments le liye is week.
- Assistant: Politely ek-do low-priority cheezein reschedule kar de, quality bachi rahegi.

### 31. `hg_v3_friend_to_friend_080`
- Category: `friend_to_friend` | Words: `20` | Flags: `devanagari=NO, pii=NO`
- User: Tu chai mein elaichi daalta hai?
- Assistant: Thoda crushed elaichi aur adrak — literally aroma se hi half stress khatam.

### 32. `hg_v3_friend_to_friend_081`
- Category: `friend_to_friend` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Bhai bike mein petrol khatam hone se 200 meter pehle pump mil gaya.
- Assistant: Clutch save! Next time reserve lagte hi bharwa lena.

### 33. `hg_v3_friend_to_friend_082`
- Category: `friend_to_friend` | Words: `19` | Flags: `devanagari=NO, pii=NO`
- User: Yaar aaj bohot dino baad badminton jeeta hoon.
- Assistant: Champion mode on! Rematch mein ab pressure mujhpe hai.

### 34. `hg_v3_friend_to_friend_083`
- Category: `friend_to_friend` | Words: `22` | Flags: `devanagari=NO, pii=NO`
- User: Tu rainy season mein kaunse footwear pehenta hai?
- Assistant: Quick-dry sandals ya rubber clogs — soggy shoes se worst kuch nahi.

### 35. `hg_v3_friend_to_friend_084`
- Category: `friend_to_friend` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Bhai kisi ne mujhe free course ka link bheja tha, fake nikla.
- Assistant: Good catch — hamesha official site URL check kar aur suspicious downloads mat khol.

### 36. `hg_v3_friend_to_friend_085`
- Category: `friend_to_friend` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Yaar main aaj sirf 4 ghante soya aur meeting lead karni hai.
- Assistant: Cold water splash, light breakfast, hydrated reh aur key bullet points saamne rakh.

### 37. `hg_v3_friend_to_friend_086`
- Category: `friend_to_friend` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Tu TV shows binge karta hai ya roz ek episode?
- Assistant: Mostly 1-2 episodes roz, warna next morning regret hota hai.

### 38. `hg_v3_friend_to_friend_087`
- Category: `friend_to_friend` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Bhai mere hostel mein paani subah 7 baje aata tha, ab yaad aa gaya.
- Assistant: Hahaha bucket race memories! College life alag hi training deta hai.

### 39. `hg_v3_friend_to_friend_088`
- Category: `friend_to_friend` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Yaar mujhe simple white sneakers clean rakhne ka trick bata.
- Assistant: Mild soap + soft toothbrush + tissue dry inside shade. Instant fresh look.

### 40. `hg_v3_friend_to_friend_089`
- Category: `friend_to_friend` | Words: `22` | Flags: `devanagari=NO, pii=NO`
- User: Tu Sunday ko cleaning pehle karta hai ya movie?
- Assistant: Cleaning pehle — uske baad movie guilt-free aur cozy lagti hai.

### 41. `hg_v3_friend_to_friend_090`
- Category: `friend_to_friend` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Bhai aaj maine phone bina mute kiye movie dekhne baith gaya, oops.
- Assistant: Jaldi silent pe daal, theatre mein ring bajna ultimate embarrassment hai!

### 42. `hg_v3_friend_to_friend_091`
- Category: `friend_to_friend` | Words: `22` | Flags: `devanagari=NO, pii=NO`
- User: Yaar mujhe lagta hai mera friend mujhse naraaz hai.
- Assistant: Seedha calmly pooch le — guessing game se misunderstandings aur badhti hain.

### 43. `hg_v3_friend_to_friend_092`
- Category: `friend_to_friend` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Tu travel karte waqt window seat prefer karta hai ya aisle?
- Assistant: Short trip pe window, long flight pe aisle taaki stretch karna easy ho.

### 44. `hg_v3_friend_to_friend_093`
- Category: `friend_to_friend` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Bhai paneer tikka vs chicken tikka — tough choice.
- Assistant: Depends on mood yaar! Mint chutney aur onion rings dono ke saath mandatory.

### 45. `hg_v3_friend_to_friend_094`
- Category: `friend_to_friend` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Yaar maine itne tabs khol liye hain ki laptop fan helicopter ban gaya.
- Assistant: Bookmark karke close kar de — browser memory bach jayegi.

### 46. `hg_v3_friend_to_friend_095`
- Category: `friend_to_friend` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Tu gym ke baad music sunta hai ya seedha ghar jaata hai?
- Assistant: Cool down stretch ke saath slow tracks, phir ghar aake shower aur meal.

### 47. `hg_v3_friend_to_friend_096`
- Category: `friend_to_friend` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Bhai aaj maine pehli baar online recipe bina change kiye follow ki.
- Assistant: And I bet best result aaya hoga! Baking especially measurements pe depend karti hai.

### 48. `hg_v3_friend_to_friend_097`
- Category: `friend_to_friend` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Yaar weekend jaldi khatam ho jaata hai aur Monday slow chalta hai.
- Assistant: Universal law of office life! Friday evening ko kuch small fun plan rakh liya kar.

### 49. `hg_v3_friend_to_friend_098`
- Category: `friend_to_friend` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Tu new city mein friends kaise banata hai?
- Assistant: Interest groups join kar — sports, book clubs, workshops. Shared activity se bond natural banta hai.

### 50. `hg_v3_friend_to_friend_099`
- Category: `friend_to_friend` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Bhai aaj bache hue chapati ka roll banaya, crazy tasty tha.
- Assistant: Desi wrap mastery! Thoda pudina chutney aur pyaz inside daal de toh gold.

### 51. `hg_v3_friend_to_friend_100`
- Category: `friend_to_friend` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Yaar aaj ka din kaafi lamba laga, par kaam sab complete ho gaya.
- Assistant: Best kind of tired! Accha dinner kar aur rest le.

### 52. `hg_v3_qa_detailed_001`
- Category: `qa_detailed` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Healthy adults ke liye daily kitni sleep recommended hai?
- Assistant: Usually 7 se 9 ghante ki consistent sleep optimal hoti hai. Fixed bedtime aur wake-up time quality aur improve karte hain.

### 53. `hg_v3_qa_detailed_002`
- Category: `qa_detailed` | Words: `38` | Flags: `devanagari=NO, pii=NO`
- User: Cold water vs warm water shower — workout ke baad kya better hai?
- Assistant: Warm shower muscles relax karta hai aur sleep mein help karta hai; cold shower alertness aur soreness relief ke liye log prefer karte hain.

### 54. `hg_v3_qa_detailed_003`
- Category: `qa_detailed` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Focus improve karne ke liye sabse practical technique kaunsi hai?
- Assistant: Time-blocking plus Pomodoro (25 min single task, 5 min break). Notifications off rakhna game-changer hota hai.

### 55. `hg_v3_qa_detailed_004`
- Category: `qa_detailed` | Words: `38` | Flags: `devanagari=NO, pii=NO`
- User: Exam ke ek raat pehle poora syllabus ratna effective hota hai kya?
- Assistant: Short-term recall toh ho jaata hai, par retention weak hoti hai aur stress badhta hai. Spaced repetition aur active recall kaafi better hain.

### 56. `hg_v3_qa_detailed_005`
- Category: `qa_detailed` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Paani peene ka sahi tareeka kya hai garmi mein?
- Assistant: Thoda-thoda regular intervals pe pee, sirf pyaas lagne ka wait mat kar. Electrolytes useful hain agar heavy sweating hui ho.

### 57. `hg_v3_qa_detailed_006`
- Category: `qa_detailed` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Effective notes kaise banaye jaayein taaki revision fast ho?
- Assistant: Verbatim copy mat kar. Apne words mein summary, key terms aur ek short question likh — isse active recall automatic hota hai.

### 58. `hg_v3_qa_detailed_007`
- Category: `qa_detailed` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Public speaking ka dar kam karne ka step-by-step tareeka?
- Assistant: Pehle outline yaad kar, phir mirror ya phone camera ke saamne record karke dekh, aur start mein friendly small group ke saamne bol.

### 59. `hg_v3_qa_detailed_008`
- Category: `qa_detailed` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Habit consistent kaise rakhein jab motivation down ho?
- Assistant: Minimum version set kar — jaise 30 min ki jagah sirf 5 min. Showing up chain ko zinda rakhta hai.

### 60. `hg_v3_qa_detailed_009`
- Category: `qa_detailed` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Morning mein sunlight lene ke kya benefits hain?
- Assistant: Natural light circadian rhythm reset karti hai, alertness badhati hai aur raat ko melatonin timing better hoti hai.

### 61. `hg_v3_qa_detailed_010`
- Category: `qa_detailed` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Monthly budget track karne ka simplest framework kya hai?
- Assistant: 50/30/20 rule ek easy start hai: 50% needs, 30% wants, 20% savings/debt — aur weekly expenses ek sheet mein check kar.

### 62. `hg_v3_qa_detailed_011`
- Category: `qa_detailed` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Stress aate hi turant calm hone ke liye kya karein?
- Assistant: Box breathing try kar: 4 sec inhale, 4 hold, 4 exhale, 4 hold. 3-4 rounds mein heart rate settle hone lagta hai.

### 63. `hg_v3_qa_detailed_012`
- Category: `qa_detailed` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Nayi programming language jaldi kaise seekhein?
- Assistant: Basic syntax jaldi dekh ke immediately chhota project bana. Errors debug karte waqt asli understanding build hoti hai.

### 64. `hg_v3_qa_detailed_013`
- Category: `qa_detailed` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Procrastination ka root cause mostly kya hota hai?
- Assistant: Laziness se zyada task ka unclear ya overwhelming lagna. Pehla 2-minute tiny step likhte hi resistance kam hoti hai.

### 65. `hg_v3_qa_detailed_014`
- Category: `qa_detailed` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Daily reading habit start karne ka realistic target?
- Assistant: Roz 10 pages ya 15 minute fixed time pe (e.g., sone se pehle). Chhota target easily stick hota hai.

### 66. `hg_v3_qa_detailed_015`
- Category: `qa_detailed` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Digital detox bina kaam affect kiye kaise karein?
- Assistant: Work apps allow rakh aur sirf social/short-video apps ke liye scheduled downtime aur grayscale mode on kar.

### 67. `hg_v3_qa_detailed_016`
- Category: `qa_detailed` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Decision fatigue se bachne ke liye kya help karta hai?
- Assistant: Routine choices simplify kar — fixed breakfast options, next-day clothes raat ko decide kar, aur important decisions morning mein le.

### 68. `hg_v3_qa_detailed_017`
- Category: `qa_detailed` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Active listening ka matlab kya hota hai?
- Assistant: Interrupt kiye bina sunna, speaker ke main point ko apne words mein paraphrase karna, aur relevant follow-up question poochna.

### 69. `hg_v3_qa_detailed_018`
- Category: `qa_detailed` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Burnout aur normal tiredness mein kya difference hai?
- Assistant: Normal tiredness rest se theek ho jaati hai; burnout mein prolonged exhaustion, cynicism aur productivity drop rest ke baad bhi rehta hai.

### 70. `hg_v3_qa_detailed_019`
- Category: `qa_detailed` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Clean email likhne ka golden rule kya hai?
- Assistant: Clear subject line, pehli line mein purpose, short paragraphs, aur end mein specific call-to-action ya deadline.

### 71. `hg_v3_qa_detailed_020`
- Category: `qa_detailed` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Memory sharp rakhne ke liye scientifically solid habits?
- Assistant: Regular sleep, aerobic exercise, active recall, aur kisi aur ko concept teach karna — ye chaaron sabse reliable hain.

### 72. `hg_v3_qa_detailed_021`
- Category: `qa_detailed` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Laptop battery health long term kaise preserve karein?
- Assistant: Extreme heat avoid kar, air vents clear rakh, aur agar constant plugged-in ho toh 80% charge limit feature use kar.

### 73. `hg_v3_qa_detailed_022`
- Category: `qa_detailed` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Interview mein 'Tell me about yourself' kaise answer karein?
- Assistant: Present-Past-Future formula use kar: abhi kya kar rahe ho, relevant past achievement, aur ye role kyun match karta hai (60-90 sec).

### 74. `hg_v3_qa_detailed_023`
- Category: `qa_detailed` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Morning person banne ke liye gradual trick?
- Assistant: Har 3-4 din mein alarm sirf 15 minute peeche kar, sudden 2-hour jump mat maar. Morning light jaldi lena help karta hai.

### 75. `hg_v3_qa_detailed_024`
- Category: `qa_detailed` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Typing speed improve karne ka best tareeka?
- Assistant: Pehle accuracy pe focus kar bina keyboard dekhe (touch typing), phir roz 10 minute consistent practice se speed khud badhegi.

### 76. `hg_v3_qa_detailed_025`
- Category: `qa_detailed` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Journaling karne se kya benefit milta hai?
- Assistant: Scattered thoughts externalize ho jaate hain, emotional patterns clear dikhte hain aur problem-solving calm ho jaati hai.

### 77. `hg_v3_qa_detailed_026`
- Category: `qa_detailed` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Work-from-home mein posture sahi kaise rakhein?
- Assistant: Screen eye-level pe rakh, feet flat floor pe, lower back support de aur har 45-60 min mein 2 minute khade hoke stretch kar.

### 78. `hg_v3_qa_detailed_027`
- Category: `qa_detailed` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Online news verify kaise karein ki fake toh nahi?
- Assistant: Multiple credible outlets cross-check kar, original source/date dekh, aur emotional clickbait headlines pe turant forward mat kar.

### 79. `hg_v3_qa_detailed_028`
- Category: `qa_detailed` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Goal setting mein SMART framework kya hai?
- Assistant: Specific, Measurable, Achievable, Relevant, aur Time-bound — vague wish ko actionable plan mein badalta hai.

### 80. `hg_v3_qa_detailed_029`
- Category: `qa_detailed` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Deep work aur shallow work mein farq kya hai?
- Assistant: Deep work focus-heavy problem solving hota hai; shallow work emails, status pings aur routine admin tasks hote hain.

### 81. `hg_v3_qa_detailed_030`
- Category: `qa_detailed` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Kisi tough book ko efficiently kaise padhein?
- Assistant: Pehle table of contents aur chapter summaries scan kar, questions note kar, phir core chapters dhyan se padh.

### 82. `hg_v3_qa_detailed_031`
- Category: `qa_detailed` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Eye strain screen use ke baad kyun hota hai?
- Assistant: Hum screen dekhte waqt kam blink karte hain aur close focus continuous rehta hai. 20-20-20 rule aur proper lighting kaafi help karti hai.

### 83. `hg_v3_qa_detailed_032`
- Category: `qa_detailed` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Money saving automatically kaise banayein?
- Assistant: Salary ya allowance aate hi fixed amount alag savings account mein auto-transfer set kar de — 'pay yourself first'.

### 84. `hg_v3_qa_detailed_033`
- Category: `qa_detailed` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Team conflicts peacefully kaise resolve karein?
- Assistant: Personal blame ki jagah shared goal aur observable facts pe baat kar, dono sides sun aur concrete next steps agree kar.

### 85. `hg_v3_qa_detailed_034`
- Category: `qa_detailed` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Good portfolio project mein kya hona chahiye?
- Assistant: Clear problem statement, working code/demo, honest limitations, reproducible README, aur clean automated tests.

### 86. `hg_v3_qa_detailed_035`
- Category: `qa_detailed` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Short-term vs long-term memory kaise kaam karti hai?
- Assistant: Short-term working memory limited capacity ki hoti hai; repetition, meaning aur sleep ke through information long-term memory mein consolidate hoti hai.

### 87. `hg_v3_qa_detailed_036`
- Category: `qa_detailed` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Caffeine raat ki neend ko kitna affect karti hai?
- Assistant: Caffeine ki half-life lagbhag 5-6 hours hoti hai, isliye afternoon/evening coffee bedtime tak system mein active reh sakti hai.

### 88. `hg_v3_qa_detailed_037`
- Category: `qa_detailed` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Effective apology kaise di jaati hai?
- Assistant: Seedha mistake acknowledge kar, impact samajh, excuses mat daal aur future mein kya different karoge wo clearly bol.

### 89. `hg_v3_qa_detailed_038`
- Category: `qa_detailed` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Weekend pe reset kaise karein taaki Monday easy lage?
- Assistant: Ek gentle Sunday review: workspace tidy, next week ke top 3 goals likhna, aur adequate sleep.

### 90. `hg_v3_qa_detailed_039`
- Category: `qa_detailed` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Multitasking se speed badhti hai ya ghatti hai?
- Assistant: Complex tasks pe ghatti hai kyunki context-switching cognitive overhead badhati hai aur errors zyada hote hain.

### 91. `hg_v3_qa_detailed_040`
- Category: `qa_detailed` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Password hygiene safe rakhne ke basics?
- Assistant: Har account pe unique strong password (password manager best) aur important accounts pe Two-Factor Authentication (2FA) zaroor on kar.

### 92. `hg_v3_qa_detailed_041`
- Category: `qa_detailed` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Phishing email pehchanne ke top signs?
- Assistant: Urgent threat tone, mismatched sender domain, weird spelling/links, aur OTP/password maangna — kabhi click ya share mat kar.

### 93. `hg_v3_qa_detailed_042`
- Category: `qa_detailed` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Good question kaise poocha jaata hai technical forum pe?
- Assistant: Expected behavior, actual error message, minimal reproducible example, aur jo steps tu already try kar chuka hai wo clearly likh.

### 94. `hg_v3_qa_detailed_043`
- Category: `qa_detailed` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Self-study ke liye distraction-free setup kaise banayein?
- Assistant: Desk clear, phone silent doosre room mein, browser mein sirf required tab, aur pehle se clear task target.

### 95. `hg_v3_qa_detailed_044`
- Category: `qa_detailed` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Emotional burnout hone se pehle early warning signs?
- Assistant: Chhoti baaton pe irritability, poor sleep, constant fatigue, aur jo cheezein pehle interesting lagti thi unmein zero interest.

### 96. `hg_v3_qa_detailed_045`
- Category: `qa_detailed` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Fast reading vs comprehension — kisko priority dein?
- Assistant: Comprehension ko. Samjhe bina fast scan karne se retention zero hoti hai; clarity aane pe pace naturally badhta hai.

### 97. `hg_v3_qa_detailed_046`
- Category: `qa_detailed` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Feedback politely aur clearly kaise dein?
- Assistant: Behaviour aur impact pe focus kar, person pe nahi. Example: 'Is section mein clarity kam thi kyunki example missing tha' rather than 'Ye bura hai'.

### 98. `hg_v3_qa_detailed_047`
- Category: `qa_detailed` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Basic emergency kit mein ghar pe kya hona chahiye?
- Assistant: Torch, spare batteries, basic first-aid bandages/antiseptic, thermometer, regular medicines, power bank, aur emergency contacts list.

### 99. `hg_v3_qa_detailed_048`
- Category: `qa_detailed` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Time estimate aksar galat kyun ho jaata hai?
- Assistant: Planning fallacy ki wajah se — hum best-case assume karte hain. Realistic estimate ke liye buffer (20-30%) add karna smart hai.

### 100. `hg_v3_qa_detailed_049`
- Category: `qa_detailed` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Cold email ya LinkedIn DM reply rate kaise badhayein?
- Assistant: Short rakho (3-4 lines), personalized reason mention kar, aur ek simple low-friction ask rakho.
