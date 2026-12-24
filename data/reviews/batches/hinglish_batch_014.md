# Hinglish Human-Review Batch: hinglish_batch_014

Records in this batch: **100**
Cumulative progress before batch: approved=574 | rejected=0 | needs_revision=125 | pending=300 | total=999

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

### 01. `hg_v3_shopping_money_100`
- Category: `shopping_money` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Sabse simple personal finance principle kya hai?
- Assistant: Income se kam kharch kar, high-interest debt avoid kar, emergency buffer bana, aur patience ke saath consistently save/learn kar.

### 02. `hg_v3_problem_solving_001`
- Category: `problem_solving` | Words: `37` | Flags: `devanagari=NO, pii=NO`
- User: Train miss ho gayi station pe, ab kya karoon?
- Assistant: Panic mat kar — immediately next local/express ya bus route check kar. Confirm kar ki arrival time se kisi important meeting ko pehle update bhej de.

### 03. `hg_v3_problem_solving_002`
- Category: `problem_solving` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Wi-Fi connected dikha raha hai par internet nahi chal raha.
- Assistant: Router restart kar, phone hotspot se isolate kar ki device issue hai ya ISP issue, aur DNS flush karke test kar.

### 04. `hg_v3_problem_solving_003`
- Category: `problem_solving` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Code mein bug sirf production pe aata hai, local pe nahi.
- Assistant: Env variables, dependency versions, data differences, aur timezone/OS line-ending mismatches sabse pehle compare kar.

### 05. `hg_v3_problem_solving_004`
- Category: `problem_solving` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Deadline bhool gaya tha aur 6 ghante bache hain.
- Assistant: Immediate honest triage: core mandatory parts pehle finish kar, extra polish skip kar, aur stakeholder ko realistic status bata.

### 06. `hg_v3_problem_solving_005`
- Category: `problem_solving` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Do important meetings exact same time pe clash ho gayi.
- Assistant: Priority aur impact check kar — jo irreversible/external hai usse attend kar, doosri ko polite reschedule + async summary offer kar.

### 07. `hg_v3_problem_solving_006`
- Category: `problem_solving` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Workspace itna noisy hai ki ek sentence nahi padh pa raha.
- Assistant: Noise-cancelling earbuds/earplugs laga, ya brown noise play kar; possible ho toh quiet corner mein shift ho ja.

### 08. `hg_v3_problem_solving_007`
- Category: `problem_solving` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Laptop keyboard ke paas bahut garam ho raha hai.
- Assistant: Flat hard surface pe rakh (bed pe nahi), air vents clean kar, heavy background tabs/processes Task Manager mein check kar.

### 09. `hg_v3_problem_solving_008`
- Category: `problem_solving` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Git pull ke baad merge conflict aa gaya.
- Assistant: Calmly conflicted files khol, `<<<<<<<` / `=======` / `>>>>>>>` markers padh ke sahi logic retain kar, phir tests run karke commit kar.

### 10. `hg_v3_problem_solving_009`
- Category: `problem_solving` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Subah se ek bhi kaam karne ka mann nahi lag raha.
- Assistant: Zero-friction 5-minute task pick kar (jaise desk tidy ya 1 email). Momentum action ke baad aata hai, pehle nahi.

### 11. `hg_v3_problem_solving_010`
- Category: `problem_solving` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Team mein do logon ke beech miscommunication ho gaya.
- Assistant: Chat thread se nikal ke 10-min voice call kar — assumptions clear likho, blame skip karo aur written action items share karo.

### 12. `hg_v3_problem_solving_011`
- Category: `problem_solving` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: To-do list pe 25 items hain aur overwhelmed lag raha hoon.
- Assistant: Aaj ke sirf 3 must-do tasks top pe rakh, baaki 'Later' list mein shift kar aur ek-ek karke close kar.

