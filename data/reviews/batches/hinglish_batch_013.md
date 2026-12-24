# Hinglish Human-Review Batch: hinglish_batch_013

Records in this batch: **100**
Cumulative progress before batch: approved=491 | rejected=0 | needs_revision=108 | pending=400 | total=999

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

### 01. `hg_v3_tech_programming_100`
- Category: `tech_programming` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Small synthetic tests real training se pehle kyun chalate hain?
- Assistant: Shape mismatches, NaN losses, checkpoint bugs aur data leakage minutes mein pakde jaate hain GPU cost lagne se pehle.

### 02. `hg_v3_shopping_money_001`
- Category: `shopping_money` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Monthly budget har baar 20 tarikh tak khatam ho jaata hai.
- Assistant: 3 buckets bana le: fixed needs, planned savings (salary aate hi alag), aur remaining flexible spending. Daily expense 1 min log kar.

### 03. `hg_v3_shopping_money_002`
- Category: `shopping_money` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Online sale mein 70% OFF dekhke impulse buy ho jaata hai.
- Assistant: 24-hour rule follow kar — cart mein daal ke band kar de. Agle din bhi genuinely zaroorat lage tabhi checkout kar.

### 04. `hg_v3_shopping_money_003`
- Category: `shopping_money` | Words: `42` | Flags: `devanagari=NO, pii=NO`
- User: UPI payment fail ho gaya par account se paise kat gaye.
- Assistant: Screen shot aur UTR/transaction ID save rakh. Mostly T+1 to T+3 working days mein auto-reverse hota hai; na ho toh app support ticket raise kar.

### 05. `hg_v3_shopping_money_004`
- Category: `shopping_money` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Friend ke saath trip ka bill split karte waqt confusion ho raha hai.
- Assistant: Ek shared expense tracker mein har receipt real-time daalo aur end mein single net settlement karo.

### 06. `hg_v3_shopping_money_005`
- Category: `shopping_money` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Zero-cost EMI genuinely free hoti hai kya?
- Assistant: Processing fee, GST on interest component, aur lost instant-discount zaroor compare kar — total payable amount check karna.

### 07. `hg_v3_shopping_money_006`
- Category: `shopping_money` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Second-hand laptop khareedte waqt kya check karoon?
- Assistant: Battery cycle health, keyboard/trackpad, dead pixels, ports, SSD health, hinges, thermal fan noise, aur original invoice/ownership proof.

### 08. `hg_v3_shopping_money_007`
- Category: `shopping_money` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Delivery app pe food bill cart total se ₹120 zyada aa raha hai.
- Assistant: Packaging charge, platform fee, GST aur surge delivery fee add ho jaati hain — direct pickup ya cook option compare kar.

### 09. `hg_v3_shopping_money_008`
- Category: `shopping_money` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Subscription bhool ke auto-renew ho jaati hain har month.
- Assistant: Bank/app autopay list monthly ek baar check kar aur jo service 30 days se use nahi hui use cancel kar.

### 10. `hg_v3_shopping_money_009`
- Category: `shopping_money` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Emergency fund kitna hona chahiye beginner ke liye?
- Assistant: Ideally 3 se 6 mahine ke essential living expenses liquid savings mein rakho taaki sudden crisis mein debt na lena pade.

### 11. `hg_v3_shopping_money_010`
- Category: `shopping_money` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Warranty card aur bill hamesha gum ho jaate hain.
- Assistant: Purchase ke din hi bill ki photo click karke 'Receipts' cloud folder mein date + product name se save kar de.

### 12. `hg_v3_shopping_money_011`
- Category: `shopping_money` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Grocery shopping mein unnecessary snacks aa jaate hain.
- Assistant: Khali pet kabhi grocery store mat ja aur pre-written list strictly follow kar.

### 13. `hg_v3_shopping_money_012`
- Category: `shopping_money` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Cashback offer ke chakkar mein zyada kharch ho raha hai.
- Assistant: Discount sirf tab saving hai jab wo cheez tu pehle se khareedne wala tha; extra spend cashback justify nahi karta.

### 14. `hg_v3_shopping_money_013`
- Category: `shopping_money` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Online electronics order mein damaged item aa gaya.
- Assistant: High-value orders ka continuous unboxing video record kar aur return window ke andar turant claim file kar.

### 15. `hg_v3_shopping_money_014`
- Category: `shopping_money` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Bulk buying sasta padta hai kya hamesha?
- Assistant: Sirf non-perishables (rice, soap, oil) pe jinka expiry long ho aur storage safe ho; perishables waste hone pe mehenge padte hain.

