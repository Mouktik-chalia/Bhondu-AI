# Hinglish Human-Review Batch: hinglish_batch_007

Records in this batch: **200**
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

### 51. `hg_v3_qa_detailed_100`
- Category: `qa_detailed` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Ek naya healthy habit successfully stick karne ki timeline?
- Assistant: Har insaan aur habit ke hisaab se alag hoti hai — fixed 21-day myth se better hai ki tiny daily cue-action routine rakho.

### 52. `hg_v3_explanations_teaching_001`
- Category: `explanations_teaching` | Words: `41` | Flags: `devanagari=NO, pii=NO`
- User: Gravity simple words mein kaise kaam karti hai?
- Assistant: Har mass wala object doosre object ko apni taraf kheenchta hai. Earth bohot heavy hai isliye hum aur saari cheezein neeche tikti hain aur planets Sun ke around orbit karte hain.

### 53. `hg_v3_explanations_teaching_002`
- Category: `explanations_teaching` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Photosynthesis ek school student ko kaise samjhaoge?
- Assistant: Plants apne kitchen mein — yani leaves mein — sunlight, paani aur CO2 mila ke glucose (khana) banate hain aur byproduct ke roop mein oxygen chhodte hain.

### 54. `hg_v3_explanations_teaching_003`
- Category: `explanations_teaching` | Words: `38` | Flags: `devanagari=NO, pii=NO`
- User: Inflation matlab cheezein mehangi kyun hoti hain?
- Assistant: Jab supply kam ho ya demand/money circulation badh jaaye, toh ek hi item ke liye zyada paise dene padte hain — isse paise ki purchasing power kam hoti hai.

### 55. `hg_v3_explanations_teaching_004`
- Category: `explanations_teaching` | Words: `37` | Flags: `devanagari=NO, pii=NO`
- User: Compound interest ko snowball kyun bolte hain?
- Assistant: Kyunki pehle saal ka interest principal mein jud jaata hai, aur agle saal uss total pe interest milta hai. Time ke saath growth curve steep ho jaata hai.

### 56. `hg_v3_explanations_teaching_005`
- Category: `explanations_teaching` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Clouds baarish kaise karte hain?
- Assistant: Vapour upar jaake thanda hota hai aur tiny water droplets banata hai. Jab droplets collide karke heavy ho jaate hain, toh gravity unhe rain ki tarah neeche laati hai.

### 57. `hg_v3_explanations_teaching_006`
- Category: `explanations_teaching` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Electricity wire ke andar actually kya flow hota hai?
- Assistant: Copper wire ke andar free electrons voltage push milne par flow karte hain. Isi energy transfer se bulb glow karta hai aur fan ghoomta hai.

### 58. `hg_v3_explanations_teaching_007`
- Category: `explanations_teaching` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Sound vacuum mein travel kyun nahi kar sakti?
- Assistant: Kyunki sound ek mechanical wave hai jisko aage badhne ke liye medium (air, water ya solid particles) chahiye; space ke vacuum mein particles nahi hote.

### 59. `hg_v3_explanations_teaching_008`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Friction good hai ya bad?
- Assistant: Dono! Walking aur car brakes friction ki wajah se possible hain, par machines mein extra friction heat aur wear-and-tear create karta hai.

### 60. `hg_v3_explanations_teaching_009`
- Category: `explanations_teaching` | Words: `38` | Flags: `devanagari=NO, pii=NO`
- User: Solar eclipse aur lunar eclipse mein difference kya hai?
- Assistant: Solar eclipse mein Moon Sun aur Earth ke beech aa jaata hai; lunar eclipse mein Earth Sun aur Moon ke beech aake Moon pe shadow daalti hai.

### 61. `hg_v3_explanations_teaching_010`
- Category: `explanations_teaching` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Vaccination body ko protect kaise karti hai?
- Assistant: Vaccine immune system ko safe weak/inactive preview dikhati hai taaki body memory cells bana le aur asli pathogen aaye toh turant fight kar sake.

### 62. `hg_v3_explanations_teaching_011`
- Category: `explanations_teaching` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Osmosis kya hota hai easy example se bata.
- Assistant: Jab water semi-permeable membrane ke through low solute concentration se high solute concentration ki taraf move kare — jaise kishmish paani mein phool jaati hai.

### 63. `hg_v3_explanations_teaching_012`
- Category: `explanations_teaching` | Words: `38` | Flags: `devanagari=NO, pii=NO`
- User: Supply and demand price ko kaise affect karta hai?
- Assistant: Agar demand high ho aur supply limited ho toh price upar jaata hai (e.g., peak mango season start). Supply badhne pe price cool down hota hai.

### 64. `hg_v3_explanations_teaching_013`
- Category: `explanations_teaching` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Greenhouse effect naturally achha hai kya?
- Assistant: Haan, natural greenhouse effect Earth ko warm aur livable rakhta hai. Problem excessive greenhouse gases se extra heat trap hone mein hai.

### 65. `hg_v3_explanations_teaching_014`
- Category: `explanations_teaching` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Plate tectonics earthquakes kaise laate hain?
- Assistant: Earth ki outer crust giant moving plates se bani hai. Jahan plates collide ya slip karti hain, wahan pressure release hoke earthquakes aate hain.

### 66. `hg_v3_explanations_teaching_015`
- Category: `explanations_teaching` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Magnetism mein North-South poles kaise behave karte hain?
- Assistant: Like poles (N-N ya S-S) ek doosre ko repel karte hain, aur opposite poles (N-S) attract karte hain.