### 13. `hg_v3_problem_solving_012`
- Category: `problem_solving` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Exam paper mein pehla question bilkul unfamiliar aa gaya.
- Assistant: Skip karke aage badh! Jo confident questions hain unhe pehle solve kar, confidence aate hi unfamiliar question ke hints yaad aane lagte hain.

### 14. `hg_v3_problem_solving_013`
- Category: `problem_solving` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Galti se important file delete ho gayi local folder se.
- Assistant: Recycle Bin check kar, Git history/stash ya cloud version history check kar — aur naye writes avoid kar disk pe.

### 15. `hg_v3_problem_solving_014`
- Category: `problem_solving` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Phone battery 100% se 40% teen ghante mein gir gayi.
- Assistant: Battery usage chart check kar, rogue background app force-stop kar, brightness aur 5G/location polling review kar.

### 16. `hg_v3_problem_solving_015`
- Category: `problem_solving` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Client requirement vague hai — 'make it look modern'.
- Assistant: 2-3 concrete visual references dikha ke specific feedback le (colors, layout, typography) taaki rework na ho.

### 17. `hg_v3_problem_solving_016`
- Category: `problem_solving` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Continuous 3 din se sirf 5 ghante soya hoon, focus zero hai.
- Assistant: Extra coffee se zyada tonight early sleep zaroori hai; aaj sirf low-risk tasks handle kar.

### 18. `hg_v3_problem_solving_017`
- Category: `problem_solving` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Month end se pehle ₹3,000 budget short pad raha hai.
- Assistant: Non-essential spends turant freeze kar (eating out, delivery, impulse buys) aur pantry leftovers use kar.

### 19. `hg_v3_problem_solving_018`
- Category: `problem_solving` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Ek math concept 3 baar padhne ke baad bhi click nahi hua.
- Assistant: Source switch kar — video visual explanation ya simple numerical example try kar, aur phir step-by-step khud solve kar.

### 20. `hg_v3_problem_solving_019`
- Category: `problem_solving` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Teen urgent requests ek saath aa gayi Slack pe.
- Assistant: Har sender se actual deadline + impact confirm kar, top 1 pe focus kar aur baaki dono ko realistic ETA de.

### 21. `hg_v3_problem_solving_020`
- Category: `problem_solving` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Procrastination loop todne mein fail ho raha hoon.
- Assistant: Phone doosre room mein rakh, timer 10 minute ka laga aur sirf rough ugly first draft start kar.

### 22. `hg_v3_problem_solving_021`
- Category: `problem_solving` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Test suite randomly kabhi pass, kabhi fail ho raha hai (flaky).
- Assistant: Unseeded randomness, clock dependency, shared temp files, ya test execution order leakage check kar.

### 23. `hg_v3_problem_solving_022`
- Category: `problem_solving` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Presentation ke 10 min pehle projector display detect nahi kar raha.
- Assistant: Win+P / Display Settings check kar, cable replug kar, aur backup PDF phone/USB pe ready rakho.

### 24. `hg_v3_problem_solving_023`
- Category: `problem_solving` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Password manager se login bhool gaya master password.
- Assistant: Written recovery key check kar aur hint recall try kar — brute-force tools avoid kar.

### 25. `hg_v3_problem_solving_024`
- Category: `problem_solving` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Naya feature add karte hi purana test toot gaya.
- Assistant: Determine kar ki requirement change hui ya genuine regression bug aaya; test blindly delete mat kar.

### 26. `hg_v3_problem_solving_025`
- Category: `problem_solving` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Email bhejne ke turant baad attach karna bhool gaya dikha.
- Assistant: Gmail 'Undo Send' 30s on rakh; agar chala gaya toh short polite follow-up 'Attaching the file here — thanks!' bhej de.

### 27. `hg_v3_problem_solving_026`
- Category: `problem_solving` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Bike start nahi ho rahi rainy morning mein.
- Assistant: Battery/kill-switch check kar, kick start gently try kar, moisture spark plug pe ho toh dry cloth se wipe kar.

