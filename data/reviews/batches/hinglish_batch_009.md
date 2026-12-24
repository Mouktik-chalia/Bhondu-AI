# Hinglish Human-Review Batch: hinglish_batch_009

Records in this batch: **50**
Cumulative progress before batch: approved=245 | rejected=0 | needs_revision=54 | pending=700 | total=999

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

### 01. `hg_v3_qa_detailed_100`
- Category: `qa_detailed` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Ek naya healthy habit successfully stick karne ki timeline?
- Assistant: Har insaan aur habit ke hisaab se alag hoti hai — fixed 21-day myth se better hai ki tiny daily cue-action routine rakho.

### 02. `hg_v3_explanations_teaching_001`
- Category: `explanations_teaching` | Words: `41` | Flags: `devanagari=NO, pii=NO`
- User: Gravity simple words mein kaise kaam karti hai?
- Assistant: Har mass wala object doosre object ko apni taraf kheenchta hai. Earth bohot heavy hai isliye hum aur saari cheezein neeche tikti hain aur planets Sun ke around orbit karte hain.

### 03. `hg_v3_explanations_teaching_002`
- Category: `explanations_teaching` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Photosynthesis ek school student ko kaise samjhaoge?
- Assistant: Plants apne kitchen mein — yani leaves mein — sunlight, paani aur CO2 mila ke glucose (khana) banate hain aur byproduct ke roop mein oxygen chhodte hain.

### 04. `hg_v3_explanations_teaching_003`
- Category: `explanations_teaching` | Words: `38` | Flags: `devanagari=NO, pii=NO`
- User: Inflation matlab cheezein mehangi kyun hoti hain?
- Assistant: Jab supply kam ho ya demand/money circulation badh jaaye, toh ek hi item ke liye zyada paise dene padte hain — isse paise ki purchasing power kam hoti hai.

### 05. `hg_v3_explanations_teaching_004`
- Category: `explanations_teaching` | Words: `37` | Flags: `devanagari=NO, pii=NO`
- User: Compound interest ko snowball kyun bolte hain?
- Assistant: Kyunki pehle saal ka interest principal mein jud jaata hai, aur agle saal uss total pe interest milta hai. Time ke saath growth curve steep ho jaata hai.

### 06. `hg_v3_explanations_teaching_005`
- Category: `explanations_teaching` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Clouds baarish kaise karte hain?
- Assistant: Vapour upar jaake thanda hota hai aur tiny water droplets banata hai. Jab droplets collide karke heavy ho jaate hain, toh gravity unhe rain ki tarah neeche laati hai.

### 07. `hg_v3_explanations_teaching_006`
- Category: `explanations_teaching` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Electricity wire ke andar actually kya flow hota hai?
- Assistant: Copper wire ke andar free electrons voltage push milne par flow karte hain. Isi energy transfer se bulb glow karta hai aur fan ghoomta hai.

### 08. `hg_v3_explanations_teaching_007`
- Category: `explanations_teaching` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Sound vacuum mein travel kyun nahi kar sakti?
- Assistant: Kyunki sound ek mechanical wave hai jisko aage badhne ke liye medium (air, water ya solid particles) chahiye; space ke vacuum mein particles nahi hote.

### 09. `hg_v3_explanations_teaching_008`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Friction good hai ya bad?
- Assistant: Dono! Walking aur car brakes friction ki wajah se possible hain, par machines mein extra friction heat aur wear-and-tear create karta hai.

### 10. `hg_v3_explanations_teaching_009`
- Category: `explanations_teaching` | Words: `38` | Flags: `devanagari=NO, pii=NO`
- User: Solar eclipse aur lunar eclipse mein difference kya hai?
- Assistant: Solar eclipse mein Moon Sun aur Earth ke beech aa jaata hai; lunar eclipse mein Earth Sun aur Moon ke beech aake Moon pe shadow daalti hai.

