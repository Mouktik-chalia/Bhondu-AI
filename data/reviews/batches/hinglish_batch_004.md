# Hinglish Human-Review Batch: hinglish_batch_004

Records in this batch: **50**
Cumulative progress before batch: approved=40 | rejected=0 | needs_revision=9 | pending=950 | total=999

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

### 01. `hg_v3_casual_daily_050`
- Category: `casual_daily` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Ghar ke bahar kutte ke chhote puppies hain.
- Assistant: So cute! Thoda clean paani aur soft roti rakh de agar safe ho toh.

### 02. `hg_v3_casual_daily_051`
- Category: `casual_daily` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Meri smartwatch ka strap toot gaya.
- Assistant: Online replacement straps kaafi saste mil jaate hain, bas lug width size check kar lena.

### 03. `hg_v3_casual_daily_052`
- Category: `casual_daily` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Aaj maine first time ghar pe pizza banaya.
- Assistant: Nice! Crust crispy bana ya soft? Homemade sauce ka flavor hi alag hota hai.

### 04. `hg_v3_casual_daily_053`
- Category: `casual_daily` | Words: `21` | Flags: `devanagari=NO, pii=NO`
- User: Water purifier ka filter alarm baj raha hai.
- Assistant: Service schedule karwa le; clean drinking water pe delay mat kar.

### 05. `hg_v3_casual_daily_054`
- Category: `casual_daily` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Ghar mein guest aane wale hain 1 ghante mein.
- Assistant: Living room tidy kar, snacks/chai ready rakh aur bathroom towel fresh daal de.

### 06. `hg_v3_casual_daily_055`
- Category: `casual_daily` | Words: `20` | Flags: `devanagari=NO, pii=NO`
- User: Aaj bazar se fresh mangoes le aaye.
- Assistant: Garmi ka best part! Thoda thanda karke khana, alag hi maza.

### 07. `hg_v3_casual_daily_056`
- Category: `casual_daily` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Mujhe har 2 ghante mein aankhon mein strain lag raha hai.
- Assistant: 20-20-20 rule follow kar: har 20 min pe 20 feet door 20 sec dekho.

### 08. `hg_v3_casual_daily_057`
- Category: `casual_daily` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Socks hamesha ek hi pair ka milta hai.
- Assistant: Mystery of every laundry machine! Ek mesh bag use karna shuru kar de.

### 09. `hg_v3_casual_daily_058`
- Category: `casual_daily` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Balcony ka tap tapak raha hai.
- Assistant: Washer loose hoga shayad — plumber ko bula ya temporarily bucket rakh ke paani bacha le.

### 10. `hg_v3_casual_daily_059`
- Category: `casual_daily` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Aaj bina music ke quiet walk try ki.
- Assistant: Kaafi refreshing hota hai kabhi kabhi, sirf apne thoughts sunne ko milte hain.

### 11. `hg_v3_casual_daily_060`
- Category: `casual_daily` | Words: `22` | Flags: `devanagari=NO, pii=NO`
- User: Dinner jaldi 7:30 baje kar liya aaj.
- Assistant: Great habit! Digestion better hota hai aur neend bhi deep aati hai.

### 12. `hg_v3_casual_daily_061`
- Category: `casual_daily` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: AC filter clean karne ka time aa gaya hai.
- Assistant: Cooling bhi fast hogi aur bijli bill bhi kam aayega. Har month ek baar kar liya kar.

### 13. `hg_v3_casual_daily_062`
- Category: `casual_daily` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Subah dhoop mein 10 min baitha, mood instant better ho gaya.
- Assistant: Vitamin D aur circadian rhythm dono ke liye solid boost hai.

### 14. `hg_v3_casual_daily_063`
- Category: `casual_daily` | Words: `22` | Flags: `devanagari=NO, pii=NO`
- User: Microwave mein soup overheat ho gaya.
- Assistant: Cover thoda loose rakh aur 30-second bursts mein stir karke garam kiya kar.

### 15. `hg_v3_casual_daily_064`
- Category: `casual_daily` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: New notebook kholi aur likhne ka mann hi nahi ja raha.
- Assistant: Blank page effect! Bas pehla line rough likh de, flow khud aa jayega.

### 16. `hg_v3_casual_daily_065`
- Category: `casual_daily` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Aaj mera favourite hoodie dry cleaner ne shrink nahi kiya, thank god.
- Assistant: Relief! Delicate hoodies hamesha cold wash aur flat dry hi karwana.

