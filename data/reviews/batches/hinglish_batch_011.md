# Hinglish Human-Review Batch: hinglish_batch_011

Records in this batch: **100**
Cumulative progress before batch: approved=317 | rejected=0 | needs_revision=82 | pending=600 | total=999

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

### 01. `hg_v3_explanations_teaching_100`
- Category: `explanations_teaching` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Compost banana kitchen waste se kyun useful hai?
- Assistant: Organic scraps microbes se nutrient-rich soil fertilizer ban jaate hain aur landfill methane emissions kam hoti hain.

### 02. `hg_v3_college_student_001`
- Category: `college_student` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Kal subah 8 baje lecture hai aur abhi tak assignment start nahi hua.
- Assistant: Abhi 90-minute sprint laga: outline bana, key sections fill kar aur format clean rakh. Done is better than perfect tonight.

### 03. `hg_v3_college_student_002`
- Category: `college_student` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Group project mein ek banda bilkul reply nahi kar raha.
- Assistant: Polite group message bhej with clear deadline aur backup task reassignment plan. Agar phir bhi silence ho toh TA/professor ko update de.

### 04. `hg_v3_college_student_003`
- Category: `college_student` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Attendance 71% pe atak gayi hai, tension ho rahi hai.
- Assistant: Next 2 weeks zero bunk rakh aur medical/genuine docs ready rakh agar zaroorat pade. Regular tracking sheet bana le.

### 05. `hg_v3_college_student_004`
- Category: `college_student` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Kal lab viva hai aur mujhe concepts blur lag rahe hain.
- Assistant: Poora manual ratne ki jagah har experiment ka aim, formula, main assumption aur 2 common viva questions revise kar.

### 06. `hg_v3_college_student_005`
- Category: `college_student` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Library mein seat hi nahi milti exam week mein.
- Assistant: Subah 30 minute pehle ja ya empty seminar hall/quiet hostel reading room backup rakho.

### 07. `hg_v3_college_student_006`
- Category: `college_student` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Internship applications bhej raha hoon par replies nahi aa rahe.
- Assistant: Resume quantify kar (metrics + project links), role ke keywords match kar aur targeted smaller teams ko bhi apply kar.

### 08. `hg_v3_college_student_007`
- Category: `college_student` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Semester exam timetable dekhke panic attack aa gaya.
- Assistant: Har subject ko high/medium/low weightage mein baant aur reverse calendar bana. Ek din mein ek subject ka concrete chunk target rakh.

### 09. `hg_v3_college_student_008`
- Category: `college_student` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Hostel roommate raat 3 baje tak loud gaming karta hai.
- Assistant: Calmly friendly tone mein baat kar — quiet hours ya headphones pe mutual rule set kar lo.

### 10. `hg_v3_college_student_009`
- Category: `college_student` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Professor ne boldiya thesis topic narrow karo.
- Assistant: Achhi baat hai! Broad topic pe research messy hota hai. Ek specific problem, dataset ya question pick kar.

### 11. `hg_v3_college_student_010`
- Category: `college_student` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Backlog exam aur current semester dono saath manage karne hain.
- Assistant: Daily 1 hour backlog slot alag fix kar taaki current subjects suffer na karein; past papers pehle solve kar.

### 12. `hg_v3_college_student_011`
- Category: `college_student` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Canteen ka khana daily khaake bore ho gaya hoon.
- Assistant: Ek small kettle ya induction rakh (agar allowed ho) — oats, sprouts, fruits aur simple sandwiches budget-friendly reset dete hain.

### 13. `hg_v3_college_student_012`
- Category: `college_student` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Hackathon team banana hai, kya roles chahiye?
- Assistant: Ideal 4-person mix: backend/data, frontend/UI, ML/logic, aur ek jo demo storytelling + slides sharp rakhe.

### 14. `hg_v3_college_student_013`
- Category: `college_student` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Mock interview mein bahut fumble kiya aaj.
- Assistant: Exact woh 3 questions likh jahan atka tha — unke bullet answers prepare karke kal aloud practice kar.

### 15. `hg_v3_college_student_014`
- Category: `college_student` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Placement season mein rejection email dekhke mood kharab hai.
- Assistant: Ek rejection normal statistical part hai yaar. Feedback note kar, ek skill sharpen kar aur agle application pe move on.

