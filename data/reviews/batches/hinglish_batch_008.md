# Hinglish Human-Review Batch: hinglish_batch_008

Records in this batch: **50**
Cumulative progress before batch: approved=206 | rejected=0 | needs_revision=43 | pending=750 | total=999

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

### 01. `hg_v3_qa_detailed_050`
- Category: `qa_detailed` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Consistent exercise ke liye morning better hai ya evening?
- Assistant: Jo time slot tu consistently follow kar sake wahi best hai. Consistency timing se zyada important hai.

### 02. `hg_v3_qa_detailed_051`
- Category: `qa_detailed` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Listening skills improve karne ka simple exercise?
- Assistant: Conversation mein bolne ke liye wait mat kar — samajhne ke liye sun, aur reply se pehle 1 second pause le.

### 03. `hg_v3_qa_detailed_052`
- Category: `qa_detailed` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Online privacy basic level pe kaise improve karein?
- Assistant: App permissions audit kar, unused accounts delete kar, 2FA on kar, aur public Wi-Fi pe sensitive banking avoid kar.

### 04. `hg_v3_qa_detailed_053`
- Category: `qa_detailed` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Complex topic ko yaad rakhne ka Feynman technique kya hai?
- Assistant: Concept ko simple language mein explain kar jaise ek beginner ko sikha raha ho. Jahan atak jaaye, wahi gap revise kar.

### 05. `hg_v3_qa_detailed_054`
- Category: `qa_detailed` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Desk clutter ka productivity pe kya asar padta hai?
- Assistant: Visual clutter brain ka passive attention consume karta hai; clean surface se focus start karna kaafi easy ho jaata hai.

### 06. `hg_v3_qa_detailed_055`
- Category: `qa_detailed` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Effective to-do list kitni lambi honi chahiye?
- Assistant: Daily list mein 3 main priorities (MITs) aur max 2-3 small tasks rakho. 25-item list anxiety create karti hai.

### 07. `hg_v3_qa_detailed_056`
- Category: `qa_detailed` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Water bottle plastic vs steel — kaunsa better choice hai?
- Assistant: Food-grade stainless steel durable, odor-free aur easy to clean hota hai; heat mein plastic smell/degrade risk rehta hai.

### 08. `hg_v3_qa_detailed_057`
- Category: `qa_detailed` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Power nap ki ideal length kya hoti hai?
- Assistant: 15 se 25 minute — refreshment mil jaati hai bina deep-sleep grogginess (sleep inertia) ke.

### 09. `hg_v3_qa_detailed_058`
- Category: `qa_detailed` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Reading speed bina quality khoye thoda kaise badhayein?
- Assistant: Finger ya pen se line guide kar taaki eyes baar-baar peeche jump (regression) na karein.

### 10. `hg_v3_qa_detailed_059`
- Category: `qa_detailed` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Good README file mein kya sections hone chahiye?
- Assistant: Project purpose, features, setup/install steps, usage example, test command, limitations, aur license note.

### 11. `hg_v3_qa_detailed_060`
- Category: `qa_detailed` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Brainstorm karte waqt creativity kaise badhayein?
- Assistant: Generating aur judging phases alag rakh. Pehle 10 minute bina critique ke saare ideas likh, baad mein filter kar.

### 12. `hg_v3_qa_detailed_061`
- Category: `qa_detailed` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Public Wi-Fi pe kya avoid karna chahiye?
- Assistant: Banking logins, sensitive file transfers, aur unknown login portals; zaroorat ho toh mobile hotspot use kar.

### 13. `hg_v3_qa_detailed_062`
- Category: `qa_detailed` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Healthy boundary work aur personal life mein kaise set karein?
- Assistant: Clear working hours communicate kar, after-hours notifications mute kar aur urgency ka realistic expectation define kar.

### 14. `hg_v3_qa_detailed_063`
- Category: `qa_detailed` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Daily gratitude practice ka kya effect hota hai?
- Assistant: Negative bias kam hota hai aur small positive details notice karne ki habit develop hoti hai.

### 15. `hg_v3_qa_detailed_064`
- Category: `qa_detailed` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Data backup ke liye 3-2-1 rule kya hai?
- Assistant: 3 copies rakho, 2 alag storage media pe, aur 1 copy off-site/cloud mein taaki hardware failure se loss na ho.

### 16. `hg_v3_qa_detailed_065`
- Category: `qa_detailed` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Learning plateau aaye toh kya karna chahiye?
- Assistant: Difficulty slightly badhao, fresh real-world problem solve karo, ya kisi aur ke code/work ka review karo.

