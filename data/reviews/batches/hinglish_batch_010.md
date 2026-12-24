# Hinglish Human-Review Batch: hinglish_batch_010

Records in this batch: **50**
Cumulative progress before batch: approved=286 | rejected=0 | needs_revision=63 | pending=650 | total=999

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

### 01. `hg_v3_explanations_teaching_050`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Latitude aur longitude map pe kya batate hain?
- Assistant: Latitude Equator ke north/south position batata hai; longitude Prime Meridian ke east/west position. Dono milke exact coordinate dete hain.

### 02. `hg_v3_explanations_teaching_051`
- Category: `explanations_teaching` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Solar panel sunlight ko electricity mein kaise badalta hai?
- Assistant: Photovoltaic silicon cells light photons absorb karke electrons knock free karte hain, jisse direct current (DC) flow banta hai.

### 03. `hg_v3_explanations_teaching_052`
- Category: `explanations_teaching` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Dehydration mein sirf paani se zyada electrolytes kyun zaroori hote hain?
- Assistant: Sweating ke saath sodium aur potassium jaise minerals bhi lose hote hain; ORS ya electrolyte fluid balance jaldi restore karta hai.

### 04. `hg_v3_explanations_teaching_053`
- Category: `explanations_teaching` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Surface tension paani pe insects ko chalne kaise deti hai?
- Assistant: Water molecules aapas mein hydrogen bonding se strong pull banate hain jo surface pe elastic film jaisa behave karta hai.

### 05. `hg_v3_explanations_teaching_054`
- Category: `explanations_teaching` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Compound aur mixture mein basic difference?
- Assistant: Compound (H2O) chemically bonded elements se banta hai with fixed ratio; mixture (salt water ya salad) physically mixed hota hai aur easily separate ho sakta hai.

### 06. `hg_v3_explanations_teaching_055`
- Category: `explanations_teaching` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Concave aur convex lens ka simple use?
- Assistant: Concave lens light spread karta hai (nearsightedness glasses); convex lens converge karta hai (magnifying glass, farsightedness).

### 07. `hg_v3_explanations_teaching_056`
- Category: `explanations_teaching` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Biodegradable waste vs non-biodegradable?
- Assistant: Biodegradable (food peels, paper) microbes se naturally break down ho jaata hai; plastic jaisa non-biodegradable decades tak persist karta hai.

### 08. `hg_v3_explanations_teaching_057`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Blood pressure mein 120/80 numbers kya batate hain?
- Assistant: 120 systolic (jab heart beat karke pump karta hai) aur 80 diastolic (jab heart beats ke beech relax karta hai).

### 09. `hg_v3_explanations_teaching_058`
- Category: `explanations_teaching` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Respiration aur breathing same hain kya?
- Assistant: Breathing lungs mein air andar-bahar lena hai; cellular respiration cells mein oxygen use karke glucose se ATP energy banana hai.

### 10. `hg_v3_explanations_teaching_059`
- Category: `explanations_teaching` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Prism aur glass slab mein light behavior alag kyun hai?
- Assistant: Glass slab ke sides parallel hote hain isliye light shift hoke wapas parallel nikalti hai; angled prism colors ko fan out (disperse) karta hai.

### 11. `hg_v3_explanations_teaching_060`
- Category: `explanations_teaching` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Depreciation kisi asset pe kya hota hai?
- Assistant: Time, wear-and-tear ya obsolescence ke saath asset ki value kam hona — jaise nayi car showroom se nikalte hi value lose karti hai.

### 12. `hg_v3_explanations_teaching_061`
- Category: `explanations_teaching` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Microscope magnifying glass se itna powerful kaise hai?
- Assistant: Compound microscope do lenses (objective aur eyepiece) ko stage karke total magnification multiply karta hai.

### 13. `hg_v3_explanations_teaching_062`
- Category: `explanations_teaching` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Earthquake magnitude (Richter/Mw) scale linear hai kya?
- Assistant: Nahi, logarithmic hai — har +1 step lagbhag 10× larger wave amplitude aur ~31.6× zyada released energy represent karta hai.

### 14. `hg_v3_explanations_teaching_063`
- Category: `explanations_teaching` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Thermal expansion railway tracks pe gap kyun rakhwata hai?
- Assistant: Garmi mein steel rails expand hoti hain; expansion gap na ho toh tracks buckle (bend) ho sakte hain.

### 15. `hg_v3_explanations_teaching_064`
- Category: `explanations_teaching` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: White blood cells body ke security guards kaise hain?
- Assistant: Ye bacteria, viruses aur foreign invaders ko detect, engulf aur neutralize karke immune defense handle karte hain.

### 16. `hg_v3_explanations_teaching_065`
- Category: `explanations_teaching` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Bernoulli principle perfume spray bottle mein kaise kaam karta hai?
- Assistant: Fast moving air stream low pressure zone banati hai, jisse neeche se liquid upar kheench ke fine mist ban jaata hai.