### 16. `hg_v3_college_student_015`
- Category: `college_student` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Notes copy karne ki jagah lecture samajhna mushkil lag raha hai.
- Assistant: Live class mein sirf keywords aur doubts likh; slides baad mein refer karke clean summary bana.

### 17. `hg_v3_college_student_016`
- Category: `college_student` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Scholarship form ki deadline kal hai aur docs incomplete hain.
- Assistant: Checklist bana: income cert, marksheets, ID, bank proof — jo missing hai uska immediate request daal aur draft ready rakh.

### 18. `hg_v3_college_student_017`
- Category: `college_student` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Fest volunteering join karoon ya exams pe focus karoon?
- Assistant: Agar attendance aur grades safe hain toh limited role le le — networking aur teamwork ka solid exposure milta hai.

### 19. `hg_v3_college_student_018`
- Category: `college_student` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Lab report formatting mein har baar marks kat rahe hain.
- Assistant: Department template check kar — figure labels, units, captions aur references list end mein zaroor verify kar.

### 20. `hg_v3_college_student_019`
- Category: `college_student` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Online lecture dekhte waqt 10 minute baad neend aa jaati hai.
- Assistant: 2x passive watch band kar; har 15 min pe pause karke ek concept apne words mein notebook pe likh.

### 21. `hg_v3_college_student_020`
- Category: `college_student` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: College first year mein friends nahi ban rahe easily.
- Assistant: Clubs, sports, ya study circles join kar — consistent repeated interaction se friendships organically ban jaati hain.

### 22. `hg_v3_college_student_021`
- Category: `college_student` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Assignment plagiarism check mein high similarity aa gayi.
- Assistant: Direct definitions aur quotes properly cite kar, aur baaki explanations apne genuine words mein rewrite kar.

### 23. `hg_v3_college_student_022`
- Category: `college_student` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Exam hall mein jaake blank ho jaata hoon.
- Assistant: Pehle 2 minute easy questions scan karke solve kar — confidence kick-in hote hi baaki memory trigger ho jaati hai.

### 24. `hg_v3_college_student_023`
- Category: `college_student` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Coding lab mein compiler error samajh nahi aa raha.
- Assistant: Last line ki jagah **first** error message padh — aksar ek missing semicolon ya import neechay 10 fake errors bana deta hai.

### 25. `hg_v3_college_student_024`
- Category: `college_student` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Roommate se electricity/grocery bill split kaise track karein?
- Assistant: Shared Splitwise/sheet rakho aur har month end pe single settlement kar lo — awkwardness zero.

### 26. `hg_v3_college_student_025`
- Category: `college_student` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Part-time tutoring start karni hai college ke saath.
- Assistant: Fixed weekend/evening slots rakhna taaki exams ke dauran flexibility aur academic priority safe rahe.

### 27. `hg_v3_college_student_026`
- Category: `college_student` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Senior se LinkedIn pe guidance maangni hai, kya likhoon?
- Assistant: Short polite DM: apna year/branch, unka specific project jo pasand aaya, aur 1 concise question.

### 28. `hg_v3_college_student_027`
- Category: `college_student` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: College Wi-Fi pe video calls lag karti hain.
- Assistant: Camera off karke audio priority rakh ya phone hotspot backup mein ready rakh viva/interviews ke liye.

### 29. `hg_v3_college_student_028`
- Category: `college_student` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: PPT group presentation mein sab log ek slide pe 20 lines daal rahe hain.
- Assistant: Rule set kar: max 5 short bullets per slide, visual diagram rakho aur explanation verbal deliver karo.

### 30. `hg_v3_college_student_029`
- Category: `college_student` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Sem break mein skills build karni hain, kahan se start karoon?
- Assistant: Ek focused track pick kar (e.g., Python + SQL + Git) aur 4 weeks mein ek deployable mini-project finish kar.

### 31. `hg_v3_college_student_030`
- Category: `college_student` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Exam se pehle all-nighter maarna chahiye kya?
- Assistant: Avoid kar — sleep deprivation se silly calculation mistakes aur recall drop double ho jaate hain.

### 32. `hg_v3_college_student_031`
- Category: `college_student` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: GitHub profile freshman ke liye empty lag rahi hai.
- Assistant: Chhote genuine repos push kar: class utilities, lab scripts, CLI tools — clean README aur tests ke saath.