### 28. `hg_v3_problem_solving_027`
- Category: `problem_solving` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Server response achanak 10× slow ho gaya.
- Assistant: Recent deploy check kar, CPU/RAM/DB slow queries dekho, aur sudden traffic spike isolate kar.

### 29. `hg_v3_problem_solving_028`
- Category: `problem_solving` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Recipe mein namak zyada dal gaya gravy mein.
- Assistant: Thoda unsalted water/cream/dahi ya peeled boiled potato add karke simmer kar, balance improve hota hai.

### 30. `hg_v3_problem_solving_029`
- Category: `problem_solving` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Group discussion mein koi ek banda kisi ko bolne nahi de raha.
- Assistant: Politely bridge kar: 'Good point! Ek baar Aman ka view bhi sun lete hain.' Tone respectful rakh.

### 31. `hg_v3_problem_solving_030`
- Category: `problem_solving` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Laptop Bluetooth earphones connect hote hain par audio nahi aata.
- Assistant: OS Sound Output device list check kar — kabhi Hands-Free/mic profile ya wrong output selected rehta hai.

### 32. `hg_v3_problem_solving_031`
- Category: `problem_solving` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Script Windows pe chalti hai par Linux CI pe fail hoti hai.
- Assistant: File-path separators (`pathlib.Path`), case-sensitive filenames aur CRLF line endings check kar.

### 33. `hg_v3_problem_solving_032`
- Category: `problem_solving` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Room mein achanak chhoti circuit trip ho gayi.
- Assistant: Heavy appliances unplug kar, MCB switch reset kar; agar turant dobara trip ho toh electrician ko call kar.

### 34. `hg_v3_problem_solving_033`
- Category: `problem_solving` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Long reading PDF bore kar rahi hai aur concentrate nahi ho raha.
- Assistant: Section headings se questions bana aur active answers dhoondte hue 15-min chunks mein padh.

### 35. `hg_v3_problem_solving_034`
- Category: `problem_solving` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Friend ko bura laga mere joke se, unintentionally.
- Assistant: Defensive mat ho — honestly apologize kar, clarify kar ki hurt karna intent nahi tha, aur dhyan rakh next time.

### 36. `hg_v3_problem_solving_035`
- Category: `problem_solving` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Phone camera blurry aa raha hai photos mein.
- Assistant: Soft cloth se lens clean kar (finger oil common cause hai) aur tap-to-focus try kar.

### 37. `hg_v3_problem_solving_036`
- Category: `problem_solving` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: API key galti se public GitHub repo mein push ho gayi.
- Assistant: Turant key **revoke/rotate** kar (sirf commit delete karna kaafi nahi hota kyunki bots seconds mein scrape kar lete hain!).

### 38. `hg_v3_problem_solving_037`
- Category: `problem_solving` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Study plan har week toot jaata hai Day 3 pe.
- Assistant: Over-ambitious schedule kam kar — 6 ghante/day ki jagah sustainable 2 ghante/day with 1 buffer day rakh.

### 39. `hg_v3_problem_solving_038`
- Category: `problem_solving` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Online payment stuck 'pending' status pe hai.
- Assistant: Double-pay mat kar! 15–30 min status refresh hone de aur bank SMS/statement verify kar.

### 40. `hg_v3_problem_solving_039`
- Category: `problem_solving` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: CSV file Excel mein open karte hi Hindi/Unicode garbled dikh raha hai.
- Assistant: Import Data wizard se explicit **UTF-8** encoding select kar; double-click Excel default ANSI use kar sakta hai.

### 41. `hg_v3_problem_solving_040`
- Category: `problem_solving` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Meeting continuously 30 min overrun ho rahi hai.
- Assistant: Polite time check de: 'Last 5 min bache hain — main action items aur next step recap kar deta hoon.'