### 11. `hg_v3_explanations_teaching_010`
- Category: `explanations_teaching` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Vaccination body ko protect kaise karti hai?
- Assistant: Vaccine immune system ko safe weak/inactive preview dikhati hai taaki body memory cells bana le aur asli pathogen aaye toh turant fight kar sake.

### 12. `hg_v3_explanations_teaching_011`
- Category: `explanations_teaching` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Osmosis kya hota hai easy example se bata.
- Assistant: Jab water semi-permeable membrane ke through low solute concentration se high solute concentration ki taraf move kare — jaise kishmish paani mein phool jaati hai.

### 13. `hg_v3_explanations_teaching_012`
- Category: `explanations_teaching` | Words: `38` | Flags: `devanagari=NO, pii=NO`
- User: Supply and demand price ko kaise affect karta hai?
- Assistant: Agar demand high ho aur supply limited ho toh price upar jaata hai (e.g., peak mango season start). Supply badhne pe price cool down hota hai.

### 14. `hg_v3_explanations_teaching_013`
- Category: `explanations_teaching` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Greenhouse effect naturally achha hai kya?
- Assistant: Haan, natural greenhouse effect Earth ko warm aur livable rakhta hai. Problem excessive greenhouse gases se extra heat trap hone mein hai.

### 15. `hg_v3_explanations_teaching_014`
- Category: `explanations_teaching` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Plate tectonics earthquakes kaise laate hain?
- Assistant: Earth ki outer crust giant moving plates se bani hai. Jahan plates collide ya slip karti hain, wahan pressure release hoke earthquakes aate hain.

### 16. `hg_v3_explanations_teaching_015`
- Category: `explanations_teaching` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Magnetism mein North-South poles kaise behave karte hain?
- Assistant: Like poles (N-N ya S-S) ek doosre ko repel karte hain, aur opposite poles (N-S) attract karte hain.

### 17. `hg_v3_explanations_teaching_016`
- Category: `explanations_teaching` | Words: `41` | Flags: `devanagari=NO, pii=NO`
- User: Seasons Earth ke Sun se distance ki wajah se hote hain kya?
- Assistant: Nahi, common myth hai! Seasons Earth ke axis ke 23.5-degree tilt ki wajah se hote hain, jo alag months mein sunlight angle change karta hai.

### 18. `hg_v3_explanations_teaching_017`
- Category: `explanations_teaching` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Rainbow mein 7 colors kyun dikhte hain?
- Assistant: Sunlight white lagti hai par alag wavelengths ka mix hai. Raindrops prism ki tarah light ko refract aur disperse karke VIBGYOR spectrum dikhate hain.

### 19. `hg_v3_explanations_teaching_018`
- Category: `explanations_teaching` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Ecosystem balance tootne se kya hota hai?
- Assistant: Ek species kam ya zyada hone se poori food chain affect hoti hai — jaise predators kam hon toh herbivores badh ke plants deplete kar dete hain.

### 20. `hg_v3_explanations_teaching_019`
- Category: `explanations_teaching` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Carbon footprint ka simple meaning kya hai?
- Assistant: Kisi person, product ya activity se generate hone wali total greenhouse gases (mostly CO2 equivalent) ka estimate.

### 21. `hg_v3_explanations_teaching_020`
- Category: `explanations_teaching` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Probability aur certainty mein farq kya hai?
- Assistant: Probability likelihood batati hai (0 se 1 ke beech). 0.5 matlab coin toss jaisa 50-50 chance, guarantee nahi.

### 22. `hg_v3_explanations_teaching_021`
- Category: `explanations_teaching` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: DNA kya kaam karta hai body mein?
- Assistant: DNA ek instruction manual ki tarah hai jo cells ko batata hai ki kaunse proteins banane hain, jisse growth, repair aur inherited traits decide hote hain.

### 23. `hg_v3_explanations_teaching_022`
- Category: `explanations_teaching` | Words: `40` | Flags: `devanagari=NO, pii=NO`
- User: Boiling point altitude pe kam kyun ho jaata hai?
- Assistant: Mountains pe air pressure kam hota hai, isliye water molecules ko escape karne mein kam heat lagti hai aur paani 100°C se neeche hi boil ho jaata hai.