### 16. `hg_v3_shopping_money_015`
- Category: `shopping_money` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Monthly rent + utilities income ka kitna % hona chahiye?
- Assistant: General rule of thumb hai ~30% tak comfortable rehta hai, metro cities mein thoda flexible par baaki savings adjust karni padti hai.

### 17. `hg_v3_shopping_money_016`
- Category: `shopping_money` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Cheap phone charger ₹150 wala lena safe hai kya?
- Assistant: Avoid kar — poor voltage regulation battery damage aur overheating risk create karti hai; certified original/reputed brand le.

### 18. `hg_v3_shopping_money_017`
- Category: `shopping_money` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: UPI QR scan karte waqt scam se kaise bachein?
- Assistant: Yaad rakh: paise **receive** karne ke liye kabhi PIN enter nahi karna padta! Receiver name aur amount double-check kar.

### 19. `hg_v3_shopping_money_018`
- Category: `shopping_money` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Festive sale mein purana model vs naya launch?
- Assistant: Spec jump check kar — agar 10% minor tweak hai toh last-gen discounted model kaafi better value deta hai.

### 20. `hg_v3_shopping_money_019`
- Category: `shopping_money` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Credit card bill minimum due bharna theek hai kya?
- Assistant: Bilkul nahi — remaining balance pe very high interest lagta hai. Hamesha **total due** time pe pay kar.

### 21. `hg_v3_shopping_money_020`
- Category: `shopping_money` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Return policy padhna kyun zaroori hai checkout se pehle?
- Assistant: Kayi sites 'replacement only' ya 'non-returnable' rakhti hain; size/fit errors pe paisa phas sakta hai.

### 22. `hg_v3_shopping_money_021`
- Category: `shopping_money` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Salary aate hi pehla financial step kya hona chahiye?
- Assistant: Bills + auto-savings pehle alag kar; jo bache usi se guilt-free monthly spending plan kar.

### 23. `hg_v3_shopping_money_022`
- Category: `shopping_money` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Fake review website pe kaise pehchanein?
- Assistant: Generic one-line praise, same-day burst timestamps aur verified-purchase badge missing hona red flags hain; balanced 3-star reviews bhi padh.

### 24. `hg_v3_shopping_money_023`
- Category: `shopping_money` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Local kirana store vs quick-commerce app?
- Assistant: Daily emergency mein app fast hai; routine monthly ration mein kirana/wholesale aksar delivery fees bachake sasta padta hai.

### 25. `hg_v3_shopping_money_024`
- Category: `shopping_money` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Refund 7 din baad bhi bank mein nahi aaya.
- Assistant: ARN (Acquirer Reference Number) merchant se maang aur apne bank support ko share karke trace karwa.

### 26. `hg_v3_shopping_money_025`
- Category: `shopping_money` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Two similar shoes mein ₹2000 ka price gap hai, kaise choose karoon?
- Assistant: Cost-per-wear soch — agar roz pehenna hai toh durable comfortable pair long term sasta aur better padta hai.

### 27. `hg_v3_shopping_money_026`
- Category: `shopping_money` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Gym annual membership le loon discount mein?
- Assistant: Pehle 1 month trial dekh ki tu genuinely consistent jaata hai ya nahi — unused annual pass sabse mehenga hota hai.

### 28. `hg_v3_shopping_money_027`
- Category: `shopping_money` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Online ticket book karte waqt convenience fee kaise kam karein?
- Assistant: Official carrier/operator app compare kar aur unnecessary paid add-ons/insurance unchecked check kar.

### 29. `hg_v3_shopping_money_028`
- Category: `shopping_money` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Bill splitting app ke bina roommate finance clean kaise rakhein?
- Assistant: Simple shared Google Sheet with columns: Date, Item, Paid By, Split; Sunday evening settle.

### 30. `hg_v3_shopping_money_029`
- Category: `shopping_money` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Price tracker extension sale se pehle kyun helpful hai?
- Assistant: Dikhta hai ki seller ne sale ke pehle MRP spike karke fake discount toh nahi dikhaya.

### 31. `hg_v3_shopping_money_030`
- Category: `shopping_money` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Used books offline bazaar se lena vs new?
- Assistant: Fiction aur standard textbooks used condition mein half price mil jaate hain; pages missing/annotations check kar lena.