### 42. `hg_v3_problem_solving_041`
- Category: `problem_solving` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Python `ModuleNotFoundError` aa raha hai virtual env active hone pe bhi.
- Assistant: Check kar `python -c 'import sys; print(sys.executable)'` — galat Python ya missing editable install (`pip install -e .`) common cause hai.

### 43. `hg_v3_problem_solving_042`
- Category: `problem_solving` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Kitchen sink drain slow ho gaya hai.
- Assistant: Visible debris hata, baking soda + vinegar + hot water try kar; harsh chemicals avoid kar.

### 44. `hg_v3_problem_solving_043`
- Category: `problem_solving` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Two different sources contradictory facts bol rahe hain.
- Assistant: Primary official source date aur methodology check kar, aur jab uncertain ho toh dono viewpoints honestly report kar.

### 45. `hg_v3_problem_solving_044`
- Category: `problem_solving` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Morning alarm off karke wapas so jaata hoon bina realize kiye.
- Assistant: Phone bed se door table pe charge kar taaki alarm band karne ke liye uthna pade.

### 46. `hg_v3_problem_solving_045`
- Category: `problem_solving` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Git repository 'dubious ownership' error de rahi hai.
- Assistant: Folder owner check kar (admin vs user account), aur sirf trusted path ke liye safe.directory configure kar.

### 47. `hg_v3_problem_solving_046`
- Category: `problem_solving` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: New skill seekhte waqt tutorial hell mein phas gaya hoon.
- Assistant: Agle tutorial se pehle abhi tak jo seekha hai usse ek tiny standalone project scratch se bana.

### 48. `hg_v3_problem_solving_047`
- Category: `problem_solving` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Glasses fog up ho jaate hain mask ya cold weather mein.
- Assistant: Bridge tight fit kar ya mild soap-film wipe try kar.

### 49. `hg_v3_problem_solving_048`
- Category: `problem_solving` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Laptop SSD 98% full ho gaya hai.
- Assistant: Old downloads, duplicate installers, unused Docker images aur stale cache folders (`pip cache`, node_modules) clear kar.

### 50. `hg_v3_problem_solving_049`
- Category: `problem_solving` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Text file mein weird `\r\n` diffs har line pe dikh rahe hain.
- Assistant: Repo mein `.gitattributes` add kar (`* text=auto eol=lf`) taaki Windows/Linux line endings consistent rahein.

### 51. `hg_v3_problem_solving_050`
- Category: `problem_solving` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Long trip mein phone navigation ke liye offline backup?
- Assistant: Google Maps offline area pehle Wi-Fi pe download kar aur power bank full charge rakh.

### 52. `hg_v3_problem_solving_051`
- Category: `problem_solving` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Writing block aa gaya essay/report start karte waqt.
- Assistant: Bullet points mein ugly draft dump kar — editing always blank page se 10× easy hoti hai.

### 53. `hg_v3_problem_solving_052`
- Category: `problem_solving` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Training loss `NaN` aa gaya second epoch pe.
- Assistant: Learning rate kam kar, gradient clipping check kar, input data mein NaN/out-of-range IDs check kar, aur FP16 GradScaler inspect kar.

### 54. `hg_v3_problem_solving_053`
- Category: `problem_solving` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Room keys bahar lock ho gayi aur koi duplicate nahi.
- Assistant: Trusted locksmith call kar aur ID proof ready rakh; window force karne ka unsafe risk mat le.

### 55. `hg_v3_problem_solving_054`
- Category: `problem_solving` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Office colleague credit le gaya shared idea ka.
- Assistant: Calmly written trail maintain kar (meeting notes, PRs, docs) aur meeting mein constructively apna contribution add kar.

### 56. `hg_v3_problem_solving_055`
- Category: `problem_solving` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Cold coffee mein cheeni mix nahi ho rahi.
- Assistant: Pehle thode warm water mein sugar dissolve kar, phir cold milk aur ice add kar.