### 17. `hg_v3_qa_detailed_066`
- Category: `qa_detailed` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Healthy snacking options study ke time?
- Assistant: Roasted makhana, nuts, fruits, dahi, ya sprouts — sugary snacks se energy crash jaldi hota hai.

### 18. `hg_v3_qa_detailed_067`
- Category: `qa_detailed` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Long flight ya train ride mein tiredness kam kaise karein?
- Assistant: Hydrated reh, light meals le, har 2 ghante stretch kar aur neck pillow + eye mask carry kar.

### 19. `hg_v3_qa_detailed_068`
- Category: `qa_detailed` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Good presentation slides ka golden rule?
- Assistant: Ek slide mein ek core idea, minimal bullet text, readable font size aur relevant visuals — script mat paste kar.

### 20. `hg_v3_qa_detailed_069`
- Category: `qa_detailed` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Habit tracking app vs paper calendar?
- Assistant: Paper wall chart visible reminder deta hai aur satisfy karta hai; app analytics aur reminders mein handy hai. Jo tu roz dekhe wo best.

### 21. `hg_v3_qa_detailed_070`
- Category: `qa_detailed` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Effective brainstorming meeting kaise chalayein?
- Assistant: Agenda pehle bhejo, participants ko 5 min silent writing do, har kisi ko bolne ka chance do aur end mein owners assign kar.

### 22. `hg_v3_qa_detailed_071`
- Category: `qa_detailed` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Vitamin D deficiency ke common signs kya ho sakte hain?
- Assistant: Tiredness, low mood, body aches ho sakte hain — confirm karne ke liye blood test aur doctor advice zaroori hai.

### 23. `hg_v3_qa_detailed_072`
- Category: `qa_detailed` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: File naming clean rakhne ka simple convention?
- Assistant: YYYY-MM-DD_project_topic_v1 format use kar; 'final_final_v2_new' chaos se bach jaayega.

### 24. `hg_v3_qa_detailed_073`
- Category: `qa_detailed` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Conflict ke waqt voice tone calm kaise rakhein?
- Assistant: Slow down kar, volume neeche rakh, short factual sentences bol aur zaroorat pade toh 10-minute break maang le.

### 25. `hg_v3_qa_detailed_074`
- Category: `qa_detailed` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Simple morning routine jo busy log bhi follow kar sakein?
- Assistant: Paani pee, 2 min stretch, quick sunlight, aur din ke top 2 tasks finalize — bas 10 minute total.

### 26. `hg_v3_qa_detailed_075`
- Category: `qa_detailed` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Screen brightness raat ko kyun kam rakhni chahiye?
- Assistant: Bright blue-rich light eyes strain karti hai aur melatonin release delay karke sleep onset slow kar deti hai.

### 27. `hg_v3_qa_detailed_076`
- Category: `qa_detailed` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Keyboard shortcuts seekhne ka smart tareeka?
- Assistant: Ek week mein sirf 2-3 shortcuts choose kar aur mouse avoid karke unhe reflex bana le.

### 28. `hg_v3_qa_detailed_077`
- Category: `qa_detailed` | Words: `21` | Flags: `devanagari=NO, pii=NO`
- User: Small talk comfortably kaise shuru karein?
- Assistant: Shared context pe simple open question pooch — event, weather, food, ya recent project.

### 29. `hg_v3_qa_detailed_078`
- Category: `qa_detailed` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Mental fog aaye dopahar ko toh kya try karein?
- Assistant: 5 min fresh air walk, cold water splash, hydration check, aur heavy carbs ki jagah balanced lunch.

### 30. `hg_v3_qa_detailed_079`
- Category: `qa_detailed` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Reliable source aur random blog post mein farq kaise karein?
- Assistant: Author credentials, citations, publication date, transparent methodology aur primary source links check kar.

### 31. `hg_v3_qa_detailed_080`
- Category: `qa_detailed` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Daily review raat ko 5 min mein kaise karein?
- Assistant: Teen quick lines likh: aaj kya achha hua, kya pending raha, aur kal ka #1 priority task.

### 32. `hg_v3_qa_detailed_081`
- Category: `qa_detailed` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Phone notifications manage karne ka calm setup?
- Assistant: Sirf calls, calendar aur key messages allow rakh; promotional aur social pings silent batch mode pe daal.

### 33. `hg_v3_qa_detailed_082`
- Category: `qa_detailed` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Negotiation mein sabse strong leverage kya hota hai?
- Assistant: Clear preparation, market facts aur ek solid backup option (BATNA) — isse calmly baat kar pate ho.