### 32. `hg_v3_shopping_money_031`
- Category: `shopping_money` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Bank SMS alert 'KYC expired click link' aaya hai.
- Assistant: Classic phishing! Link bilkul mat khol, directly bank official app ya branch se verify kar.

### 33. `hg_v3_shopping_money_032`
- Category: `shopping_money` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Freelance client se payment safe kaise karein?
- Assistant: Clear written scope, milestone split (e.g. 50% upfront, 50% delivery), aur proper invoice date maintain kar.

### 34. `hg_v3_shopping_money_033`
- Category: `shopping_money` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Monthly electricity bill summer mein double aa gaya.
- Assistant: AC ko 24-26°C pe chala with ceiling fan, filters clean rakh aur unused stand-by chargers unplug kar.

### 35. `hg_v3_shopping_money_034`
- Category: `shopping_money` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Online clothes size har brand mein alag kyun hota hai?
- Assistant: Standard sizing fixed nahi hai; chest/waist inches mein apna measurement note rakh aur brand size chart follow kar.

### 36. `hg_v3_shopping_money_035`
- Category: `shopping_money` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Small daily coffee ₹150 spend month mein kitna banta hai?
- Assistant: 30 days = ₹4,500/month (~₹54,000/year)! Occasional treat best hai, daily ke liye home brew wallet-friendly.

### 37. `hg_v3_shopping_money_036`
- Category: `shopping_money` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Extended warranty laptop pe worth it hai kya?
- Assistant: High-end thin laptops aur heavy daily travel mein helpful hoti hai; cheap low-risk accessories pe skip kar sakta hai.

### 38. `hg_v3_shopping_money_037`
- Category: `shopping_money` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Cash vs digital payment budget control mein kya better hai?
- Assistant: Digital auto-tracks history cleanly; cash physical friction deta hai jisse impulse spending psychologically kam feel hoti hai.

### 39. `hg_v3_shopping_money_038`
- Category: `shopping_money` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Grocery fruits fresh aur budget mein kaise lein?
- Assistant: Seasonal local produce choose kar — nutrition better, taste fresh aur off-season imports se half price.

### 40. `hg_v3_shopping_money_039`
- Category: `shopping_money` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Hidden free-trial charge se kaise bachein?
- Assistant: Trial start karte hi calendar reminder 2 din pehle set kar cancel karne ke liye.

### 41. `hg_v3_shopping_money_040`
- Category: `shopping_money` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Group gift purchase mein paisa collect karna mushkil ho raha hai.
- Assistant: Deadline aur fixed per-head amount announce kar; sirf confirmed payers ke budget ke andar gift finalize kar.

### 42. `hg_v3_shopping_money_041`
- Category: `shopping_money` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Refurbished phone lene se pehle checklist?
- Assistant: Grade rating, battery health %, IMEI clean check, warranty period (min 6 months) aur return window.

### 43. `hg_v3_shopping_money_042`
- Category: `shopping_money` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Cab surge pricing rain mein 2.5× dikha raha hai.
- Assistant: 10-15 min wait kar, pickup point main road shift kar, ya metro/bus option compare kar.

### 44. `hg_v3_shopping_money_043`
- Category: `shopping_money` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Family budget discussion stressful kyun lagta hai?
- Assistant: Blame ki jagah shared goals (travel, emergency safety, education) pe baat karoge toh planning collaborative banti hai.

### 45. `hg_v3_shopping_money_044`
- Category: `shopping_money` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Online grocery app pe minimum order ke liye random items daal raha hoon.
- Assistant: Isse fake savings hoti hain; dry staples (dal, oats, tea) jo sach mein use hon wahi add kar.

### 46. `hg_v3_shopping_money_045`
- Category: `shopping_money` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Coupon code apply karke bhi discount nahi laga.
- Assistant: Min cart value, specific bank card, ya first-user T&C check kar — aksar hidden conditions hoti hain.

### 47. `hg_v3_shopping_money_046`
- Category: `shopping_money` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Home printer khareedoon ya local shop se print karwaun?
- Assistant: Agar monthly 30 pages se kam ho toh local shop sasta hai; printer ink dry hone ka maintenance alag hota hai.

### 48. `hg_v3_shopping_money_047`
- Category: `shopping_money` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Digital receipt SMS delete kar diya aur warranty claim karna hai.
- Assistant: Merchant store phone number ya card statement transaction lookup se duplicate invoice nikaal sakta hai.