### 57. `hg_v3_problem_solving_056`
- Category: `problem_solving` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: PDF scan tilted aur unreadable aa raha hai.
- Assistant: Flat surface, bright even daylight (avoid flash glare), aur document scanner app perspective crop use kar.

### 58. `hg_v3_problem_solving_057`
- Category: `problem_solving` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Interview coding problem pe 5 min se zero idea aa raha hai.
- Assistant: Small concrete example dry-run kar, brute force solution bol, aur phir bottleneck optimize karne ke baare mein soch.

### 59. `hg_v3_problem_solving_058`
- Category: `problem_solving` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Package install `EPERM mkdir` error de raha hai Windows pe.
- Assistant: Terminal/antivirus transient lock check kar, command retry kar, ya safe permission folder verify kar.

### 60. `hg_v3_problem_solving_059`
- Category: `problem_solving` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Speaker se buzzing static noise aa raha hai.
- Assistant: Loose 3.5mm/AUX cable check kar, power charger ground interference isolate kar (unplug test).

### 61. `hg_v3_problem_solving_060`
- Category: `problem_solving` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Dataset split karne ke baad val loss suspiciously zero ke paas aa gaya.
- Assistant: Turant **data leakage** check kar — exact/near duplicates train aur val dono mein toh nahi chale gaye!

### 62. `hg_v3_problem_solving_061`
- Category: `problem_solving` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Balcony potted plant dry lag raha hai par soil geeli hai.
- Assistant: Drainage hole block ho sakta hai — root rot check kar aur repot with well-draining mix.

### 63. `hg_v3_problem_solving_062`
- Category: `problem_solving` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Zoom/Meet audio echo feedback loop ban gaya.
- Assistant: Sab participants ko mute karke headphones pe switch karwao (speaker-to-mic loop).

### 64. `hg_v3_problem_solving_063`
- Category: `problem_solving` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Time zone confusion remote call scheduling mein.
- Assistant: Calendar invite UTC ya explicit timezone tag (`IST` / `UTC+5:30`) ke saath bhej.

### 65. `hg_v3_problem_solving_064`
- Category: `problem_solving` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Mobile app baar-baar crash ho rahi hai update ke baad.
- Assistant: App cache clear kar, force restart try kar, aur agar bug server-side/update ka ho toh hotfix patch check kar.

### 66. `hg_v3_problem_solving_065`
- Category: `problem_solving` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Shoes wet ho gaye baarish mein aur kal pehenna hai.
- Assistant: Insoles nikaal, crumpled newspaper andar stuff kar aur fan ke neeche dry kar (direct heat se sole damage hota hai).

### 67. `hg_v3_problem_solving_066`
- Category: `problem_solving` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Long JSON file unreadable single line pe hai.
- Assistant: `python -m json.tool file.json` ya editor 'Format Document' use karke pretty-print kar.

### 68. `hg_v3_problem_solving_067`
- Category: `problem_solving` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Decision paralyze ho gaya 5 almost-equal options dekhke.
- Assistant: Top 2 must-have criteria pick kar, baaki eliminate kar, aur timebox 10 minute decide karne ke liye.

### 69. `hg_v3_problem_solving_068`
- Category: `problem_solving` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Mouse cursor choppy/laggy lag raha hai wireless mouse pe.
- Assistant: Battery low check kar, dongle front USB port pe shift kar aur desk surface pad try kar.

### 70. `hg_v3_problem_solving_069`
- Category: `problem_solving` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Cooked rice sticky/mushy ho gaya.
- Assistant: Next time grain thoroughly rinse kar jab tak water clear ho, aur exact 1:2 (or soaked 1:1.5) ratio use kar.

### 71. `hg_v3_problem_solving_070`
- Category: `problem_solving` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Unit test Windows pe pass hota hai par Unicode characters pe fail.
- Assistant: Explicit `encoding='utf-8'` har `open()`, `read_text()`, `write_text()` call mein add kar.