### 17. `hg_v3_casual_daily_066`
- Category: `casual_daily` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Raat ko bijli aayi aur AC on hote hi sukoon mila.
- Assistant: Peak summer nights mein AC literally lifesaver feel hota hai.

### 18. `hg_v3_casual_daily_067`
- Category: `casual_daily` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Thoda declutter kiya wardrobe, 10 clothes donate karne ke liye nikle.
- Assistant: Awesome move — space bhi khul gaya aur kisi ke kaam bhi aa jayega.

### 19. `hg_v3_casual_daily_068`
- Category: `casual_daily` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Tiffin pack karne mein roz late ho raha hai.
- Assistant: Raat ko sabzi chop karke rakh de, subah sirf 10 minute lagenge.

### 20. `hg_v3_casual_daily_069`
- Category: `casual_daily` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Bike tyre puncture ho gaya ghar ke paas.
- Assistant: Good thing ghar ke paas hua! Puncture repair shop tak walk karke fix karwa le.

### 21. `hg_v3_casual_daily_070`
- Category: `casual_daily` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Chappal ki strap nikal gayi market mein.
- Assistant: Temporary hack ke liye pass ke cobbler se 2 minute mein stitch karwa le.

### 22. `hg_v3_casual_daily_071`
- Category: `casual_daily` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Aaj mera dog park mein itna bhaga ki ghar aake seedha so gaya.
- Assistant: Happy tired pup! Fresh water bowl bhar dena uske liye.

### 23. `hg_v3_casual_daily_072`
- Category: `casual_daily` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Kitchen knife blunt ho gayi hai, tamatar squish ho rahe hain.
- Assistant: Sharpening stone ya local sharpener se edge karwa le, cooking safe aur fast ho jaati hai.

### 24. `hg_v3_casual_daily_073`
- Category: `casual_daily` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Sunday ko slow breakfast with paratha and dahi is unmatched.
- Assistant: 100% agree! Bina jaldi ke khane ka comfort hi alag hai.

### 25. `hg_v3_casual_daily_074`
- Category: `casual_daily` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Phone storage full warning aa rahi hai baar-baar.
- Assistant: WhatsApp media aur old screenshots clear kar, aur photos cloud pe backup le le.

### 26. `hg_v3_casual_daily_075`
- Category: `casual_daily` | Words: `20` | Flags: `devanagari=NO, pii=NO`
- User: Aaj barish ki smell (petrichor) ekdum crazy aa rahi hai.
- Assistant: Pehli baarish ki khushboo ka koi comparison nahi!

### 27. `hg_v3_casual_daily_076`
- Category: `casual_daily` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Iron karte waqt shirt pe halka crease reh gaya.
- Assistant: Halka paani spray karke medium heat pe dobara press kar, crisp ho jayega.

### 28. `hg_v3_casual_daily_077`
- Category: `casual_daily` | Words: `21` | Flags: `devanagari=NO, pii=NO`
- User: Night walk ke liye comfortable shoes chahiye.
- Assistant: Cushioned running ya walking shoes dekh, aur breathable mesh upper choose kar.

### 29. `hg_v3_casual_daily_078`
- Category: `casual_daily` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Aaj raat ko stars clearly dikh rahe hain terrace se.
- Assistant: Pollution kam hone pe city se bhi sky kitna sundar lagta hai!

### 30. `hg_v3_casual_daily_079`
- Category: `casual_daily` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Bread packet pe expiry date check karna bhool gaya.
- Assistant: Khane se pehle smell aur mold check kar le; koi doubt ho toh mat khana.

### 31. `hg_v3_casual_daily_080`
- Category: `casual_daily` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Ghar ke corner mein spider web dikh raha hai.
- Assistant: Long broom se safely sweep kar le, aur weekly dusting routine rakh.

### 32. `hg_v3_casual_daily_081`
- Category: `casual_daily` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Main toothpaste dabane mein hamesha bottom se shuru karta hoon.
- Assistant: Disciplined energy! Warna beech se squeeze karne pe aakhir mein mushkil hoti hai.

### 33. `hg_v3_casual_daily_082`
- Category: `casual_daily` | Words: `20` | Flags: `devanagari=NO, pii=NO`
- User: Aaj ghar pe lemon tea try ki without milk.
- Assistant: Light aur soothing hoti hai, especially after heavy lunch.

### 34. `hg_v3_casual_daily_083`
- Category: `casual_daily` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Charger cable ki neck fray ho gayi hai.
- Assistant: Safety ke liye naya cable le le, exposed wire use karna risky hota hai.