### 34. `hg_v3_qa_detailed_083`
- Category: `qa_detailed` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Good team documentation kyun matter karti hai?
- Assistant: Onboarding fast hota hai, repeated questions kam hote hain aur ek bande ke leave pe work nahi rukta.

### 35. `hg_v3_qa_detailed_084`
- Category: `qa_detailed` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Indoor air quality ghar pe naturally kaise improve karein?
- Assistant: Regular cross ventilation, dust-free filters, dampness control aur kitchen exhaust ka proper use.

### 36. `hg_v3_qa_detailed_085`
- Category: `qa_detailed` | Words: `21` | Flags: `devanagari=NO, pii=NO`
- User: First job mein sabse useful habit kya hai?
- Assistant: Clarifying questions jaldi poochna, deadlines communicate karna, aur feedback openly lena.

### 37. `hg_v3_qa_detailed_086`
- Category: `qa_detailed` | Words: `20` | Flags: `devanagari=NO, pii=NO`
- User: Sleep quality kharab karne wali top common galti?
- Assistant: Irregular bedtime, late caffeine, aur bed pe phone scroll karna.

### 38. `hg_v3_qa_detailed_087`
- Category: `qa_detailed` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Quick revision cheat sheet kaise banayein?
- Assistant: Single page pe sirf formulas, edge cases, aur common mistakes likh — poora chapter mat copy kar.

### 39. `hg_v3_qa_detailed_088`
- Category: `qa_detailed` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Stress eating rokne ka gentle tareeka?
- Assistant: Pause karke check kar ki actual hunger hai ya boredom/stress; pehle ek glass water pee aur 5 min wait kar.

### 40. `hg_v3_qa_detailed_089`
- Category: `qa_detailed` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Effective self-reflection question week ke end mein?
- Assistant: 'Is hafte kis activity ne energy di aur kisne drain kiya?' — agle week ka plan iske around tweak kar.

### 41. `hg_v3_qa_detailed_090`
- Category: `qa_detailed` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Cloud storage vs local external drive?
- Assistant: Cloud remote access aur auto-sync deta hai; external drive fast offline bulk backup deta hai. Best combo dono ka use hai.

### 42. `hg_v3_qa_detailed_091`
- Category: `qa_detailed` | Words: `20` | Flags: `devanagari=NO, pii=NO`
- User: Study group productive kaise rakhein?
- Assistant: Max 3-4 log, fixed topic agenda, pehle independent attempt phir group discussion.

### 43. `hg_v3_qa_detailed_092`
- Category: `qa_detailed` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Interview thank-you mail kitni der mein bhejna chahiye?
- Assistant: 24 hours ke andar ek short 3-4 line polite email, discussion ke ek specific point ke reference ke saath.

### 44. `hg_v3_qa_detailed_093`
- Category: `qa_detailed` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Simple rule digital folders organize karne ka?
- Assistant: Active / Archive / Reference buckets bana aur downloads folder week mein ek baar clear kar.

### 45. `hg_v3_qa_detailed_094`
- Category: `qa_detailed` | Words: `22` | Flags: `devanagari=NO, pii=NO`
- User: Good mentor kaise pehchanein?
- Assistant: Jo sirf tareef nahi, honest actionable feedback de, questions encourage kare aur practical examples share kare.

### 46. `hg_v3_qa_detailed_095`
- Category: `qa_detailed` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Fatigue kam karne ke liye breakfast mein kya focus karein?
- Assistant: Protein + fiber + complex carbs combo (e.g., eggs/poha/oats + fruit) taaki sugar spike aur crash na ho.

### 47. `hg_v3_qa_detailed_096`
- Category: `qa_detailed` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Work priority confuse ho toh kaunsa matrix help karta hai?
- Assistant: Eisenhower matrix: Urgent vs Important — pehle important-urgent kar, important-non-urgent ko schedule kar.

### 48. `hg_v3_qa_detailed_097`
- Category: `qa_detailed` | Words: `22` | Flags: `devanagari=NO, pii=NO`
- User: Important docs safely organize karne ka best way?
- Assistant: Encrypted digital scan folder + labelled physical binder; backup secure location pe rakho.

### 49. `hg_v3_qa_detailed_098`
- Category: `qa_detailed` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Long-term motivation down ho jaaye toh kya yaad rakhein?
- Assistant: Motivation aati-jaati rehti hai; small repeatable systems aur supportive routine progress chalu rakhte hain.

### 50. `hg_v3_qa_detailed_099`
- Category: `qa_detailed` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Phone battery fast drain hone pe sabse pehle kya check karein?
- Assistant: Settings -> Battery usage mein background hogging apps, high screen brightness aur poor signal search check kar.