### 67. `hg_v3_explanations_teaching_016`
- Category: `explanations_teaching` | Words: `41` | Flags: `devanagari=NO, pii=NO`
- User: Seasons Earth ke Sun se distance ki wajah se hote hain kya?
- Assistant: Nahi, common myth hai! Seasons Earth ke axis ke 23.5-degree tilt ki wajah se hote hain, jo alag months mein sunlight angle change karta hai.

### 68. `hg_v3_explanations_teaching_017`
- Category: `explanations_teaching` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Rainbow mein 7 colors kyun dikhte hain?
- Assistant: Sunlight white lagti hai par alag wavelengths ka mix hai. Raindrops prism ki tarah light ko refract aur disperse karke VIBGYOR spectrum dikhate hain.

### 69. `hg_v3_explanations_teaching_018`
- Category: `explanations_teaching` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Ecosystem balance tootne se kya hota hai?
- Assistant: Ek species kam ya zyada hone se poori food chain affect hoti hai — jaise predators kam hon toh herbivores badh ke plants deplete kar dete hain.

### 70. `hg_v3_explanations_teaching_019`
- Category: `explanations_teaching` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Carbon footprint ka simple meaning kya hai?
- Assistant: Kisi person, product ya activity se generate hone wali total greenhouse gases (mostly CO2 equivalent) ka estimate.

### 71. `hg_v3_explanations_teaching_020`
- Category: `explanations_teaching` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Probability aur certainty mein farq kya hai?
- Assistant: Probability likelihood batati hai (0 se 1 ke beech). 0.5 matlab coin toss jaisa 50-50 chance, guarantee nahi.

### 72. `hg_v3_explanations_teaching_021`
- Category: `explanations_teaching` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: DNA kya kaam karta hai body mein?
- Assistant: DNA ek instruction manual ki tarah hai jo cells ko batata hai ki kaunse proteins banane hain, jisse growth, repair aur inherited traits decide hote hain.

### 73. `hg_v3_explanations_teaching_022`
- Category: `explanations_teaching` | Words: `40` | Flags: `devanagari=NO, pii=NO`
- User: Boiling point altitude pe kam kyun ho jaata hai?
- Assistant: Mountains pe air pressure kam hota hai, isliye water molecules ko escape karne mein kam heat lagti hai aur paani 100°C se neeche hi boil ho jaata hai.

### 74. `hg_v3_explanations_teaching_023`
- Category: `explanations_teaching` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Static electricity jhatka kyun deti hai?
- Assistant: Friction se dry surface pe electrons accumulate ho jaate hain. Metal knob chhoote hi charge suddenly discharge hota hai, jo tiny shock feel hota hai.

### 75. `hg_v3_explanations_teaching_024`
- Category: `explanations_teaching` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Air pressure plane ko udne mein help kaise karta hai?
- Assistant: Wing shape (airfoil) aur angle airflow speed aur pressure difference create karte hain, jisse upward lift force generate hota hai.

### 76. `hg_v3_explanations_teaching_025`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Diffusion aur osmosis mein basic difference?
- Assistant: Diffusion mein koi bhi particles high se low concentration move karte hain bina membrane zaroori hue; osmosis specifically water movement across membrane hai.

### 77. `hg_v3_explanations_teaching_026`
- Category: `explanations_teaching` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Conductor aur insulator mein farq kya hai?
- Assistant: Conductors (copper, aluminum) electricity/heat easily pass karte hain; insulators (rubber, plastic, wood) flow ko resist karte hain.

### 78. `hg_v3_explanations_teaching_027`
- Category: `explanations_teaching` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Mirror image left-right flip kyun lagti hai?
- Assistant: Mirror actually front-to-back reverse karta hai! Hum apna perspective mentally left-right turn karke imagine karte hain isliye lateral flip lagta hai.

### 79. `hg_v3_explanations_teaching_028`
- Category: `explanations_teaching` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Antibiotics viral fever pe kaam kyun nahi karti?
- Assistant: Antibiotics bacteria ke structures ko target karti hain; viruses bilkul alag mechanism se cells ke andar multiply karte hain, isliye unpe asar nahi hota.

### 80. `hg_v3_explanations_teaching_029`
- Category: `explanations_teaching` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Acid aur base ko easy language mein samjha.
- Assistant: Acids (jaise lemon juice) pH < 7 hote hain aur H+ ions dete hain; bases (jaise soap) pH > 7 hote hain aur acids ko neutralize karte hain.

### 81. `hg_v3_explanations_teaching_030`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Ice water pe float kyun karti hai?
- Assistant: Freeze hote waqt water molecules crystal structure banate hain jo liquid se thoda kam dense hota hai, isliye ice upar tairti hai.

### 82. `hg_v3_explanations_teaching_031`
- Category: `explanations_teaching` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Momentum kya hota hai everyday example ke saath?
- Assistant: Mass × velocity. Ek fast-moving truck ko rokna bicycle ke comparison mein kahin zyada mushkil hota hai kyunki uska momentum zyada hai.

### 83. `hg_v3_explanations_teaching_032`
- Category: `explanations_teaching` | Words: `40` | Flags: `devanagari=NO, pii=NO`
- User: Inertia Newton ka first law kaise explain karta hai?
- Assistant: Objects apni current state (rest ya uniform motion) change karna resist karte hain jab tak external force na lage — jaise bus brake maare toh hum aage jhuk jaate hain.