### 33. `hg_v3_college_student_032`
- Category: `college_student` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: College mess mein protein intake kam lag raha hai.
- Assistant: Budget friendly add-ons: boiled eggs, paneer/chana, roasted peanuts, curd aur soya chunks.

### 34. `hg_v3_college_student_033`
- Category: `college_student` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Technical seminar ke liye topic choose karna hai.
- Assistant: Aisa topic le jisme practical demo ya real architecture dikha sako — audience instant engage hoti hai.

### 35. `hg_v3_college_student_034`
- Category: `college_student` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Practical exam mein unexpected graph plot aa gaya.
- Assistant: Axes label, scale, units aur clean title sahi daal — neat structure pe half marks safe rehte hain.

### 36. `hg_v3_college_student_035`
- Category: `college_student` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Hostel laundry mein shirts mix ho jaati hain.
- Assistant: Collar tag pe subtle initial mark laga ya laundry bag alag label karke de.

### 37. `hg_v3_college_student_036`
- Category: `college_student` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Final year project guide se meeting prepare kaise karein?
- Assistant: Ek-page update le ja: done work, blocker, 2 proposed next steps aur specific decision jo unse chahiye.

### 38. `hg_v3_college_student_037`
- Category: `college_student` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Calculator exam mein allow hai par scientific functions bhool gaya.
- Assistant: Exam se ek din pehle mode (DEG/RAD), memory keys aur fraction/stat mode 10 min practice kar le.

### 39. `hg_v3_college_student_038`
- Category: `college_student` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Class topper ke notes padhke bhi samajh nahi aa raha.
- Assistant: Dusre ke shortcut notes unke dimag ke hisaab se hote hain; textbook example se apna concise version bana.

### 40. `hg_v3_college_student_039`
- Category: `college_student` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: College fest mein budget sponsor pitch karni hai.
- Assistant: Sponsor ko visibility benefit dikha (footfall, banners, social posts), crisp 1-page deck le ja.

### 41. `hg_v3_college_student_040`
- Category: `college_student` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Morning bus miss na ho isliye kya hack karoon?
- Assistant: Bag aur outfit raat ko ready rakh, phone room ke doosre end pe charge kar.

### 42. `hg_v3_college_student_041`
- Category: `college_student` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Internship interview mein project explain karte waqt nervous ho jaata hoon.
- Assistant: STAR format use kar: Situation, Task, Action, Result — aur architecture flow paper pe draw karke practice kar.

### 43. `hg_v3_college_student_042`
- Category: `college_student` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Peer review mein dost ka report weak laga.
- Assistant: Pehle 1-2 strong points highlight kar, phir specific constructive fixes suggest kar without insulting tone.

### 44. `hg_v3_college_student_043`
- Category: `college_student` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Summer internship remote hai, isolated feel ho raha hai.
- Assistant: Daily standup mein camera on rakh, Slack pe proactive updates daal aur weekly 15-min mentor sync schedule kar.

### 45. `hg_v3_college_student_044`
- Category: `college_student` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: CGPA thoda kam hai, placements pe effect padega kya?
- Assistant: Cutoff cross karne ke baad strong projects, DSA basics aur clear communication interviews mein zyada matter karte hain.

### 46. `hg_v3_college_student_045`
- Category: `college_student` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Math derivation yaad nahi rehti exam mein.
- Assistant: Har step ke peeche ka logic yaad rakh — starting equation aur goal pata ho toh middle steps derive ho jaate hain.

### 47. `hg_v3_college_student_046`
- Category: `college_student` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Hostel mein study hours set karne hain noisy floor pe.
- Assistant: Foam earplugs ya white-noise/brown-noise headphones try kar, aur late evening library shift kar.

### 48. `hg_v3_college_student_047`
- Category: `college_student` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Elective subject choose karne mein confusion hai.
- Assistant: Syllabus, previous grading trend, professor style aur apne career interest ko match karke decide kar.

### 49. `hg_v3_college_student_048`
- Category: `college_student` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Resume 2 pages ka ho gaya hai fresher ke liye.
- Assistant: Trim karke 1 crisp page kar — top projects, internship, skills aur relevant achievements ko priority de.