### 49. `hg_v3_shopping_money_048`
- Category: `shopping_money` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Impulse online food order late night kaise rokein?
- Assistant: Quick backup snacks ghar pe rakh (eggs, bread, oats, fruits) aur app logout/notification off rakh.

### 50. `hg_v3_shopping_money_049`
- Category: `shopping_money` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Travel pass monthly commute pe kitna bachaata hai?
- Assistant: Agar week mein 4+ days same route hai toh daily tickets ke comparison mein usually 15-30% saving hoti hai.

### 51. `hg_v3_shopping_money_050`
- Category: `shopping_money` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Product price compare karte waqt shipping aur tax add karna kyun zaroori hai?
- Assistant: Headline low price checkout pe shipping add hoke competitor se mehenga nikal sakta hai.

### 52. `hg_v3_shopping_money_051`
- Category: `shopping_money` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Second-hand bike khareedne se pehle legal check?
- Assistant: RC book, engine/chassis match, pending challans, insurance validity, aur Form 29/30 transfer paperwork verify kar.

### 53. `hg_v3_shopping_money_052`
- Category: `shopping_money` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Annual vs monthly software plan kab lein?
- Assistant: Monthly tab tak jab tak 2 months use karke value confirm na ho; daily essential tool ho tabhi annual discount lo.

### 54. `hg_v3_shopping_money_053`
- Category: `shopping_money` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Phone screen repair local shop vs official centre?
- Assistant: Original display warranty aur water-resistance ke liye official safer; old backup phone pe budget local option theek.

### 55. `hg_v3_shopping_money_054`
- Category: `shopping_money` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Kitchen grocery wastage kam karne ka easy tareeka?
- Assistant: FIFO follow kar (First In First Out) — purani sabzi front pe rakh aur weekly meal plan check kar.

### 56. `hg_v3_shopping_money_055`
- Category: `shopping_money` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Online course paid khareedoon ya free resources se start karoon?
- Assistant: Pehle free official docs + reputable tutorials try kar; structured paid course sirf clear gap fill karne ke liye lo.

### 57. `hg_v3_shopping_money_056`
- Category: `shopping_money` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Salary hike ke baad lifestyle inflation kaise rokein?
- Assistant: Hike ka kam se kam 50% automatic savings/goals mein route kar, baaki enjoy karne ke liye rakh.

### 58. `hg_v3_shopping_money_057`
- Category: `shopping_money` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Cash-on-delivery vs prepaid safety?
- Assistant: New unknown site ho toh COD safer; reputed verified marketplace pe prepaid discounts + fast refund MIL jaate hain.

### 59. `hg_v3_shopping_money_058`
- Category: `shopping_money` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Debit card online auto-debit scam alert?
- Assistant: International/online card limits app mein low rakho aur zero-use cards temporarily freeze kar.

### 60. `hg_v3_shopping_money_059`
- Category: `shopping_money` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Appliance energy star rating (3-star vs 5-star) kab worth hai?
- Assistant: AC aur fridge jo roz lambe hours chalte hain unpe 5-star electricity bills se extra cost recover kar leta hai.

### 61. `hg_v3_shopping_money_060`
- Category: `shopping_money` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Shared Wi-Fi bill roommate ke jaane ke baad kaise handle karein?
- Assistant: Move-out date ke hisaab se pro-rata days split calculate kar aur router deposit settle kar.

### 62. `hg_v3_shopping_money_061`
- Category: `shopping_money` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Festival gifting budget control mein kaise rakhein?
- Assistant: Advance gift list aur fixed per-person cap set kar; thoughtful useful gifts pricey showpieces se better lagte hain.

### 63. `hg_v3_shopping_money_062`
- Category: `shopping_money` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: UPI lite small transactions ke liye handy hai kya?
- Assistant: Haan, chhote payments PIN ke bina fast ho jaate hain aur main bank statement cluttered nahi hoti.

### 64. `hg_v3_shopping_money_063`
- Category: `shopping_money` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Fake discount countdown timers pe react na kaise karein?
- Assistant: Genuine sellers ki price history steady hoti hai; urgency banners marketing nudge hote hain.

### 65. `hg_v3_shopping_money_064`
- Category: `shopping_money` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Water bottle ya coffee tumbler carry karne se kitni saving?
- Assistant: Bahar roz ₹40-150 bach jaate hain aur single-use plastic waste bhi kam hota hai.