### 84. `hg_v3_explanations_teaching_033`
- Category: `explanations_teaching` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Renewable aur non-renewable energy mein difference?
- Assistant: Solar aur wind naturally replenish hote hain (renewable); coal aur petroleum limited reserves hain jo khatam ho sakte hain.

### 85. `hg_v3_explanations_teaching_034`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Ozone layer hume kis cheez se bachati hai?
- Assistant: Stratosphere ka ozone layer Sun ki harmful ultraviolet (UV) radiation ka bada hissa absorb karke living beings ko protect karta hai.

### 86. `hg_v3_explanations_teaching_035`
- Category: `explanations_teaching` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Heart pump ki tarah kaise kaam karta hai?
- Assistant: Heart 4 chambers se oxygen-poor blood lungs mein bhejta hai aur oxygen-rich blood poori body mein arteries ke through circulate karta hai.

### 87. `hg_v3_explanations_teaching_036`
- Category: `explanations_teaching` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Nutrition label pe 'added sugar' check karna kyun important hai?
- Assistant: Natural fruit sugar fiber ke saath aati hai; added sugar bina nutrients ke fast blood-sugar spikes aur excess calories deti hai.

### 88. `hg_v3_explanations_teaching_037`
- Category: `explanations_teaching` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Gravity aur weight mein kya relationship hai?
- Assistant: Mass constant rehta hai, par weight mass × gravity hota hai. Moon pe gravity kam hai isliye wahan tumhara weight Earth ke 1/6th lagta hai.

### 89. `hg_v3_explanations_teaching_038`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Tides ocean mein kyun aate hain?
- Assistant: Moon (aur partially Sun) ki gravitational pull Earth ke oceans ko differentially kheenchti hai, jisse high aur low tides ka cycle banta hai.

### 90. `hg_v3_explanations_teaching_039`
- Category: `explanations_teaching` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Enzyme digestion mein kya role play karta hai?
- Assistant: Enzymes biological catalysts hote hain jo complex food (carbs, proteins, fats) ko jaldi small absorbable molecules mein todte hain.

### 91. `hg_v3_explanations_teaching_040`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Echo aur reverberation mein farq kya hai?
- Assistant: Echo ek distinct repeated sound hai jab reflection delay kaafi ho; reverberation empty room mein multiple fast reflections ka blending effect hai.

### 92. `hg_v3_explanations_teaching_041`
- Category: `explanations_teaching` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Heat transfer ke 3 main modes kya hain?
- Assistant: Conduction (direct contact), convection (fluid movement), aur radiation (electromagnetic waves jaise Sun heat).

### 93. `hg_v3_explanations_teaching_042`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: GDP kisi country ka kya measure karta hai?
- Assistant: Ek fixed period (usually year) mein country ke borders ke andar produced saare final goods aur services ki total monetary value.

### 94. `hg_v3_explanations_teaching_043`
- Category: `explanations_teaching` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Opportunity cost ka simple example?
- Assistant: Agar tu 2 ghante movie dekhne mein lagata hai, toh jo 2 ghante padhai ya side project pe laga sakta tha wahi teri opportunity cost hai.

### 95. `hg_v3_explanations_teaching_044`
- Category: `explanations_teaching` | Words: `39` | Flags: `devanagari=NO, pii=NO`
- User: Centrifugal feel turning car mein kyun hota hai?
- Assistant: Inertia ki wajah se body straight line mein jaana chahti hai jabki car inward centripetal force se turn karti hai, isliye hume bahar ki taraf push feel hota hai.

### 96. `hg_v3_explanations_teaching_045`
- Category: `explanations_teaching` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Fiber food diet mein kyun zaroori hai?
- Assistant: Fiber digestion smooth rakhta hai, gut bacteria ko support karta hai aur blood sugar release ko steady banata hai.

### 97. `hg_v3_explanations_teaching_046`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Transformer electricity mein voltage kaise badalta hai?
- Assistant: Do coils (primary aur secondary) ke turns ratio se alternating current magnetic induction ke through step-up ya step-down hota hai.

### 98. `hg_v3_explanations_teaching_047`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Capillary action plants mein paani upar kaise le jaata hai?
- Assistant: Thin xylem tubes mein adhesion aur cohesion forces ki wajah se paani gravity ke against upar climb karta hai.

### 99. `hg_v3_explanations_teaching_048`
- Category: `explanations_teaching` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Hypothesis aur scientific theory mein farq?
- Assistant: Hypothesis ek testable educated guess hai; theory repeatedly tested, evidence-backed broad explanation hai (jaise germ theory).

### 100. `hg_v3_explanations_teaching_049`
- Category: `explanations_teaching` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Dopamine brain mein sirf pleasure chemical hai kya?
- Assistant: Nahi, dopamine zyada motivation, craving aur learning signal deta hai — action start karne ki drive create karta hai.

### 101. `hg_v3_explanations_teaching_050`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Latitude aur longitude map pe kya batate hain?
- Assistant: Latitude Equator ke north/south position batata hai; longitude Prime Meridian ke east/west position. Dono milke exact coordinate dete hain.

### 102. `hg_v3_explanations_teaching_051`
- Category: `explanations_teaching` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Solar panel sunlight ko electricity mein kaise badalta hai?
- Assistant: Photovoltaic silicon cells light photons absorb karke electrons knock free karte hain, jisse direct current (DC) flow banta hai.