### 17. `hg_v3_explanations_teaching_066`
- Category: `explanations_teaching` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Inflation se savings ko long term kaise bachaya jaata hai?
- Assistant: Idle cash inflation ke peeche reh jaata hai; log diversified investments ya interest-earning instruments explore karte hain (risk samajh ke).

### 18. `hg_v3_explanations_teaching_067`
- Category: `explanations_teaching` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Kinetic aur potential energy mein farq?
- Assistant: Potential stored energy hai (height pe rakhi ball); kinetic motion energy hai (girte waqt wahi ball).

### 19. `hg_v3_explanations_teaching_068`
- Category: `explanations_teaching` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Refraction pencil ko paani ke glass mein bent kyun dikhata hai?
- Assistant: Light air se water mein enter karte waqt speed change karke bend hoti hai, isliye underwater position shifted dikhti hai.

### 20. `hg_v3_explanations_teaching_069`
- Category: `explanations_teaching` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Nitrogen atmosphere mein 78% hai par hum use direct kyun nahi use karte?
- Assistant: N2 gas bohot stable triple bond rakhti hai; plants aur humans ko nitrogen-fixing bacteria se converted nitrates/amino acids chahiye.

### 21. `hg_v3_explanations_teaching_070`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Archimedes principle ship ko float kaise karata hai?
- Assistant: Hollow steel ship apne weight se zyada volume water displace karta hai, isliye upward buoyant force ship ko upar rakhta hai.

### 22. `hg_v3_explanations_teaching_071`
- Category: `explanations_teaching` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Thermometer mein mercury ya alcohol rise kyun karta hai?
- Assistant: Temperature badhne par liquid expand hota hai aur narrow tube mein upar chadh ke exact reading show karta hai.

### 23. `hg_v3_explanations_teaching_072`
- Category: `explanations_teaching` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Evaporation aur boiling mein difference?
- Assistant: Evaporation sirf surface pe kisi bhi temperature pe dheere hota hai (e.g., clothes drying); boiling poore liquid mein fixed boiling point pe hota hai.

### 24. `hg_v3_explanations_teaching_073`
- Category: `explanations_teaching` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Photosynthesis ke liye sirf green leaves hi kyun kaam karti hain?
- Assistant: Chlorophyll pigment light absorb karne ke liye zaroori hai, aur wo green wavelength reflect karta hai isliye leaves green dikhti hain.

### 25. `hg_v3_explanations_teaching_074`
- Category: `explanations_teaching` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Supply chain disruption ka everyday example?
- Assistant: Agar ek port delay ho jaaye toh raw parts late pahunchte hain, jisse laptops ya cars ki delivery slow aur mehangi ho jaati hai.

### 26. `hg_v3_explanations_teaching_075`
- Category: `explanations_teaching` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Doppler effect ambulance siren mein kyun sunayi deta hai?
- Assistant: Paas aate waqt sound waves compress hoke high pitch lagti hain; door jaate waqt stretch hoke low pitch sunayi deti hain.

### 27. `hg_v3_explanations_teaching_076`
- Category: `explanations_teaching` | Words: `39` | Flags: `devanagari=NO, pii=NO`
- User: Black hole itna dense kyun hota hai ki light bhi escape na kare?
- Assistant: Massive collapsed star ka saara mass tiny region mein compress ho jaata hai, jisse escape velocity light speed se bhi zyada ho jaati hai.

### 28. `hg_v3_explanations_teaching_077`
- Category: `explanations_teaching` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Symbiosis ka cute nature example?
- Assistant: Bees ko flower se nectar milta hai aur flowers ko pollination milti hai — dono ko mutually benefit hota hai.

### 29. `hg_v3_explanations_teaching_078`
- Category: `explanations_teaching` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: pH scale 0 se 14 mein neutral point kaunsa hai?
- Assistant: pH 7 neutral hota hai (pure water). 7 se neeche acidic aur 7 se upar basic/alkaline.

### 30. `hg_v3_explanations_teaching_079`
- Category: `explanations_teaching` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Earth ka magnetic field compass ko north kyun dikhata hai?
- Assistant: Earth ka molten outer core dynamo effect se magnetic field banata hai, jiske saath compass ki light needle align ho jaati hai.

### 31. `hg_v3_explanations_teaching_080`
- Category: `explanations_teaching` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Calorie aur nutrition quality same cheez hai kya?
- Assistant: Nahi, calorie sirf energy count hai. 300 calories soda vs 300 calories oats mein fiber, protein aur vitamins ka massive difference hota hai.

### 32. `hg_v3_explanations_teaching_081`
- Category: `explanations_teaching` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Green tea aur normal black tea ek hi plant se aati hain kya?
- Assistant: Haan, Camellia sinensis se hi! Farq processing aur oxidation level ka hota hai.

### 33. `hg_v3_explanations_teaching_082`
- Category: `explanations_teaching` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Salt icy roads pe ice melt kyun karta hai?
- Assistant: Salt water ka freezing point neeche gira deta hai (freezing-point depression), isliye ice zero degree pe liquid ban jaati hai.