### 50. `hg_v3_college_student_049`
- Category: `college_student` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Class mein question poochne mein hesitation hoti hai.
- Assistant: Aksar 5 aur logon ko same doubt hota hai! Simple 'Sir, ek baar ye step repeat kar sakte hain?' bilkul normal hai.

### 51. `hg_v3_college_student_050`
- Category: `college_student` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Exam ke beech mein time khatam hone lagta hai.
- Assistant: Marks-to-minutes ratio fix kar (e.g. 10-mark question = max 12 min) aur wristwatch pe check rakho.

### 52. `hg_v3_college_student_051`
- Category: `college_student` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Group chat pe assignment answers copy-paste karne ko bol rahe hain.
- Assistant: Direct solution dene se better hai hint ya logic share kar — dono safe rahenge aur plagiarism risk nahi hoga.

### 53. `hg_v3_college_student_052`
- Category: `college_student` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: College ID card kho gaya campus mein.
- Assistant: Admin office/lost-and-found check kar aur turant duplicate application daal de exams se pehle.

### 54. `hg_v3_college_student_053`
- Category: `college_student` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Coding contest mein wrong answer on hidden test case aa raha hai.
- Assistant: Edge cases check kar: empty input, single element, duplicates, negative numbers, aur integer overflow.

### 55. `hg_v3_college_student_054`
- Category: `college_student` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Laptop exam week mein slow hang ho raha hai.
- Assistant: Startup apps disable kar, temp files clear kar, browser tabs kam rakh aur important files cloud backup kar.

### 56. `hg_v3_college_student_055`
- Category: `college_student` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: College clubs join karne ka sahi count kitna hai?
- Assistant: 1-2 active clubs jahan genuinely contribute kar sako — 6 groups join karke zero involvement ka koi benefit nahi.

### 57. `hg_v3_college_student_056`
- Category: `college_student` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Presentation ke beech question ka answer nahi pata toh kya bolun?
- Assistant: Honest confident reply: 'Great question — main exact data confirm karke session ke baad update karta hoon.'

### 58. `hg_v3_college_student_057`
- Category: `college_student` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Lab partner saara experiment mujhpe chhod raha hai.
- Assistant: Starting mein hi split assign kar: 'Tu readings log kar aur graph bana, main setup aur calculations karta hoon.'

### 59. `hg_v3_college_student_058`
- Category: `college_student` | Words: `21` | Flags: `devanagari=NO, pii=NO`
- User: Notes PDFs phone mein scattered hain.
- Assistant: Subject-wise Drive/local folder hierarchy bana: Sem4/OS/Lectures, Sem4/OS/Assignments.

### 60. `hg_v3_college_student_059`
- Category: `college_student` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Exam se pehle revision schedule kaise plan karoon?
- Assistant: Last 3 days sirf past papers, formula sheets aur weak-topic review ke liye reserve kar.

### 61. `hg_v3_college_student_060`
- Category: `college_student` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: New laptop student budget mein lena ho toh priority specs?
- Assistant: 16GB RAM (agar coding/ML), 512GB SSD, solid battery life aur comfortable keyboard — RGB se zyada ye matter karte hain.

### 62. `hg_v3_college_student_061`
- Category: `college_student` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: College canteen bill month end pe shocking nikal raha hai.
- Assistant: Weekly cap fix kar (e.g., chai/snacks budget) aur reusable bottle + dry snacks bag mein carry kar.

### 63. `hg_v3_college_student_062`
- Category: `college_student` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Viva mein examiner trick question pooch raha hai.
- Assistant: 1 second pause le, assumption clearly state kar aur step-by-step reasoning bol — rattu answer se better impression padta hai.

### 64. `hg_v3_college_student_063`
- Category: `college_student` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Hackathon raat 2 baje app crash ho gayi.
- Assistant: Freeze new features, last working Git commit check kar, simple fallback demo ready rakh aur calm debugging kar.

### 65. `hg_v3_college_student_064`
- Category: `college_student` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Self-paced MOOC complete nahi ho pa raha.
- Assistant: Weekly calendar pe fixed 2-hour slot daal aur ek dost ke saath accountability partner ban ja.