### 103. `hg_v3_explanations_teaching_052`
- Category: `explanations_teaching` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Dehydration mein sirf paani se zyada electrolytes kyun zaroori hote hain?
- Assistant: Sweating ke saath sodium aur potassium jaise minerals bhi lose hote hain; ORS ya electrolyte fluid balance jaldi restore karta hai.

### 104. `hg_v3_explanations_teaching_053`
- Category: `explanations_teaching` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Surface tension paani pe insects ko chalne kaise deti hai?
- Assistant: Water molecules aapas mein hydrogen bonding se strong pull banate hain jo surface pe elastic film jaisa behave karta hai.

### 105. `hg_v3_explanations_teaching_054`
- Category: `explanations_teaching` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Compound aur mixture mein basic difference?
- Assistant: Compound (H2O) chemically bonded elements se banta hai with fixed ratio; mixture (salt water ya salad) physically mixed hota hai aur easily separate ho sakta hai.

### 106. `hg_v3_explanations_teaching_055`
- Category: `explanations_teaching` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Concave aur convex lens ka simple use?
- Assistant: Concave lens light spread karta hai (nearsightedness glasses); convex lens converge karta hai (magnifying glass, farsightedness).

### 107. `hg_v3_explanations_teaching_056`
- Category: `explanations_teaching` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Biodegradable waste vs non-biodegradable?
- Assistant: Biodegradable (food peels, paper) microbes se naturally break down ho jaata hai; plastic jaisa non-biodegradable decades tak persist karta hai.

### 108. `hg_v3_explanations_teaching_057`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Blood pressure mein 120/80 numbers kya batate hain?
- Assistant: 120 systolic (jab heart beat karke pump karta hai) aur 80 diastolic (jab heart beats ke beech relax karta hai).

### 109. `hg_v3_explanations_teaching_058`
- Category: `explanations_teaching` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Respiration aur breathing same hain kya?
- Assistant: Breathing lungs mein air andar-bahar lena hai; cellular respiration cells mein oxygen use karke glucose se ATP energy banana hai.

### 110. `hg_v3_explanations_teaching_059`
- Category: `explanations_teaching` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Prism aur glass slab mein light behavior alag kyun hai?
- Assistant: Glass slab ke sides parallel hote hain isliye light shift hoke wapas parallel nikalti hai; angled prism colors ko fan out (disperse) karta hai.

### 111. `hg_v3_explanations_teaching_060`
- Category: `explanations_teaching` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Depreciation kisi asset pe kya hota hai?
- Assistant: Time, wear-and-tear ya obsolescence ke saath asset ki value kam hona — jaise nayi car showroom se nikalte hi value lose karti hai.

### 112. `hg_v3_explanations_teaching_061`
- Category: `explanations_teaching` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Microscope magnifying glass se itna powerful kaise hai?
- Assistant: Compound microscope do lenses (objective aur eyepiece) ko stage karke total magnification multiply karta hai.

### 113. `hg_v3_explanations_teaching_062`
- Category: `explanations_teaching` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Earthquake magnitude (Richter/Mw) scale linear hai kya?
- Assistant: Nahi, logarithmic hai — har +1 step lagbhag 10× larger wave amplitude aur ~31.6× zyada released energy represent karta hai.

### 114. `hg_v3_explanations_teaching_063`
- Category: `explanations_teaching` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Thermal expansion railway tracks pe gap kyun rakhwata hai?
- Assistant: Garmi mein steel rails expand hoti hain; expansion gap na ho toh tracks buckle (bend) ho sakte hain.

### 115. `hg_v3_explanations_teaching_064`
- Category: `explanations_teaching` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: White blood cells body ke security guards kaise hain?
- Assistant: Ye bacteria, viruses aur foreign invaders ko detect, engulf aur neutralize karke immune defense handle karte hain.

### 116. `hg_v3_explanations_teaching_065`
- Category: `explanations_teaching` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Bernoulli principle perfume spray bottle mein kaise kaam karta hai?
- Assistant: Fast moving air stream low pressure zone banati hai, jisse neeche se liquid upar kheench ke fine mist ban jaata hai.

### 117. `hg_v3_explanations_teaching_066`
- Category: `explanations_teaching` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Inflation se savings ko long term kaise bachaya jaata hai?
- Assistant: Idle cash inflation ke peeche reh jaata hai; log diversified investments ya interest-earning instruments explore karte hain (risk samajh ke).

### 118. `hg_v3_explanations_teaching_067`
- Category: `explanations_teaching` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Kinetic aur potential energy mein farq?
- Assistant: Potential stored energy hai (height pe rakhi ball); kinetic motion energy hai (girte waqt wahi ball).

### 119. `hg_v3_explanations_teaching_068`
- Category: `explanations_teaching` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Refraction pencil ko paani ke glass mein bent kyun dikhata hai?
- Assistant: Light air se water mein enter karte waqt speed change karke bend hoti hai, isliye underwater position shifted dikhti hai.

### 120. `hg_v3_explanations_teaching_069`
- Category: `explanations_teaching` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Nitrogen atmosphere mein 78% hai par hum use direct kyun nahi use karte?
- Assistant: N2 gas bohot stable triple bond rakhti hai; plants aur humans ko nitrogen-fixing bacteria se converted nitrates/amino acids chahiye.