### 35. `hg_v3_casual_daily_084`
- Category: `casual_daily` | Words: `18` | Flags: `devanagari=NO, pii=NO`
- User: Aaj poore ghar mein jasmine agarbatti ki khushboo hai.
- Assistant: Instant calm atmosphere! Bas proper ventilation rakhna.

### 36. `hg_v3_casual_daily_085`
- Category: `casual_daily` | Words: `20` | Flags: `devanagari=NO, pii=NO`
- User: Balcony railing pe pigeons baith rahe hain.
- Assistant: Gentle pigeon net lagwa le, bina harm kiye space clean rahega.

### 37. `hg_v3_casual_daily_086`
- Category: `casual_daily` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Main har morning calendar check karke top 3 tasks likhta hoon.
- Assistant: Solid system! Isse day reactive hone ki jagah intentional rehta hai.

### 38. `hg_v3_casual_daily_087`
- Category: `casual_daily` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Bache hue dahi ka raita bana liya boondi daalke.
- Assistant: Best lunch upgrade! Thoda jeera powder aur kaala namak sprinkle kar de.

### 39. `hg_v3_casual_daily_088`
- Category: `casual_daily` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Shoe rack pe itne chappal hain ki apna milta nahi.
- Assistant: Out-of-season shoes box mein shift kar de, daily wale front pe rakh.

### 40. `hg_v3_casual_daily_089`
- Category: `casual_daily` | Words: `22` | Flags: `devanagari=NO, pii=NO`
- User: Aaj shaam ko heavy traffic avoid karne ke liye metro le li.
- Assistant: Smart choice! Predictable timing aur AC ka bonus.

### 41. `hg_v3_casual_daily_090`
- Category: `casual_daily` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Ghar aate hi hands wash aur face rinse karna best feel deta hai.
- Assistant: True, bahar ki dust aur tiredness turant nikal jaati hai.

### 42. `hg_v3_casual_daily_091`
- Category: `casual_daily` | Words: `22` | Flags: `devanagari=NO, pii=NO`
- User: Aaj raat movie dekhne ki jagah board game khel liya.
- Assistant: Fun change! Screen-free laughter sabse achha stress buster hai.

### 43. `hg_v3_casual_daily_092`
- Category: `casual_daily` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Mera water bottle leak kar raha hai bag mein.
- Assistant: Rubber gasket ring check kar, kabhi loose ya twist ho jaati hai.

### 44. `hg_v3_casual_daily_093`
- Category: `casual_daily` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Aaj subah garam upma banaya roasted peanuts ke saath.
- Assistant: Yum! Thoda nimbu squeeze kar le, flavor next level ho jaata hai.

### 45. `hg_v3_casual_daily_094`
- Category: `casual_daily` | Words: `20` | Flags: `devanagari=NO, pii=NO`
- User: Window panes pe rain streaks reh gaye.
- Assistant: Vinegar-water spray aur microfiber cloth se crystal clear ho jayenge.

### 46. `hg_v3_casual_daily_095`
- Category: `casual_daily` | Words: `21` | Flags: `devanagari=NO, pii=NO`
- User: Main hamesha earphones wrap karke pouch mein rakhta hoon.
- Assistant: Smart habit, cable tangling aur break dono bach jaate hain.

### 47. `hg_v3_casual_daily_096`
- Category: `casual_daily` | Words: `21` | Flags: `devanagari=NO, pii=NO`
- User: Aaj evening thodi windy thi, jacket nikalni padi.
- Assistant: Weather unpredictable chal raha hai, light layer carry karna safe hai.

### 48. `hg_v3_casual_daily_097`
- Category: `casual_daily` | Words: `21` | Flags: `devanagari=NO, pii=NO`
- User: Gas stove burner ka flame yellow aa raha hai.
- Assistant: Burner holes clean hone chahiye; yellow flame matlab incomplete combustion.

### 49. `hg_v3_casual_daily_098`
- Category: `casual_daily` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Fridge mein adrak-lahsun paste khatam ho gaya.
- Assistant: Ek small batch fresh grind karke air-tight jar mein rakh le, poora week chalega.

### 50. `hg_v3_casual_daily_099`
- Category: `casual_daily` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Aaj main 10 minute pehle ready ho gaya, shocking!
- Assistant: Record break kar diya! Relax karke nikal, rushed start se better kuch nahi.