### 34. `hg_v3_explanations_teaching_083`
- Category: `explanations_teaching` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Cloud seeding artificial rain kaise try karti hai?
- Assistant: Silver iodide jaise tiny particles clouds mein release kiye jaate hain taaki moisture unpe condense hoke heavier droplets banaye.

### 35. `hg_v3_explanations_teaching_084`
- Category: `explanations_teaching` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Voltage aur current mein pipe analogy?
- Assistant: Voltage water pressure jaisa hai jo push deta hai, aur current actual water flow rate jaisa hai jo pipe se guzarta hai.

### 36. `hg_v3_explanations_teaching_085`
- Category: `explanations_teaching` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Greenhouse glass warm kyun rehta hai?
- Assistant: Shortwave sunlight glass se andar aa jaati hai, par surfaces se emitted longwave infrared heat trapped reh jaati hai.

### 37. `hg_v3_explanations_teaching_086`
- Category: `explanations_teaching` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Yeast bread ko fluffy kaise banata hai?
- Assistant: Yeast sugar digest karke CO2 gas bubbles release karta hai, jo dough ke gluten network mein trap hoke bake hone pe fluffiness dete hain.

### 38. `hg_v3_explanations_teaching_087`
- Category: `explanations_teaching` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Light year time ka unit hai ya distance ka?
- Assistant: Distance ka! Ek saal mein light vacuum mein jitna distance travel karti hai (~9.46 trillion km).

### 39. `hg_v3_explanations_teaching_088`
- Category: `explanations_teaching` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Friction sliding se zyada rolling mein kam kyun hota hai?
- Assistant: Rolling contact area chhota hota hai aur surface interlock resistance kam hoti hai, isliye wheels heavy loads easily move karte hain.

### 40. `hg_v3_explanations_teaching_089`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Ozone bad ground level pe aur good stratosphere mein kyun hai?
- Assistant: Upar wo UV rays block karta hai; neeche ground pe smog ka part banke lungs irritate karta hai.

### 41. `hg_v3_explanations_teaching_090`
- Category: `explanations_teaching` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Solar flare radio signals ko disturb kaise kar sakta hai?
- Assistant: Charged particles Earth ke ionosphere ko alter karte hain, jisse HF radio aur satellite signals interfere ho sakte hain.

### 42. `hg_v3_explanations_teaching_091`
- Category: `explanations_teaching` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Hibernation animals ko winter survive karne mein kaise help karta hai?
- Assistant: Body temperature aur metabolic rate drastically kam karke wo stored fat se mahinon bina food ke nikaal lete hain.

### 43. `hg_v3_explanations_teaching_092`
- Category: `explanations_teaching` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Rusting actually kya chemical reaction hai?
- Assistant: Iron oxygen aur moisture ke presence mein oxidize hoke hydrated iron oxide (reddish-brown rust) banata hai.

### 44. `hg_v3_explanations_teaching_093`
- Category: `explanations_teaching` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Fossil fuels itne time mein kyun bante hain?
- Assistant: Crores of years ke high pressure aur heat ne ancient buried plants aur marine organisms ko coal, oil aur gas mein transform kiya.

### 45. `hg_v3_explanations_teaching_094`
- Category: `explanations_teaching` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Sonar bats aur submarines mein kaise use hota hai?
- Assistant: High-frequency sound waves bhejke echo return time measure karte hain, jisse obstacle ka exact distance pata chalta hai.

### 46. `hg_v3_explanations_teaching_095`
- Category: `explanations_teaching` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Carbon dating archaeology mein kya batati hai?
- Assistant: Organic remains mein radioactive Carbon-14 decay ratio measure karke approximate age (up to ~50,000 years) estimate hoti hai.

### 47. `hg_v3_explanations_teaching_096`
- Category: `explanations_teaching` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Sublimation ka simple home example?
- Assistant: Naphthalene balls ya dry ice seedha solid se gas ban jaate hain bina liquid phase mein aaye.

### 48. `hg_v3_explanations_teaching_097`
- Category: `explanations_teaching` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Antibody aur antigen mein kya difference hai?
- Assistant: Antigen invader ka marker tag hai; antibody immune system ka custom protein hai jo uss tag ko recognize karke lock kar leta hai.

### 49. `hg_v3_explanations_teaching_098`
- Category: `explanations_teaching` | Words: `37` | Flags: `devanagari=NO, pii=NO`
- User: Mirage desert ya hot road pe paani jaisa kyun dikhta hai?
- Assistant: Hot ground ke paas air less dense hoti hai; sky se aati light bend (total internal reflection) hoke paani ka reflection illusion banati hai.

### 50. `hg_v3_explanations_teaching_099`
- Category: `explanations_teaching` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Gravity zero hoti hai kya space station (ISS) mein?
- Assistant: Nahi, wahan ~90% Earth gravity hoti hai! Astronauts weightless feel karte hain kyunki station Earth ke around continuous free-fall orbit mein hai.