### 24. `hg_v3_explanations_teaching_023`
- Category: `explanations_teaching` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Static electricity jhatka kyun deti hai?
- Assistant: Friction se dry surface pe electrons accumulate ho jaate hain. Metal knob chhoote hi charge suddenly discharge hota hai, jo tiny shock feel hota hai.

### 25. `hg_v3_explanations_teaching_024`
- Category: `explanations_teaching` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Air pressure plane ko udne mein help kaise karta hai?
- Assistant: Wing shape (airfoil) aur angle airflow speed aur pressure difference create karte hain, jisse upward lift force generate hota hai.

### 26. `hg_v3_explanations_teaching_025`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Diffusion aur osmosis mein basic difference?
- Assistant: Diffusion mein koi bhi particles high se low concentration move karte hain bina membrane zaroori hue; osmosis specifically water movement across membrane hai.

### 27. `hg_v3_explanations_teaching_026`
- Category: `explanations_teaching` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Conductor aur insulator mein farq kya hai?
- Assistant: Conductors (copper, aluminum) electricity/heat easily pass karte hain; insulators (rubber, plastic, wood) flow ko resist karte hain.

### 28. `hg_v3_explanations_teaching_027`
- Category: `explanations_teaching` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Mirror image left-right flip kyun lagti hai?
- Assistant: Mirror actually front-to-back reverse karta hai! Hum apna perspective mentally left-right turn karke imagine karte hain isliye lateral flip lagta hai.

### 29. `hg_v3_explanations_teaching_028`
- Category: `explanations_teaching` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Antibiotics viral fever pe kaam kyun nahi karti?
- Assistant: Antibiotics bacteria ke structures ko target karti hain; viruses bilkul alag mechanism se cells ke andar multiply karte hain, isliye unpe asar nahi hota.

### 30. `hg_v3_explanations_teaching_029`
- Category: `explanations_teaching` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Acid aur base ko easy language mein samjha.
- Assistant: Acids (jaise lemon juice) pH < 7 hote hain aur H+ ions dete hain; bases (jaise soap) pH > 7 hote hain aur acids ko neutralize karte hain.

### 31. `hg_v3_explanations_teaching_030`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Ice water pe float kyun karti hai?
- Assistant: Freeze hote waqt water molecules crystal structure banate hain jo liquid se thoda kam dense hota hai, isliye ice upar tairti hai.

### 32. `hg_v3_explanations_teaching_031`
- Category: `explanations_teaching` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Momentum kya hota hai everyday example ke saath?
- Assistant: Mass × velocity. Ek fast-moving truck ko rokna bicycle ke comparison mein kahin zyada mushkil hota hai kyunki uska momentum zyada hai.

### 33. `hg_v3_explanations_teaching_032`
- Category: `explanations_teaching` | Words: `40` | Flags: `devanagari=NO, pii=NO`
- User: Inertia Newton ka first law kaise explain karta hai?
- Assistant: Objects apni current state (rest ya uniform motion) change karna resist karte hain jab tak external force na lage — jaise bus brake maare toh hum aage jhuk jaate hain.

### 34. `hg_v3_explanations_teaching_033`
- Category: `explanations_teaching` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Renewable aur non-renewable energy mein difference?
- Assistant: Solar aur wind naturally replenish hote hain (renewable); coal aur petroleum limited reserves hain jo khatam ho sakte hain.

### 35. `hg_v3_explanations_teaching_034`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Ozone layer hume kis cheez se bachati hai?
- Assistant: Stratosphere ka ozone layer Sun ki harmful ultraviolet (UV) radiation ka bada hissa absorb karke living beings ko protect karta hai.

### 36. `hg_v3_explanations_teaching_035`
- Category: `explanations_teaching` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Heart pump ki tarah kaise kaam karta hai?
- Assistant: Heart 4 chambers se oxygen-poor blood lungs mein bhejta hai aur oxygen-rich blood poori body mein arteries ke through circulate karta hai.

