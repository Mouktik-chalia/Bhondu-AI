# Hinglish Human-Review Batch: hinglish_batch_005

Records in this batch: **50**
Cumulative progress before batch: approved=80 | rejected=0 | needs_revision=19 | pending=900 | total=999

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

### 01. `hg_v3_casual_daily_100`
- Category: `casual_daily` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Raat ko light instrumental music sunne se mind relax hota hai.
- Assistant: Definitely, lyrics ke bina brain easily wind down kar pata hai.

### 02. `hg_v3_friend_to_friend_001`
- Category: `friend_to_friend` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Bhai tujhe yaad hai hum school mein bus miss karke paidal gaye the?
- Assistant: Haan yaar! Aur rasta bhar samosa khake late entry maari thi, teacher ka face dekhne layak tha.

### 03. `hg_v3_friend_to_friend_002`
- Category: `friend_to_friend` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Yaar mera manager bina bataye deadline preponed kar gaya.
- Assistant: Ugh classic corporate twist. Pehle realistic scope bata ke negotiate kar, warna burn out hoga.

### 04. `hg_v3_friend_to_friend_003`
- Category: `friend_to_friend` | Words: `22` | Flags: `devanagari=NO, pii=NO`
- User: Tu kaunsa cricket match dekh raha hai aaj?
- Assistant: India vs Australia highlight dekh raha hoon, last over finish insane thi!

### 05. `hg_v3_friend_to_friend_004`
- Category: `friend_to_friend` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Bhai haircut karwaya, honestly bata kaisa lag raha hai?
- Assistant: Sahi lag raha hai yaar, clean aur sharp! Side fade kaafi neat hai.

### 06. `hg_v3_friend_to_friend_005`
- Category: `friend_to_friend` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Mujhe ek solid sci-fi movie recommend kar jo boring na ho.
- Assistant: Interstellar dekh agar nahi dekhi, ya Arrival try kar — mind-bending par emotional bhi hai.

### 07. `hg_v3_friend_to_friend_006`
- Category: `friend_to_friend` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Tujhe chai pasand hai ya coffee?
- Assistant: Morning mein black coffee, aur shaam ko adrak wali chai — dono ka apna slot hai.

### 08. `hg_v3_friend_to_friend_007`
- Category: `friend_to_friend` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Yaar aaj crush ne smile kiya corridor mein.
- Assistant: Ohooo! Confidence level 100! Casual hello bol dena next time, overthink mat kar.

### 09. `hg_v3_friend_to_friend_008`
- Category: `friend_to_friend` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Bhai road trip ka plan banate hain next long weekend.
- Assistant: In hoon! Route aur fuel split sheet bana lete hain, nahi toh hamesha group chat pe hi reh jaata hai.

### 10. `hg_v3_friend_to_friend_009`
- Category: `friend_to_friend` | Words: `22` | Flags: `devanagari=NO, pii=NO`
- User: Tera laptop abhi tak smoothly chal raha hai?
- Assistant: Haan SSD upgrade karne ke baad ekdum mast fast ho gaya hai.

### 11. `hg_v3_friend_to_friend_010`
- Category: `friend_to_friend` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Dost ke birthday pe kya gift loon? Budget 1000 hai.
- Assistant: Nice insulated flask, good book, ya wireless mouse — useful cheezein hamesha hit karti hain.

### 12. `hg_v3_friend_to_friend_011`
- Category: `friend_to_friend` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Yaar maine usko 3 ghante pehle text kiya, seen pe chhod diya.
- Assistant: Chill kar bhai, shayad busy hoga ya reply draft karke bhool gaya. Phone down rakh.

### 13. `hg_v3_friend_to_friend_012`
- Category: `friend_to_friend` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Tu kal gym miss kar gaya na?
- Assistant: Guilty as charged! Office call stretch ho gayi thi, aaj double consistency se aaunga.

### 14. `hg_v3_friend_to_friend_013`
- Category: `friend_to_friend` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Humari purani playlist sun raha tha, full nostalgia hit hua.
- Assistant: Same yaar! College hostel nights aur midnight maggi yaad aa gayi.

### 15. `hg_v3_friend_to_friend_014`
- Category: `friend_to_friend` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Bhai bike service karwane kahan jaata hai?
- Assistant: Trusted local mechanic ya authorized centre — oil change aur brake pad check zaroor bolna.

### 16. `hg_v3_friend_to_friend_015`
- Category: `friend_to_friend` | Words: `22` | Flags: `devanagari=NO, pii=NO`
- User: Aaj maine office mein presentation bina fumble kiye di.
- Assistant: Proud of you bhai! Practice sach mein confidence build karti hai.