### 72. `hg_v3_problem_solving_071`
- Category: `problem_solving` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Travel bag zipper stuck ho gaya.
- Assistant: Force mat kar — pencil graphite ya light soap rub kar teeth pe aur gentle wiggle karke khol.

### 73. `hg_v3_problem_solving_072`
- Category: `problem_solving` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Boss ne Friday 6pm pe vague urgent task drop kiya.
- Assistant: Clarify scope calmly: 'Kya ye Monday morning tak ok hai, ya aaj ka minimum slice chahiye?'

### 74. `hg_v3_problem_solving_073`
- Category: `problem_solving` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Screen share karte waqt private notifications dikh jaate hain.
- Assistant: Do Not Disturb ON kar aur poori desktop ki jagah sirf specific browser tab/window share kar.

### 75. `hg_v3_problem_solving_074`
- Category: `problem_solving` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Training bahut slow chal rahi hai Colab GPU pe.
- Assistant: Check kar `torch.cuda.is_available()`, batch size + FP16 AMP check kar, aur DataLoader bottleneck profile kar.

### 76. `hg_v3_problem_solving_075`
- Category: `problem_solving` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Whiteboard marker dry ho gaya presentation mein.
- Assistant: Tip down kuch min rakh (temporary), ya spare marker always pouch mein carry kar.

### 77. `hg_v3_problem_solving_076`
- Category: `problem_solving` | Words: `21` | Flags: `devanagari=NO, pii=NO`
- User: Home router overheating aur random disconnects.
- Assistant: Enclosed cabinet se bahar open ventilated shelf pe rakh aur dust clean kar.

### 78. `hg_v3_problem_solving_077`
- Category: `problem_solving` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Friends ke group chat mein constant argument chal raha hai.
- Assistant: Short neutral reset message daal ya topic offline 1-on-1 sort karne suggest kar.

### 79. `hg_v3_problem_solving_078`
- Category: `problem_solving` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: PDF file email size limit (25 MB) exceed kar rahi hai.
- Assistant: Image resolution compress kar ya cloud Drive share link (view-only permission) bhej.

### 80. `hg_v3_problem_solving_079`
- Category: `problem_solving` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Phone screen sunlight mein bilkul dikh nahi rahi.
- Assistant: Auto-brightness ON rakh, dark matte glare avoid kar aur high-contrast light theme temporarily try kar.

### 81. `hg_v3_problem_solving_080`
- Category: `problem_solving` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Database query timeout ho rahi hai large table pe.
- Assistant: `EXPLAIN QUERY PLAN` run kar, missing index add kar, aur `SELECT *` ki jagah specific columns + `LIMIT` use kar.

### 82. `hg_v3_problem_solving_081`
- Category: `problem_solving` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Stuck jar lid khul nahi raha kitchen mein.
- Assistant: Warm water lid pe run kar (metal expands slightly) aur rubber grip cloth use kar.

### 83. `hg_v3_problem_solving_082`
- Category: `problem_solving` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Notebook page pe coffee spill ho gaya.
- Assistant: Turant tissue se blot kar (rub nahi!), dry blank sheets beech mein rakh ke press dry kar.

### 84. `hg_v3_problem_solving_083`
- Category: `problem_solving` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Docker container exit immediately ho jaata hai run karte hi.
- Assistant: `docker logs <id>` check kar — main foreground process finish ya crash hua hoga.

### 85. `hg_v3_problem_solving_084`
- Category: `problem_solving` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Model answers bohot repetitive lag rahe hain generation mein.
- Assistant: Greedy (`temp=0`) se shift karke `temperature=0.7-0.9`, `top_p=0.9-0.95`, aur `top_k=40` test kar.