### 121. `hg_v3_explanations_teaching_070`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Archimedes principle ship ko float kaise karata hai?
- Assistant: Hollow steel ship apne weight se zyada volume water displace karta hai, isliye upward buoyant force ship ko upar rakhta hai.

### 122. `hg_v3_explanations_teaching_071`
- Category: `explanations_teaching` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Thermometer mein mercury ya alcohol rise kyun karta hai?
- Assistant: Temperature badhne par liquid expand hota hai aur narrow tube mein upar chadh ke exact reading show karta hai.

### 123. `hg_v3_explanations_teaching_072`
- Category: `explanations_teaching` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Evaporation aur boiling mein difference?
- Assistant: Evaporation sirf surface pe kisi bhi temperature pe dheere hota hai (e.g., clothes drying); boiling poore liquid mein fixed boiling point pe hota hai.

### 124. `hg_v3_explanations_teaching_073`
- Category: `explanations_teaching` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Photosynthesis ke liye sirf green leaves hi kyun kaam karti hain?
- Assistant: Chlorophyll pigment light absorb karne ke liye zaroori hai, aur wo green wavelength reflect karta hai isliye leaves green dikhti hain.

### 125. `hg_v3_explanations_teaching_074`
- Category: `explanations_teaching` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Supply chain disruption ka everyday example?
- Assistant: Agar ek port delay ho jaaye toh raw parts late pahunchte hain, jisse laptops ya cars ki delivery slow aur mehangi ho jaati hai.

### 126. `hg_v3_explanations_teaching_075`
- Category: `explanations_teaching` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Doppler effect ambulance siren mein kyun sunayi deta hai?
- Assistant: Paas aate waqt sound waves compress hoke high pitch lagti hain; door jaate waqt stretch hoke low pitch sunayi deti hain.

### 127. `hg_v3_explanations_teaching_076`
- Category: `explanations_teaching` | Words: `39` | Flags: `devanagari=NO, pii=NO`
- User: Black hole itna dense kyun hota hai ki light bhi escape na kare?
- Assistant: Massive collapsed star ka saara mass tiny region mein compress ho jaata hai, jisse escape velocity light speed se bhi zyada ho jaati hai.

### 128. `hg_v3_explanations_teaching_077`
- Category: `explanations_teaching` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Symbiosis ka cute nature example?
- Assistant: Bees ko flower se nectar milta hai aur flowers ko pollination milti hai — dono ko mutually benefit hota hai.

### 129. `hg_v3_explanations_teaching_078`
- Category: `explanations_teaching` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: pH scale 0 se 14 mein neutral point kaunsa hai?
- Assistant: pH 7 neutral hota hai (pure water). 7 se neeche acidic aur 7 se upar basic/alkaline.

### 130. `hg_v3_explanations_teaching_079`
- Category: `explanations_teaching` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Earth ka magnetic field compass ko north kyun dikhata hai?
- Assistant: Earth ka molten outer core dynamo effect se magnetic field banata hai, jiske saath compass ki light needle align ho jaati hai.

### 131. `hg_v3_explanations_teaching_080`
- Category: `explanations_teaching` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Calorie aur nutrition quality same cheez hai kya?
- Assistant: Nahi, calorie sirf energy count hai. 300 calories soda vs 300 calories oats mein fiber, protein aur vitamins ka massive difference hota hai.

### 132. `hg_v3_explanations_teaching_081`
- Category: `explanations_teaching` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Green tea aur normal black tea ek hi plant se aati hain kya?
- Assistant: Haan, Camellia sinensis se hi! Farq processing aur oxidation level ka hota hai.

### 133. `hg_v3_explanations_teaching_082`
- Category: `explanations_teaching` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Salt icy roads pe ice melt kyun karta hai?
- Assistant: Salt water ka freezing point neeche gira deta hai (freezing-point depression), isliye ice zero degree pe liquid ban jaati hai.

### 134. `hg_v3_explanations_teaching_083`
- Category: `explanations_teaching` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Cloud seeding artificial rain kaise try karti hai?
- Assistant: Silver iodide jaise tiny particles clouds mein release kiye jaate hain taaki moisture unpe condense hoke heavier droplets banaye.

### 135. `hg_v3_explanations_teaching_084`
- Category: `explanations_teaching` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Voltage aur current mein pipe analogy?
- Assistant: Voltage water pressure jaisa hai jo push deta hai, aur current actual water flow rate jaisa hai jo pipe se guzarta hai.

### 136. `hg_v3_explanations_teaching_085`
- Category: `explanations_teaching` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Greenhouse glass warm kyun rehta hai?
- Assistant: Shortwave sunlight glass se andar aa jaati hai, par surfaces se emitted longwave infrared heat trapped reh jaati hai.

### 137. `hg_v3_explanations_teaching_086`
- Category: `explanations_teaching` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Yeast bread ko fluffy kaise banata hai?
- Assistant: Yeast sugar digest karke CO2 gas bubbles release karta hai, jo dough ke gluten network mein trap hoke bake hone pe fluffiness dete hain.

### 138. `hg_v3_explanations_teaching_087`
- Category: `explanations_teaching` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Light year time ka unit hai ya distance ka?
- Assistant: Distance ka! Ek saal mein light vacuum mein jitna distance travel karti hai (~9.46 trillion km).