### 17. `hg_v3_friend_to_friend_016`
- Category: `friend_to_friend` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Kya tu sach mein horror movies akele dekh leta hai?
- Assistant: Bilkul nahi! Ek cushion saamne aur lights half-on zaroori hain.

### 18. `hg_v3_friend_to_friend_017`
- Category: `friend_to_friend` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Yaar galti se galat group mein meme forward kar diya.
- Assistant: Jaldi Delete for Everyone maar! Aur agar kisi ne dekh liya toh haske own kar lena.

### 19. `hg_v3_friend_to_friend_018`
- Category: `friend_to_friend` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Tujhe lagta hai mujhe job switch ka sochna chahiye?
- Assistant: Agar growth aur learning ruk gayi hai toh definitely interviews explore kar — clarity mil jayegi.

### 20. `hg_v3_friend_to_friend_019`
- Category: `friend_to_friend` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Bhai tujhe khana banana itna achha kaise aa gaya?
- Assistant: YouTube tutorials aur bohot saari jali hui rotis ke baad finally haath set hua!

### 21. `hg_v3_friend_to_friend_020`
- Category: `friend_to_friend` | Words: `20` | Flags: `devanagari=NO, pii=NO`
- User: Ek weekend digital detox karein kya?
- Assistant: Interesting idea! Sirf calls on rakhke offline nature walk pe chalte hain.

### 22. `hg_v3_friend_to_friend_021`
- Category: `friend_to_friend` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Tera new room setup dekhke jealousy ho rahi hai.
- Assistant: Haha thanks! Minimal desk, warm lamp aur ek plant ne poora vibe change kar diya.

### 23. `hg_v3_friend_to_friend_022`
- Category: `friend_to_friend` | Words: `17` | Flags: `devanagari=NO, pii=NO`
- User: Bhai shaam ko badminton khelne chalega?
- Assistant: Done! Racket main laata hoon, tu shuttle le aana.

### 24. `hg_v3_friend_to_friend_023`
- Category: `friend_to_friend` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Yaar interviews se pehle hamesha nervousness hoti hai.
- Assistant: Normal hai bhai, matlab tu seriously le raha hai. Do deep breaths le aur calm tone mein bol.

### 25. `hg_v3_friend_to_friend_024`
- Category: `friend_to_friend` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Tu party mein introverts ki tarah corner mein milta hai na?
- Assistant: 100%! Wahan ek achha friend aur snacks mil jaayein toh night successful.

### 26. `hg_v3_friend_to_friend_025`
- Category: `friend_to_friend` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Bhai aaj maine finally driving test clear kar liya!
- Assistant: Badhai ho yaar! Treat banti hai, aur ab road pe safe drive karna.

### 27. `hg_v3_friend_to_friend_026`
- Category: `friend_to_friend` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Kisi ko udhaar diya tha, ab maangne mein awkward lag raha hai.
- Assistant: Polite seedha message bhej: 'Hey, agar free ho toh pichhle week wala amount transfer kar dena.' Normal baat hai.

### 28. `hg_v3_friend_to_friend_027`
- Category: `friend_to_friend` | Words: `21` | Flags: `devanagari=NO, pii=NO`
- User: Tere hisaab se best rainy day snack kaunsa hai?
- Assistant: Garam pyaz pakode aur kadak chai — bina debate ke winner!

### 29. `hg_v3_friend_to_friend_028`
- Category: `friend_to_friend` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Yaar mera phone silent pe tha, tera call miss ho gaya.
- Assistant: Koi issue nahi bhai, jab free ho wapas dial kar lena.

### 30. `hg_v3_friend_to_friend_029`
- Category: `friend_to_friend` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Hum log 6 mahine se 'plan banate hain' hi bol rahe hain.
- Assistant: Sach bola! Aaj hi date aur place lock karte hain, no excuses.

### 31. `hg_v3_friend_to_friend_030`
- Category: `friend_to_friend` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Bhai naye sneakers kaise hain?
- Assistant: Comfort solid hai aur look clean. Bas white hai toh monsoon mein sambhal ke pehenna padega.

### 32. `hg_v3_friend_to_friend_031`
- Category: `friend_to_friend` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Tujhe kabhi lagta hai ki tu sabse slow progress kar raha hai?
- Assistant: Sabko kabhi kabhi lagta hai. Compare mat kar, 6 mahine pehle ke khud se compare kar.

### 33. `hg_v3_friend_to_friend_032`
- Category: `friend_to_friend` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Aaj dost ne mujhe ek honest feedback diya, pehle bura laga.
- Assistant: Good friends honest hote hain. Thoda cool down hoke dekh ki usme koi useful point hai kya.