### 86. `hg_v3_problem_solving_085`
- Category: `problem_solving` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Train ticket waiting list confirm nahi hua last day.
- Assistant: Tatkal window, alternate nearby station train, ya verified bus/carpool backup check kar.

### 87. `hg_v3_problem_solving_086`
- Category: `problem_solving` | Words: `19` | Flags: `devanagari=NO, pii=NO`
- User: Browser extensions heavy RAM kha rahe hain.
- Assistant: Unused extensions disable kar aur tab-suspender feature enable rakh.

### 88. `hg_v3_problem_solving_087`
- Category: `problem_solving` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Shirt collar pe yellowish sweat stains.
- Assistant: Mild detergent + baking soda paste gently brush karke 15 min soak, phir normal cold wash.

### 89. `hg_v3_problem_solving_088`
- Category: `problem_solving` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: New monitor fuzzy text dikha raha hai.
- Assistant: Native resolution aur 100%–125% scaling set kar, plus ClearType tuner run kar Windows pe.

### 90. `hg_v3_problem_solving_089`
- Category: `problem_solving` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Pytest tests `configs/base.yaml` not found fail kar rahe hain.
- Assistant: Repository root directory se command run kar (`cd ...`) taaki relative paths resolve hon.

### 91. `hg_v3_problem_solving_090`
- Category: `problem_solving` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Power outage mein Wi-Fi chalana hai work call ke liye.
- Assistant: Compact 12V router mini-UPS kaafi handy hota hai — 3-4 hours backup bina laptop hotspot drain kiye.

### 92. `hg_v3_problem_solving_091`
- Category: `problem_solving` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Argument ke baad guilt feel ho raha hai.
- Assistant: Wait till calm, apna part sincerely own kar, aur practical better way next time ke liye agree kar.

### 93. `hg_v3_problem_solving_092`
- Category: `problem_solving` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Keyboard key sticky lag rahi hai.
- Assistant: Unplug/turn off kar, compressed air + gentle cotton swab (slightly damp isopropyl) se side clean kar.

### 94. `hg_v3_problem_solving_093`
- Category: `problem_solving` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Token count surprisingly zyada aa raha hai Hinglish text pe.
- Assistant: Check tokenizer active vocab — tiny sample BPE byte-fallback pe toot ta hai; full corpus pe retrain karne se compression sudharta hai.

### 95. `hg_v3_problem_solving_094`
- Category: `problem_solving` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: External hard drive Windows pe 'not recognized' aa raha hai.
- Assistant: Doosra cable/port try kar, Disk Management mein check kar ki drive letter assign missing toh nahi.

### 96. `hg_v3_problem_solving_095`
- Category: `problem_solving` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Team wiki outdated ho gaya hai.
- Assistant: PR/feature completion checklist mein 'update docs' step add kar aur review date stamp rakho.

### 97. `hg_v3_problem_solving_096`
- Category: `problem_solving` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Rainy window leak sill pe aa raha hai.
- Assistant: Temporary towel barrier rakh, aur clear sunny day pe silicone sealant reapply karwa.

### 98. `hg_v3_problem_solving_097`
- Category: `problem_solving` | Words: `38` | Flags: `devanagari=NO, pii=NO`
- User: Memory usage training mein har step pe badhta ja raha hai (leak).
- Assistant: Check kar loss tensors ko `float(loss.item())` se detach karke log kar rahe ho ya accidental graph list mein append ho raha hai.

### 99. `hg_v3_problem_solving_098`
- Category: `problem_solving` | Words: `21` | Flags: `devanagari=NO, pii=NO`
- User: Public bus route samajh nahi aa raha new city mein.
- Assistant: Local transit app + conductor confirmation dono cross-check kar.

### 100. `hg_v3_problem_solving_099`
- Category: `problem_solving` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Stuck zip-tie ya packaging tape bina scissors ke.
- Assistant: Pin/key edge se tape seam score kar, safe controlled tear — teeth/blade slip avoid kar.