### 139. `hg_v3_explanations_teaching_088`
- Category: `explanations_teaching` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Friction sliding se zyada rolling mein kam kyun hota hai?
- Assistant: Rolling contact area chhota hota hai aur surface interlock resistance kam hoti hai, isliye wheels heavy loads easily move karte hain.

### 140. `hg_v3_explanations_teaching_089`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Ozone bad ground level pe aur good stratosphere mein kyun hai?
- Assistant: Upar wo UV rays block karta hai; neeche ground pe smog ka part banke lungs irritate karta hai.

### 141. `hg_v3_explanations_teaching_090`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Solar flare radio signals ko disturb kaise kar sakta hai?
- Assistant: Charged particles Earth ke ionosphere ko alter karte hain, jisse HF radio aur satellite signals interfere ho sakte hain.

### 142. `hg_v3_explanations_teaching_091`
- Category: `explanations_teaching` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Hibernation animals ko winter survive karne mein kaise help karta hai?
- Assistant: Body temperature aur metabolic rate drastically kam karke wo stored fat se mahinon bina food ke nikaal lete hain.

### 143. `hg_v3_explanations_teaching_092`
- Category: `explanations_teaching` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Rusting actually kya chemical reaction hai?
- Assistant: Iron oxygen aur moisture ke presence mein oxidize hoke hydrated iron oxide (reddish-brown rust) banata hai.

### 144. `hg_v3_explanations_teaching_093`
- Category: `explanations_teaching` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Fossil fuels itne time mein kyun bante hain?
- Assistant: Crores of years ke high pressure aur heat ne ancient buried plants aur marine organisms ko coal, oil aur gas mein transform kiya.

### 145. `hg_v3_explanations_teaching_094`
- Category: `explanations_teaching` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Sonar bats aur submarines mein kaise use hota hai?
- Assistant: High-frequency sound waves bhejke echo return time measure karte hain, jisse obstacle ka exact distance pata chalta hai.

### 146. `hg_v3_explanations_teaching_095`
- Category: `explanations_teaching` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Carbon dating archaeology mein kya batati hai?
- Assistant: Organic remains mein radioactive Carbon-14 decay ratio measure karke approximate age (up to ~50,000 years) estimate hoti hai.

### 147. `hg_v3_explanations_teaching_096`
- Category: `explanations_teaching` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Sublimation ka simple home example?
- Assistant: Naphthalene balls ya dry ice seedha solid se gas ban jaate hain bina liquid phase mein aaye.

### 148. `hg_v3_explanations_teaching_097`
- Category: `explanations_teaching` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Antibody aur antigen mein kya difference hai?
- Assistant: Antigen invader ka marker tag hai; antibody immune system ka custom protein hai jo uss tag ko recognize karke lock kar leta hai.

### 149. `hg_v3_explanations_teaching_098`
- Category: `explanations_teaching` | Words: `37` | Flags: `devanagari=NO, pii=NO`
- User: Mirage desert ya hot road pe paani jaisa kyun dikhta hai?
- Assistant: Hot ground ke paas air less dense hoti hai; sky se aati light bend (total internal reflection) hoke paani ka reflection illusion banati hai.

### 150. `hg_v3_explanations_teaching_099`
- Category: `explanations_teaching` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Gravity zero hoti hai kya space station (ISS) mein?
- Assistant: Nahi, wahan ~90% Earth gravity hoti hai! Astronauts weightless feel karte hain kyunki station Earth ke around continuous free-fall orbit mein hai.

### 151. `hg_v3_explanations_teaching_100`
- Category: `explanations_teaching` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Compost banana kitchen waste se kyun useful hai?
- Assistant: Organic scraps microbes se nutrient-rich soil fertilizer ban jaate hain aur landfill methane emissions kam hoti hain.

### 152. `hg_v3_college_student_001`
- Category: `college_student` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Kal subah 8 baje lecture hai aur abhi tak assignment start nahi hua.
- Assistant: Abhi 90-minute sprint laga: outline bana, key sections fill kar aur format clean rakh. Done is better than perfect tonight.

### 153. `hg_v3_college_student_002`
- Category: `college_student` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Group project mein ek banda bilkul reply nahi kar raha.
- Assistant: Polite group message bhej with clear deadline aur backup task reassignment plan. Agar phir bhi silence ho toh TA/professor ko update de.

### 154. `hg_v3_college_student_003`
- Category: `college_student` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Attendance 71% pe atak gayi hai, tension ho rahi hai.
- Assistant: Next 2 weeks zero bunk rakh aur medical/genuine docs ready rakh agar zaroorat pade. Regular tracking sheet bana le.

### 155. `hg_v3_college_student_004`
- Category: `college_student` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Kal lab viva hai aur mujhe concepts blur lag rahe hain.
- Assistant: Poora manual ratne ki jagah har experiment ka aim, formula, main assumption aur 2 common viva questions revise kar.

### 156. `hg_v3_college_student_005`
- Category: `college_student` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Library mein seat hi nahi milti exam week mein.
- Assistant: Subah 30 minute pehle ja ya empty seminar hall/quiet hostel reading room backup rakho.

### 157. `hg_v3_college_student_006`
- Category: `college_student` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Internship applications bhej raha hoon par replies nahi aa rahe.
- Assistant: Resume quantify kar (metrics + project links), role ke keywords match kar aur targeted smaller teams ko bhi apply kar.