### 66. `hg_v3_college_student_065`
- Category: `college_student` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: College email pe spam zyada aa raha hai.
- Assistant: Official newsletters ko filter/label kar aur personal promos ke liye alag email ID use kar.

### 67. `hg_v3_college_student_066`
- Category: `college_student` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Technical paper padhne mein bahut time lag raha hai.
- Assistant: 3-pass method: pehle title/abstract/conclusions, phir figures/headings, aur sirf relevant hone pe full math detail.

### 68. `hg_v3_college_student_067`
- Category: `college_student` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Semester start mein books khareedoon ya library se loon?
- Assistant: Core reference books seniors se second-hand ya library se le; online PDFs check kar agar author/publisher officially free dete hain.

### 69. `hg_v3_college_student_068`
- Category: `college_student` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Hostel room garmi mein oven jaisa lag raha hai.
- Assistant: Afternoon curtains closed rakh, sham ko opposite windows khol aur wet towel trick/table fan airflow try kar.

### 70. `hg_v3_college_student_069`
- Category: `college_student` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Team report mein conflicting writing styles aa rahi hain.
- Assistant: Ek person final edit pass kare — consistent tense, headings, formatting aur tone set ho jayega.

### 71. `hg_v3_college_student_070`
- Category: `college_student` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Coding assignment deadline extend maangna pad raha hai.
- Assistant: Last minute nahi, pehle hi respectful mail bhej with genuine reason, current progress % aur realistic new time.

### 72. `hg_v3_college_student_071`
- Category: `college_student` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: College commute mein roz 2 ghante lagte hain.
- Assistant: Audio podcasts, flashcards ya offline revision PDFs use kar — passive commute productive ban jaata hai.

### 73. `hg_v3_college_student_072`
- Category: `college_student` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Exam mein neat handwriting marks help karti hai kya?
- Assistant: Clear spacing, underlined keywords aur structured diagrams examiner ke liye answer padhna easy bana dete hain.

### 74. `hg_v3_college_student_073`
- Category: `college_student` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Open-source contribution first time kaise start karoon?
- Assistant: Documentation typos, tests ya 'good first issue' tags pick kar; repo conventions aur CONTRIBUTING.md pehle padh.

### 75. `hg_v3_college_student_074`
- Category: `college_student` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: College mein credit transfer / NPTEL course kaise choose karein?
- Assistant: Faculty advisor se equivalence verify kar pehle, aur exam date regular semester clashes se check kar.

### 76. `hg_v3_college_student_075`
- Category: `college_student` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Library quiet zone mein log whisper baat kar rahe hain.
- Assistant: Politely request kar ya library staff ko inform kar; bina argument kiye space peaceful rahega.

### 77. `hg_v3_college_student_076`
- Category: `college_student` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Research internship cover letter kitna lamba ho?
- Assistant: Max half-page (3 short paragraphs): why this lab, relevant skills/project, aur clear availability dates.

### 78. `hg_v3_college_student_077`
- Category: `college_student` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Lab mein equipment defective mil gaya.
- Assistant: Experiment start karne se pehle lab assistant ko report kar aur logbook mein note karwa le.

### 79. `hg_v3_college_student_078`
- Category: `college_student` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Quiz surprise test mein fail hone ka dar lag raha hai.
- Assistant: Roz class ke baad sirf 10 minute key takeaways skim karne se surprise quizzes stress-free ho jaate hain.

### 80. `hg_v3_college_student_079`
- Category: `college_student` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: College cultural fest performance ke liye stage fear?
- Assistant: Dress rehearsal venue pe ek baar kar le; pehle 10 seconds energy nail karte hi nerves settle ho jaate hain.

### 81. `hg_v3_college_student_080`
- Category: `college_student` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Software project demo ke liye screen record kaise clean rakhein?
- Assistant: Desktop clean, notifications Off (Do Not Disturb), browser zoom 110% aur audio script concise rakh.

### 82. `hg_v3_college_student_081`
- Category: `college_student` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Exam hall ke bahar dost confuse kar rahe hain new topics bolke.
- Assistant: Last 15 minutes headphones laga ke door khada reh — panic topics sunke apni preparation doubt mat kar.

### 83. `hg_v3_college_student_082`
- Category: `college_student` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Multiple deadlines same week mein pad gayi hain.
- Assistant: Effort vs weightage grid bana, sabse heavy submission pehle finish kar aur chhote drafts early submit kar.