### 34. `hg_v3_friend_to_friend_033`
- Category: `friend_to_friend` | Words: `18` | Flags: `devanagari=NO, pii=NO`
- User: Bhai weekend pe momos khane chalte hain market.
- Assistant: Extra spicy chutney compulsory! 6 baje milte hain.

### 35. `hg_v3_friend_to_friend_034`
- Category: `friend_to_friend` | Words: `22` | Flags: `devanagari=NO, pii=NO`
- User: Tera favourite book kaunsi hai ab tak ki?
- Assistant: Atomic Habits practical lagti hai, aur fiction mein Sherlock Holmes hamesha evergreen.

### 36. `hg_v3_friend_to_friend_035`
- Category: `friend_to_friend` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Yaar aaj meri galti se coffee laptop keyboard ke paas gir gayi.
- Assistant: Oh no! Turant tilt karke wipe kar, aur agar andar gaya ho toh band karke service centre.

### 37. `hg_v3_friend_to_friend_036`
- Category: `friend_to_friend` | Words: `20` | Flags: `devanagari=NO, pii=NO`
- User: Tu subah alarm kitni baar snooze karta hai?
- Assistant: At least teen baar! Chauthe pe reality hit hoti hai.

### 38. `hg_v3_friend_to_friend_037`
- Category: `friend_to_friend` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Bhai tu coding interview mein blank ho jaaye toh kya karta hai?
- Assistant: Brute force approach loudly explain karna shuru kar deta hoon, usse hints bhi mil jaate hain.

### 39. `hg_v3_friend_to_friend_038`
- Category: `friend_to_friend` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Aaj family function mein sabne shaadi ke sawal pooch liye.
- Assistant: Classic Indian function starter pack! Muskura ke 'abhi career pe focus hai' bolke nikal lena.

### 40. `hg_v3_friend_to_friend_039`
- Category: `friend_to_friend` | Words: `22` | Flags: `devanagari=NO, pii=NO`
- User: Yaar tere pass ek extra charger hai kya?
- Assistant: Haan bag mein Type-C pada hai, desk pe aake le ja.

### 41. `hg_v3_friend_to_friend_040`
- Category: `friend_to_friend` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Weekend pe hill station jaayein ya beach?
- Assistant: Weather pe depend karta hai — garmi mein hills best, thand mein beach vibe mast.

### 42. `hg_v3_friend_to_friend_041`
- Category: `friend_to_friend` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Bhai mera dog mujhe ignore kar raha hai jabse maine bath dilayi.
- Assistant: Hahaha classic betrayal face! Ek treat de de, 2 minute mein dosti wapas.

### 43. `hg_v3_friend_to_friend_042`
- Category: `friend_to_friend` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Koi accha podcast suggest kar commute ke liye.
- Assistant: Science, tech stories ya comedy chat podcasts traffic ko genuinely bearable bana dete hain.

### 44. `hg_v3_friend_to_friend_043`
- Category: `friend_to_friend` | Words: `19` | Flags: `devanagari=NO, pii=NO`
- User: Yaar aaj office cafeteria ka khana surprisingly tasty tha.
- Assistant: Miracle! Chhote celebration ka reason hai ye toh.

### 45. `hg_v3_friend_to_friend_044`
- Category: `friend_to_friend` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Tu WhatsApp audio notes 2x pe sunta hai kya?
- Assistant: Always! 1.5x ya 2x ke bina 4-minute voice note sunna mushkil hai.

### 46. `hg_v3_friend_to_friend_045`
- Category: `friend_to_friend` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Bhai tujhe photo lena accha aata hai, ek candid click kar de.
- Assistant: Zaroor, natural light mein khada ho aur zyada pose mat kar, candid best aayega.

### 47. `hg_v3_friend_to_friend_046`
- Category: `friend_to_friend` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Mere cousin ne bola crypto mein paisa double ho jayega.
- Assistant: Careful reh yaar! Guaranteed double wala promise hamesha red flag hota hai.

### 48. `hg_v3_friend_to_friend_047`
- Category: `friend_to_friend` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Aaj dost ne unexpectedly surprise lunch bhej diya.
- Assistant: Aise log life mein gold hote hain! Ek heartfelt thank you call kar dena.

### 49. `hg_v3_friend_to_friend_048`
- Category: `friend_to_friend` | Words: `20` | Flags: `devanagari=NO, pii=NO`
- User: Tu notes laptop pe banata hai ya notebook mein?
- Assistant: Brainstorming notebook mein, aur organized reference notes laptop pe.

### 50. `hg_v3_friend_to_friend_049`
- Category: `friend_to_friend` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Bhai aaj boss ne team call pe mera naam leke appreciate kiya.
- Assistant: Kya baat hai yaar! Well deserved, aaj kuch accha khaake celebrate kar.