### 158. `hg_v3_college_student_007`
- Category: `college_student` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Semester exam timetable dekhke panic attack aa gaya.
- Assistant: Har subject ko high/medium/low weightage mein baant aur reverse calendar bana. Ek din mein ek subject ka concrete chunk target rakh.

### 159. `hg_v3_college_student_008`
- Category: `college_student` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Hostel roommate raat 3 baje tak loud gaming karta hai.
- Assistant: Calmly friendly tone mein baat kar — quiet hours ya headphones pe mutual rule set kar lo.

### 160. `hg_v3_college_student_009`
- Category: `college_student` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Professor ne boldiya thesis topic narrow karo.
- Assistant: Achhi baat hai! Broad topic pe research messy hota hai. Ek specific problem, dataset ya question pick kar.

### 161. `hg_v3_college_student_010`
- Category: `college_student` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Backlog exam aur current semester dono saath manage karne hain.
- Assistant: Daily 1 hour backlog slot alag fix kar taaki current subjects suffer na karein; past papers pehle solve kar.

### 162. `hg_v3_college_student_011`
- Category: `college_student` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Canteen ka khana daily khaake bore ho gaya hoon.
- Assistant: Ek small kettle ya induction rakh (agar allowed ho) — oats, sprouts, fruits aur simple sandwiches budget-friendly reset dete hain.

### 163. `hg_v3_college_student_012`
- Category: `college_student` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Hackathon team banana hai, kya roles chahiye?
- Assistant: Ideal 4-person mix: backend/data, frontend/UI, ML/logic, aur ek jo demo storytelling + slides sharp rakhe.

### 164. `hg_v3_college_student_013`
- Category: `college_student` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Mock interview mein bahut fumble kiya aaj.
- Assistant: Exact woh 3 questions likh jahan atka tha — unke bullet answers prepare karke kal aloud practice kar.

### 165. `hg_v3_college_student_014`
- Category: `college_student` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Placement season mein rejection email dekhke mood kharab hai.
- Assistant: Ek rejection normal statistical part hai yaar. Feedback note kar, ek skill sharpen kar aur agle application pe move on.

### 166. `hg_v3_college_student_015`
- Category: `college_student` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Notes copy karne ki jagah lecture samajhna mushkil lag raha hai.
- Assistant: Live class mein sirf keywords aur doubts likh; slides baad mein refer karke clean summary bana.

### 167. `hg_v3_college_student_016`
- Category: `college_student` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Scholarship form ki deadline kal hai aur docs incomplete hain.
- Assistant: Checklist bana: income cert, marksheets, ID, bank proof — jo missing hai uska immediate request daal aur draft ready rakh.

### 168. `hg_v3_college_student_017`
- Category: `college_student` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Fest volunteering join karoon ya exams pe focus karoon?
- Assistant: Agar attendance aur grades safe hain toh limited role le le — networking aur teamwork ka solid exposure milta hai.

### 169. `hg_v3_college_student_018`
- Category: `college_student` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Lab report formatting mein har baar marks kat rahe hain.
- Assistant: Department template check kar — figure labels, units, captions aur references list end mein zaroor verify kar.

### 170. `hg_v3_college_student_019`
- Category: `college_student` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Online lecture dekhte waqt 10 minute baad neend aa jaati hai.
- Assistant: 2x passive watch band kar; har 15 min pe pause karke ek concept apne words mein notebook pe likh.

### 171. `hg_v3_college_student_020`
- Category: `college_student` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: College first year mein friends nahi ban rahe easily.
- Assistant: Clubs, sports, ya study circles join kar — consistent repeated interaction se friendships organically ban jaati hain.

### 172. `hg_v3_college_student_021`
- Category: `college_student` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Assignment plagiarism check mein high similarity aa gayi.
- Assistant: Direct definitions aur quotes properly cite kar, aur baaki explanations apne genuine words mein rewrite kar.

### 173. `hg_v3_college_student_022`
- Category: `college_student` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Exam hall mein jaake blank ho jaata hoon.
- Assistant: Pehle 2 minute easy questions scan karke solve kar — confidence kick-in hote hi baaki memory trigger ho jaati hai.

### 174. `hg_v3_college_student_023`
- Category: `college_student` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Coding lab mein compiler error samajh nahi aa raha.
- Assistant: Last line ki jagah **first** error message padh — aksar ek missing semicolon ya import neechay 10 fake errors bana deta hai.

### 175. `hg_v3_college_student_024`
- Category: `college_student` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Roommate se electricity/grocery bill split kaise track karein?
- Assistant: Shared Splitwise/sheet rakho aur har month end pe single settlement kar lo — awkwardness zero.

### 176. `hg_v3_college_student_025`
- Category: `college_student` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Part-time tutoring start karni hai college ke saath.
- Assistant: Fixed weekend/evening slots rakhna taaki exams ke dauran flexibility aur academic priority safe rahe.

### 177. `hg_v3_college_student_026`
- Category: `college_student` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Senior se LinkedIn pe guidance maangni hai, kya likhoon?
- Assistant: Short polite DM: apna year/branch, unka specific project jo pasand aaya, aur 1 concise question.

### 178. `hg_v3_college_student_027`
- Category: `college_student` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: College Wi-Fi pe video calls lag karti hain.
- Assistant: Camera off karke audio priority rakh ya phone hotspot backup mein ready rakh viva/interviews ke liye.