### 66. `hg_v3_shopping_money_065`
- Category: `shopping_money` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Online review mein sirf 5-star photos kyun distrust karein?
- Assistant: Promotional giveaways ya paid reviews inflate kar sakte hain; detailed long-term usage reviews zyada authentic hote hain.

### 67. `hg_v3_shopping_money_066`
- Category: `shopping_money` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Clothing care label padhna kyun paisa bachata hai?
- Assistant: Correct wash temperature aur dry instructions kapdon ko shrink/fade hone se bachake life double karte hain.

### 68. `hg_v3_shopping_money_067`
- Category: `shopping_money` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Mobile recharge plan choose karte waqt kya check karoon?
- Assistant: Actual monthly data usage dekh — Wi-Fi pe ho toh overpaying high-GB daily plan ki zaroorat nahi.

### 69. `hg_v3_shopping_money_068`
- Category: `shopping_money` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Repair vs replace rule electronics pe?
- Assistant: Agar repair cost new product ke 50% se zyada ho aur device already 3-4+ yrs old ho, toh upgrade smarter hota hai.

### 70. `hg_v3_shopping_money_069`
- Category: `shopping_money` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Student bank account mein minimum balance fine kaise bachein?
- Assistant: Zero-balance savings account options check kar aur SMS/email balance alerts active rakh.

### 71. `hg_v3_shopping_money_070`
- Category: `shopping_money` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Online flight ticket booking mein flexible dates kyun sasta padti hain?
- Assistant: Mid-week (Tue/Wed) non-peak hours aksar weekend flights se 20-35% saste hote hain.

### 72. `hg_v3_shopping_money_071`
- Category: `shopping_money` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Home wifi router buy karein ya ISP rental lein?
- Assistant: Agar long-term stay hai toh own quality dual-band router rental cost 12-18 months mein recover kar leta hai.

### 73. `hg_v3_shopping_money_072`
- Category: `shopping_money` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Second-hand furniture lene se pehle check?
- Assistant: Joint sturdiness, termite marks, moisture smell, cushion sagging aur transport cost add karke total value dekh.

### 74. `hg_v3_shopping_money_073`
- Category: `shopping_money` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Duplicate utility bill payment galti se ho gayi.
- Assistant: Usually extra credit next month bill mein auto-adjust hota hai; receipt save karke provider portal pe verify kar.

### 75. `hg_v3_shopping_money_074`
- Category: `shopping_money` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Sale wishlist strategy kaise banayein?
- Assistant: Year-round wishlist maintain kar with normal price note — sale aane pe sirf genuine drop wali items buy kar.

### 76. `hg_v3_shopping_money_075`
- Category: `shopping_money` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Splitting restaurant bill jab kisi ne sirf drink liya ho?
- Assistant: Itemized split fairer rehta hai heavy vs light orders ke beech; polite transparent calculation sabko comfortable rakhti hai.

### 77. `hg_v3_shopping_money_076`
- Category: `shopping_money` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: ATM cash withdrawal safe practice?
- Assistant: Keypad cover karke PIN daal, card slot loose toh nahi dekh, aur transaction slip/SMS verify kar.

### 78. `hg_v3_shopping_money_077`
- Category: `shopping_money` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Shoe sole repair vs new pair?
- Assistant: Agar upper leather/body solid hai toh cobbler sole glue/stitch ₹150-300 mein life months badha deta hai.

### 79. `hg_v3_shopping_money_078`
- Category: `shopping_money` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Online mattress trial policy ka benefit?
- Assistant: Comfort sirf showroom 5-min sit pe pata nahi chalta; 30-100 night home trial genuinely useful hota hai.

### 80. `hg_v3_shopping_money_079`
- Category: `shopping_money` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Small goal savings separate jar/bucket mein kyun rakhein?
- Assistant: Goal-linked buckets psychological clarity dete hain aur emergency money se mix nahi hote.

### 81. `hg_v3_shopping_money_080`
- Category: `shopping_money` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Laptop sleeves aur screen cloth mein worth buying?
- Assistant: Padded sleeve scratches aur minor bumps se mehenga repair bachati hai — total no-brainer investment.

### 82. `hg_v3_shopping_money_081`
- Category: `shopping_money` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Monthly mobile bills mein hidden VAS services kaise band karein?
- Assistant: Carrier app pe active add-ons check kar aur unused caller-tune/packs immediately deactivate kar.

### 83. `hg_v3_shopping_money_082`
- Category: `shopping_money` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Grocery freezer use karke paise kaise bachein?
- Assistant: Bread, peas, herbs aur portioned cooked gravy freeze karne se spoilage zero aur weekday cooking fast hoti hai.