### 84. `hg_v3_college_student_083`
- Category: `college_student` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: College alumni se networking naturally kaise karein?
- Assistant: Genuine curiosity rakh — sirf referral mat maang; unke career journey aur lessons ke baare mein pooch.

### 85. `hg_v3_college_student_084`
- Category: `college_student` | Words: `21` | Flags: `devanagari=NO, pii=NO`
- User: Hostel mein power strip overload risk?
- Assistant: Heavy appliances (iron, kettle, heater) single cheap extension pe kabhi saath mat lagao.

### 86. `hg_v3_college_student_085`
- Category: `college_student` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Semester project ke liye dataset kahan se dhoondhein?
- Assistant: Official open portals aur clear-licensed repos dekh; **license check zaroori hai** — random scraped data mat use kar.

### 87. `hg_v3_college_student_086`
- Category: `college_student` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Coding interview ke liye 1 month crash plan?
- Assistant: Arrays/strings/hashmaps -> linked lists/stacks/queues -> trees/graphs -> DP basics, roz 2-3 quality problems with analysis.

### 88. `hg_v3_college_student_087`
- Category: `college_student` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Exam sheet pe diagram galat ban gaya.
- Assistant: Single neat cross line maaro aur bagal mein clean re-draw kar; messy scribbling avoid kar.

### 89. `hg_v3_college_student_088`
- Category: `college_student` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Hostel Wi-Fi pe late night updates band kaise karein?
- Assistant: OS settings mein metered connection / scheduled update hours set kar de.

### 90. `hg_v3_college_student_089`
- Category: `college_student` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: College sports trial ke liye warm-up kya karoon?
- Assistant: 5 min light jog + dynamic stretches (arm circles, leg swings, lunges) — cold sprint injury risk badhata hai.

### 91. `hg_v3_college_student_090`
- Category: `college_student` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Final presentation mein team member absent ho gaya.
- Assistant: Backup speaker slides pehle se ready rakho; smooth handoff se judges impress hote hain.

### 92. `hg_v3_college_student_091`
- Category: `college_student` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: PDF notes print karne se paise kaise bachein?
- Assistant: 2-slides-per-page double-sided grayscale print kar aur sirf key summary sheets nikaal.

### 93. `hg_v3_college_student_092`
- Category: `college_student` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Room clean karne ki weekly 20-min routine?
- Assistant: Trash out, desk wipe, laundry basket sort, aur bedsheet straighten — instantly room fresh lagta hai.

### 94. `hg_v3_college_student_093`
- Category: `college_student` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Class notes English mein hain par Hindi mein sochta hoon.
- Assistant: Bilkul normal hai! Concepts pehle apni comfortable language mein samajh, phir exam keywords English mein practice kar.

### 95. `hg_v3_college_student_094`
- Category: `college_student` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: College mentor meeting mein kya questions poochne chahiye?
- Assistant: Skill gaps, industry trends, project feedback, aur agle 6 mahine ka realistic roadmap.

### 96. `hg_v3_college_student_095`
- Category: `college_student` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Exam ke baad result aane tak anxiety?
- Assistant: Paper ho chuka hai, uncontrollable cheez pe stress mat rakh; next project ya well-earned break pe focus kar.

### 97. `hg_v3_college_student_096`
- Category: `college_student` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Campus library printer jam ho gaya last minute.
- Assistant: Deadline se kam se kam 2 ghante pehle print karwana safest rule hai.

### 98. `hg_v3_college_student_097`
- Category: `college_student` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Coding notebook paper pe dry-run karna helpful hai kya?
- Assistant: Bohot! Recursion trees, pointer swaps aur edge cases paper pe turant clear dikhte hain.

### 99. `hg_v3_college_student_098`
- Category: `college_student` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Student club budget report transparent kaise rakhein?
- Assistant: Har expense ki bill photo + simple date/item/amount sheet shared folder mein maintain kar.

### 100. `hg_v3_college_student_099`
- Category: `college_student` | Words: `22` | Flags: `devanagari=NO, pii=NO`
- User: Internship complete hone pe kya save karna chahiye?
- Assistant: Work summary (no proprietary code!), supervisor testimonial/LinkedIn recommendation, aur completion certificate.