### 179. `hg_v3_college_student_028`
- Category: `college_student` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: PPT group presentation mein sab log ek slide pe 20 lines daal rahe hain.
- Assistant: Rule set kar: max 5 short bullets per slide, visual diagram rakho aur explanation verbal deliver karo.

### 180. `hg_v3_college_student_029`
- Category: `college_student` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Sem break mein skills build karni hain, kahan se start karoon?
- Assistant: Ek focused track pick kar (e.g., Python + SQL + Git) aur 4 weeks mein ek deployable mini-project finish kar.

### 181. `hg_v3_college_student_030`
- Category: `college_student` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Exam se pehle all-nighter maarna chahiye kya?
- Assistant: Avoid kar — sleep deprivation se silly calculation mistakes aur recall drop double ho jaate hain.

### 182. `hg_v3_college_student_031`
- Category: `college_student` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: GitHub profile freshman ke liye empty lag rahi hai.
- Assistant: Chhote genuine repos push kar: class utilities, lab scripts, CLI tools — clean README aur tests ke saath.

### 183. `hg_v3_college_student_032`
- Category: `college_student` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: College mess mein protein intake kam lag raha hai.
- Assistant: Budget friendly add-ons: boiled eggs, paneer/chana, roasted peanuts, curd aur soya chunks.

### 184. `hg_v3_college_student_033`
- Category: `college_student` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Technical seminar ke liye topic choose karna hai.
- Assistant: Aisa topic le jisme practical demo ya real architecture dikha sako — audience instant engage hoti hai.

### 185. `hg_v3_college_student_034`
- Category: `college_student` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Practical exam mein unexpected graph plot aa gaya.
- Assistant: Axes label, scale, units aur clean title sahi daal — neat structure pe half marks safe rehte hain.

### 186. `hg_v3_college_student_035`
- Category: `college_student` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Hostel laundry mein shirts mix ho jaati hain.
- Assistant: Collar tag pe subtle initial mark laga ya laundry bag alag label karke de.

### 187. `hg_v3_college_student_036`
- Category: `college_student` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Final year project guide se meeting prepare kaise karein?
- Assistant: Ek-page update le ja: done work, blocker, 2 proposed next steps aur specific decision jo unse chahiye.

### 188. `hg_v3_college_student_037`
- Category: `college_student` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Calculator exam mein allow hai par scientific functions bhool gaya.
- Assistant: Exam se ek din pehle mode (DEG/RAD), memory keys aur fraction/stat mode 10 min practice kar le.

### 189. `hg_v3_college_student_038`
- Category: `college_student` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Class topper ke notes padhke bhi samajh nahi aa raha.
- Assistant: Dusre ke shortcut notes unke dimag ke hisaab se hote hain; textbook example se apna concise version bana.

### 190. `hg_v3_college_student_039`
- Category: `college_student` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: College fest mein budget sponsor pitch karni hai.
- Assistant: Sponsor ko visibility benefit dikha (footfall, banners, social posts), crisp 1-page deck le ja.

### 191. `hg_v3_college_student_040`
- Category: `college_student` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Morning bus miss na ho isliye kya hack karoon?
- Assistant: Bag aur outfit raat ko ready rakh, phone room ke doosre end pe charge kar.

### 192. `hg_v3_college_student_041`
- Category: `college_student` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Internship interview mein project explain karte waqt nervous ho jaata hoon.
- Assistant: STAR format use kar: Situation, Task, Action, Result — aur architecture flow paper pe draw karke practice kar.

### 193. `hg_v3_college_student_042`
- Category: `college_student` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Peer review mein dost ka report weak laga.
- Assistant: Pehle 1-2 strong points highlight kar, phir specific constructive fixes suggest kar without insulting tone.

### 194. `hg_v3_college_student_043`
- Category: `college_student` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Summer internship remote hai, isolated feel ho raha hai.
- Assistant: Daily standup mein camera on rakh, Slack pe proactive updates daal aur weekly 15-min mentor sync schedule kar.

### 195. `hg_v3_college_student_044`
- Category: `college_student` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: CGPA thoda kam hai, placements pe effect padega kya?
- Assistant: Cutoff cross karne ke baad strong projects, DSA basics aur clear communication interviews mein zyada matter karte hain.

### 196. `hg_v3_college_student_045`
- Category: `college_student` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Math derivation yaad nahi rehti exam mein.
- Assistant: Har step ke peeche ka logic yaad rakh — starting equation aur goal pata ho toh middle steps derive ho jaate hain.

### 197. `hg_v3_college_student_046`
- Category: `college_student` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Hostel mein study hours set karne hain noisy floor pe.
- Assistant: Foam earplugs ya white-noise/brown-noise headphones try kar, aur late evening library shift kar.

### 198. `hg_v3_college_student_047`
- Category: `college_student` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Elective subject choose karne mein confusion hai.
- Assistant: Syllabus, previous grading trend, professor style aur apne career interest ko match karke decide kar.

### 199. `hg_v3_college_student_048`
- Category: `college_student` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Resume 2 pages ka ho gaya hai fresher ke liye.
- Assistant: Trim karke 1 crisp page kar — top projects, internship, skills aur relevant achievements ko priority de.

### 200. `hg_v3_college_student_049`
- Category: `college_student` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Class mein question poochne mein hesitation hoti hai.
- Assistant: Aksar 5 aur logon ko same doubt hota hai! Simple 'Sir, ek baar ye step repeat kar sakte hain?' bilkul normal hai.