### 84. `hg_v3_shopping_money_083`
- Category: `shopping_money` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Online shopping return pick-up proof kyun rakhein?
- Assistant: Pickup agent se confirmation SMS/app status immediately check kar taaki refund delay na ho.

### 85. `hg_v3_shopping_money_084`
- Category: `shopping_money` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Budget dinner hosting doston ke liye?
- Assistant: One-pot biryani/pav bhaji/pasta bar bana — tasty, filling, easy prep aur restaurant bill ke 1/3rd cost.

### 86. `hg_v3_shopping_money_085`
- Category: `shopping_money` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Insurance policy lete waqt fine print mein kya dekhein?
- Assistant: Exclusions, waiting period, deductible/co-pay %, claim settlement process aur renewal terms carefully padh.

### 87. `hg_v3_shopping_money_086`
- Category: `shopping_money` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Simple rule for borrowing money from friends?
- Assistant: Written clear amount aur exact return date fix rakh, aur time pe wapas karke trust preserve kar.

### 88. `hg_v3_shopping_money_087`
- Category: `shopping_money` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Price per gram/ml check karna supermarket mein kyun zaroori hai?
- Assistant: Bade packs aksar saste lagte hain par kabhi kabhi twin small packs same ya lower per-unit price pe hote hain.

### 89. `hg_v3_shopping_money_088`
- Category: `shopping_money` | Words: `22` | Flags: `devanagari=NO, pii=NO`
- User: Online tutoring/subscription cancel karne ke baad confirmation?
- Assistant: Cancellation screenshot aur email confirmation zaroor save rakho dispute proof ke liye.

### 90. `hg_v3_shopping_money_089`
- Category: `shopping_money` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Battery AA rechargeable vs disposable?
- Assistant: Frequent devices (mouse, remote, trimmer) ke liye rechargeable AA cells 1 saal mein cost recover karke waste kam karte hain.

### 91. `hg_v3_shopping_money_090`
- Category: `shopping_money` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Headphones foam earpads replace karne ka trick?
- Assistant: Replacement cushions online ₹200-500 mein mil jaate hain — brand new comfort bina naya headset khareede.

### 92. `hg_v3_shopping_money_091`
- Category: `shopping_money` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Travel luggage weigh at home kyun smart hai?
- Assistant: Airport excess baggage fees bahut heavy hoti hain; home scale check instant ₹2,000+ bacha sakta hai.

### 93. `hg_v3_shopping_money_092`
- Category: `shopping_money` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Online course certificate worth hai kya interview mein?
- Assistant: Certificate alone se zyada uss skill se bana working project aur strong explanation interviews mein count hota hai.

### 94. `hg_v3_shopping_money_093`
- Category: `shopping_money` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Simple rule for avoiding duplicate purchases?
- Assistant: Shopping se pehle pantry/wardrobe 1-minute photo click kar le taaki store mein exact inventory yaad rahe.

### 95. `hg_v3_shopping_money_094`
- Category: `shopping_money` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Group vacation flight booking ek saath vs alag?
- Assistant: Single seat price low dikhta hai par 5 seats ek PNR pe higher fare bucket trigger kar sakti hain — dono check kar.

### 96. `hg_v3_shopping_money_095`
- Category: `shopping_money` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Basic emergency cash ghar pe rakhna chahiye kya?
- Assistant: Haan, modest amount useful rehta hai network/UPI outage ya power cut situations ke liye.

### 97. `hg_v3_shopping_money_096`
- Category: `shopping_money` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Kitchen oil reuse safe hai kya?
- Assistant: Baar-baar high heat deep-fry oil degrade hoke unhealthy compounds banata hai; limited small batches best hain.

### 98. `hg_v3_shopping_money_097`
- Category: `shopping_money` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Smart thermostat/timer socket savings?
- Assistant: Water heater/geyser timer pe auto-off set karne se heavy accidental power bills ruk jaate hain.

### 99. `hg_v3_shopping_money_098`
- Category: `shopping_money` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Used phone camera check karne ka quick test?
- Assistant: Bright, indoor low-light, 1×/zoom focus shift aur dust spots plain white wall ke saamne test kar.

### 100. `hg_v3_shopping_money_099`
- Category: `shopping_money` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Digital declutter financial clarity kaise deta hai?
- Assistant: Single clean list of bank accounts, cards, insurance aur recurring bills tracking effortless bana deta hai.