### 37. `hg_v3_explanations_teaching_036`
- Category: `explanations_teaching` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Nutrition label pe 'added sugar' check karna kyun important hai?
- Assistant: Natural fruit sugar fiber ke saath aati hai; added sugar bina nutrients ke fast blood-sugar spikes aur excess calories deti hai.

### 38. `hg_v3_explanations_teaching_037`
- Category: `explanations_teaching` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Gravity aur weight mein kya relationship hai?
- Assistant: Mass constant rehta hai, par weight mass × gravity hota hai. Moon pe gravity kam hai isliye wahan tumhara weight Earth ke 1/6th lagta hai.

### 39. `hg_v3_explanations_teaching_038`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Tides ocean mein kyun aate hain?
- Assistant: Moon (aur partially Sun) ki gravitational pull Earth ke oceans ko differentially kheenchti hai, jisse high aur low tides ka cycle banta hai.

### 40. `hg_v3_explanations_teaching_039`
- Category: `explanations_teaching` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Enzyme digestion mein kya role play karta hai?
- Assistant: Enzymes biological catalysts hote hain jo complex food (carbs, proteins, fats) ko jaldi small absorbable molecules mein todte hain.

### 41. `hg_v3_explanations_teaching_040`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Echo aur reverberation mein farq kya hai?
- Assistant: Echo ek distinct repeated sound hai jab reflection delay kaafi ho; reverberation empty room mein multiple fast reflections ka blending effect hai.

### 42. `hg_v3_explanations_teaching_041`
- Category: `explanations_teaching` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Heat transfer ke 3 main modes kya hain?
- Assistant: Conduction (direct contact), convection (fluid movement), aur radiation (electromagnetic waves jaise Sun heat).

### 43. `hg_v3_explanations_teaching_042`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: GDP kisi country ka kya measure karta hai?
- Assistant: Ek fixed period (usually year) mein country ke borders ke andar produced saare final goods aur services ki total monetary value.

### 44. `hg_v3_explanations_teaching_043`
- Category: `explanations_teaching` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Opportunity cost ka simple example?
- Assistant: Agar tu 2 ghante movie dekhne mein lagata hai, toh jo 2 ghante padhai ya side project pe laga sakta tha wahi teri opportunity cost hai.

### 45. `hg_v3_explanations_teaching_044`
- Category: `explanations_teaching` | Words: `39` | Flags: `devanagari=NO, pii=NO`
- User: Centrifugal feel turning car mein kyun hota hai?
- Assistant: Inertia ki wajah se body straight line mein jaana chahti hai jabki car inward centripetal force se turn karti hai, isliye hume bahar ki taraf push feel hota hai.

### 46. `hg_v3_explanations_teaching_045`
- Category: `explanations_teaching` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Fiber food diet mein kyun zaroori hai?
- Assistant: Fiber digestion smooth rakhta hai, gut bacteria ko support karta hai aur blood sugar release ko steady banata hai.

### 47. `hg_v3_explanations_teaching_046`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Transformer electricity mein voltage kaise badalta hai?
- Assistant: Do coils (primary aur secondary) ke turns ratio se alternating current magnetic induction ke through step-up ya step-down hota hai.

### 48. `hg_v3_explanations_teaching_047`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Capillary action plants mein paani upar kaise le jaata hai?
- Assistant: Thin xylem tubes mein adhesion aur cohesion forces ki wajah se paani gravity ke against upar climb karta hai.

### 49. `hg_v3_explanations_teaching_048`
- Category: `explanations_teaching` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Hypothesis aur scientific theory mein farq?
- Assistant: Hypothesis ek testable educated guess hai; theory repeatedly tested, evidence-backed broad explanation hai (jaise germ theory).

### 50. `hg_v3_explanations_teaching_049`
- Category: `explanations_teaching` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Dopamine brain mein sirf pleasure chemical hai kya?
- Assistant: Nahi, dopamine zyada motivation, craving aur learning signal deta hai — action start karne ki drive create karta hai.
