# Hinglish Human-Review Batch: hinglish_batch_012

Records in this batch: **100**
Cumulative progress before batch: approved=398 | rejected=0 | needs_revision=101 | pending=500 | total=999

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

### 01. `hg_v3_college_student_100`
- Category: `college_student` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: College journey ka sabse best advice kya hoga?
- Assistant: Curiosity alive rakh, genuine friendships bana, basics strong kar aur apni speed pe steadily grow kar.

### 02. `hg_v3_tech_programming_001`
- Category: `tech_programming` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Python mein list comprehension kab avoid karna chahiye?
- Assistant: Jab nested loops ya complex conditions se readability kharab ho jaaye. Normal `for` loop clarity aur debugging ke liye better rehta hai.

### 03. `hg_v3_tech_programming_002`
- Category: `tech_programming` | Words: `41` | Flags: `devanagari=NO, pii=NO`
- User: Git merge vs rebase mein simple difference?
- Assistant: Merge dono histories ko preserve karke ek merge commit banata hai; rebase commits ko target branch ke top pe replay karke linear history banata hai. Shared public branch pe rebase avoid kar.

### 04. `hg_v3_tech_programming_003`
- Category: `tech_programming` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: SQLite FTS5 BM25 score negative kyun aata hai?
- Assistant: SQLite implementation mein zyada negative value better match indicate karti hai, isliye display ke liye hum `-bm25(...)` negate kar dete hain.

### 05. `hg_v3_tech_programming_004`
- Category: `tech_programming` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Virtual environment (.venv) use karna kyun zaroori hai?
- Assistant: Har project ke package versions isolate rehte hain, toh global Python break nahi hota aur reproducibility bani rehti hai.

### 06. `hg_v3_tech_programming_005`
- Category: `tech_programming` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Python dict lookup O(1) kaise hota hai?
- Assistant: Hash table internally key ka hash compute karke direct bucket index pe jump karta hai, isliye average case constant time rehta hai.

### 07. `hg_v3_tech_programming_006`
- Category: `tech_programming` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: REST API mein PUT aur PATCH ka farq?
- Assistant: PUT poora resource replace karta hai; PATCH sirf specific fields ko partially update karta hai.

### 08. `hg_v3_tech_programming_007`
- Category: `tech_programming` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Unit test mein mocking kab use karni chahiye?
- Assistant: Network calls, clocks, paid APIs ya slow file/DB boundaries isolate karne ke liye taaki tests fast aur deterministic rahein.

### 09. `hg_v3_tech_programming_008`
- Category: `tech_programming` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Async/await Python mein CPU-bound tasks fast karta hai kya?
- Assistant: Nahi, asyncio I/O-bound concurrency (HTTP, DB, sockets) ke liye hai. CPU-bound work ke liye multiprocessing ya compiled libs use kar.

### 10. `hg_v3_tech_programming_009`
- Category: `tech_programming` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: HTTP 401 aur 403 status code mein difference?
- Assistant: 401 Unauthorized matlab login/authentication missing ya invalid hai; 403 Forbidden matlab user known hai par permission denied hai.

### 11. `hg_v3_tech_programming_010`
- Category: `tech_programming` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Git `.gitignore` add karne ke baad bhi tracked file ignore nahi ho rahi.
- Assistant: `git rm --cached <file>` chalao taaki file index se hat jaaye par local disk pe safe rahe.

### 12. `hg_v3_tech_programming_011`
- Category: `tech_programming` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Docker image aur container mein difference?
- Assistant: Image ek read-only blueprint/snapshot hai; container usi image ka running isolated instance hai.

### 13. `hg_v3_tech_programming_012`
- Category: `tech_programming` | Words: `38` | Flags: `devanagari=NO, pii=NO`
- User: Python mein mutable default argument (`def f(x=[]):`) kyun dangerous hai?
- Assistant: Default list sirf ek baar function definition time pe banti hai aur saari calls mein share hoti hai. Always `None` use karke inside initialize kar.

### 14. `hg_v3_tech_programming_013`
- Category: `tech_programming` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Binary search sirf sorted array pe hi kyun kaam karta hai?
- Assistant: Kyunki mid element check karke aadha search space discard karne ke liye monotonic ordering guaranteed honi chahiye.

### 15. `hg_v3_tech_programming_014`
- Category: `tech_programming` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: JSON aur YAML mein kab kaunsa choose karein?
- Assistant: APIs aur machine-generated strict data ke liye JSON fast aur unambiguous hai; human-edited config files ke liye YAML readable hota hai.

### 16. `hg_v3_tech_programming_015`
- Category: `tech_programming` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Logging levels INFO vs WARNING vs ERROR kab use karein?
- Assistant: INFO normal milestones, WARNING recoverable unexpected state, aur ERROR failed operations jinko attention chahiye.

### 17. `hg_v3_tech_programming_016`
- Category: `tech_programming` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Regex mein `^` aur `$` anchors kya karte hain?
- Assistant: `^` line/string ke start ko match karta hai aur `$` end ko — partial accidental matches rokne ke liye helpful.

### 18. `hg_v3_tech_programming_017`
- Category: `tech_programming` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Python type hints runtime pe errors rokte hain kya?
- Assistant: Nahi, by default Python type hints enforce nahi karta; mypy/pyright jaise static checkers aur IDE analysis unhe verify karte hain.

### 19. `hg_v3_tech_programming_018`
- Category: `tech_programming` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: SQL injection se bachne ka golden rule?
- Assistant: Hamesha parameterized queries (`?` placeholders) use kar — kabhi bhi raw user strings SQL mein concatenate ya f-string mat kar.

### 20. `hg_v3_tech_programming_019`
- Category: `tech_programming` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Transformer mein causal mask kya karta hai?
- Assistant: Position `i` ko future positions `> i` attend karne se rokta hai (`-inf` before softmax), taaki autoregressive generation leak na kare.

### 21. `hg_v3_tech_programming_020`
- Category: `tech_programming` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Weight tying LLM parameters kaise bachata hai?
- Assistant: Input `token_embedding` aur output `lm_head` same weight matrix share karte hain, jisse vocab_size × d_model duplicate params hat jaate hain.

### 22. `hg_v3_tech_programming_021`
- Category: `tech_programming` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Gradient clipping `max_norm=1.0` ka fayda?
- Assistant: Training ke dauran occasional exploding gradients ko scale down karke updates stable rakhta hai.

### 23. `hg_v3_tech_programming_022`
- Category: `tech_programming` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: FP16 mixed precision mein GradScaler kyun chahiye?
- Assistant: Small FP16 gradients underflow hoke zero ban sakte hain; GradScaler loss ko temporarily scale karke precision bachata hai.

### 24. `hg_v3_tech_programming_023`
- Category: `tech_programming` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: Perplexity low hone ka matlab kya model hamesha factual hota hai?
- Assistant: Nahi! Low perplexity sirf next-token confidence/fluency measure karti hai; factual accuracy ke liye separate eval aur RAG grounding chahiye.

### 25. `hg_v3_tech_programming_024`
- Category: `tech_programming` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Byte-level BPE Hindi/emojis pe UNK error kyun nahi deta?
- Assistant: Kyunki base vocabulary 0..255 raw UTF-8 bytes hoti hai, toh koi bhi valid Unicode string losslessly encode-decode ho sakti hai.

### 26. `hg_v3_tech_programming_025`
- Category: `tech_programming` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Cosine learning rate schedule mein warmup kyun rakhte hain?
- Assistant: Starting random weights pe bade LR se instability hoti hai; gradual warmup early optimization smooth rakhta hai.

### 27. `hg_v3_tech_programming_026`
- Category: `tech_programming` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Train/val/test split se pehle exact deduplication kyun zaroori hai?
- Assistant: Agar duplicate lines alag splits mein chali jaayein toh validation score artificially inflated (data leakage) dikhta hai.

### 28. `hg_v3_tech_programming_027`
- Category: `tech_programming` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Python `with open(...)` context manager ka benefit?
- Assistant: Block exit hone par file/DB resource automatically close ho jaata hai, exception aane par bhi leak nahi hota.

### 29. `hg_v3_tech_programming_028`
- Category: `tech_programming` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Cache invalidation tough problem kyun maana jaata hai?
- Assistant: Stale data serve hone ka risk rehta hai agar source update ho jaaye; TTL aur explicit key invalidation carefully design karna padta hai.

### 30. `hg_v3_tech_programming_029`
- Category: `tech_programming` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Recursion mein base case missing ho toh kya hota hai?
- Assistant: Function infinitely khud ko call karta hai aur `RecursionError` (stack overflow) throw kar deta hai.

### 31. `hg_v3_tech_programming_030`
- Category: `tech_programming` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: List vs Set membership test (`x in col`) speed difference?
- Assistant: List linearly scan karta hai O(n); Set hash lookup se average O(1) mein check karta hai.

### 32. `hg_v3_tech_programming_031`
- Category: `tech_programming` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Python `enumerate()` kyun prefer karte hain `range(len(x))` pe?
- Assistant: Index aur value dono cleanly milte hain, off-by-one bugs kam hote hain aur code idiomatic lagta hai.

### 33. `hg_v3_tech_programming_032`
- Category: `tech_programming` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: SSH key password login se safer kyun hoti hai?
- Assistant: Asymmetric cryptography use karti hai aur brute-force attacks ke against dramatically stronger hai.

### 34. `hg_v3_tech_programming_033`
- Category: `tech_programming` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Memory leak garbage-collected language Python mein kaise hota hai?
- Assistant: Global caches, unclosed resources, ya circular references/closures objects ko alive rakhte hain jisse GC unhe free nahi karta.

### 35. `hg_v3_tech_programming_034`
- Category: `tech_programming` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: CI pipeline (GitHub Actions) har PR pe kya run karna chahiye?
- Assistant: Linter (Ruff), formatter check, type check, aur fast automated unit tests taaki broken code main pe merge na ho.

### 36. `hg_v3_tech_programming_035`
- Category: `tech_programming` | Words: `21` | Flags: `devanagari=NO, pii=NO`
- User: Semantic versioning (`MAJOR.MINOR.PATCH`) ka simple rule?
- Assistant: Breaking change -> MAJOR, backward-compatible new feature -> MINOR, bug fix -> PATCH.

### 37. `hg_v3_tech_programming_036`
- Category: `tech_programming` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Python generator (`yield`) large files pe useful kyun hai?
- Assistant: Poori file RAM mein load karne ke bajay ek-ek item lazily stream karta hai.

### 38. `hg_v3_tech_programming_037`
- Category: `tech_programming` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: SHA-256 hash file download verification mein kyun use hota hai?
- Assistant: Agar ek bit bhi corrupt ya tamper ho jaaye toh poora digest drastically badal jaata hai, integrity instantly verify ho jaati hai.

### 39. `hg_v3_tech_programming_038`
- Category: `tech_programming` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Database index read fast karta hai par write pe kya impact?
- Assistant: Insert/update/delete slightly slow hote hain kyunki har mutation ke saath index structure bhi update karna padta hai.

### 40. `hg_v3_tech_programming_039`
- Category: `tech_programming` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: Top-k aur Top-p (nucleus) sampling mein difference?
- Assistant: Top-k fixed number `k` top tokens rakhta hai; Top-p cumulative probability mass `p` cover karne wale minimal dynamic set ko rakhta hai.

### 41. `hg_v3_tech_programming_040`
- Category: `tech_programming` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: Temperature = 0 generation mein kya karta hai?
- Assistant: Greedy decoding — har step pe highest-logit token (argmax) select hota hai, fully deterministic output.

### 42. `hg_v3_tech_programming_041`
- Category: `tech_programming` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: KV cache inference speed kyun badhata hai?
- Assistant: Previous tokens ke Key aur Value projections reuse ho jaate hain, toh naya token generate karte waqt poora prefix recompute nahi karna padta.

### 43. `hg_v3_tech_programming_042`
- Category: `tech_programming` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: `torch.inference_mode()` `torch.no_grad()` se slightly better kyun hai?
- Assistant: Grad tracking ke saath-saath extra autograd metadata aur version counters bhi disable karta hai, slightly faster and leaner.

### 44. `hg_v3_tech_programming_043`
- Category: `tech_programming` | Words: `35` | Flags: `devanagari=NO, pii=NO`
- User: RAG (Retrieval-Augmented Generation) fine-tuning se alag kaise hai?
- Assistant: RAG external knowledge dynamically query time pe retrieve karke cite karta hai; fine-tuning model weights ke andar style/behavior adjust karta hai.

### 45. `hg_v3_tech_programming_044`
- Category: `tech_programming` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: SSL certificate verification disable karna (`verify=False`) kyun dangerous hai?
- Assistant: Man-in-the-middle (MITM) attack ka seedha risk — attacker encrypted traffic intercept ya tamper kar sakta hai.

### 46. `hg_v3_tech_programming_045`
- Category: `tech_programming` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: JSONL format `.json` array se large datasets mein better kyun hai?
- Assistant: Line-by-line streaming, easy append, aur ek corrupted line poori file parse hone se nahi rokti.

### 47. `hg_v3_tech_programming_046`
- Category: `tech_programming` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Unicode NFC normalization Hindi/accented text mein kyun karte hain?
- Assistant: Visually identical composed vs decomposed code points ko single canonical representation mein laata hai, matching aur dedup reliable ho jaata hai.

### 48. `hg_v3_tech_programming_047`
- Category: `tech_programming` | Words: `34` | Flags: `devanagari=NO, pii=NO`
- User: `str.splitlines()` JSONL reading mein subtle bug kyun la sakta hai?
- Assistant: Python ka `splitlines()` raw Unicode line separators (`\u2028`, `\u2029`) pe bhi split kar deta hai; strict `\n` file iteration safer hai.

### 49. `hg_v3_tech_programming_048`
- Category: `tech_programming` | Words: `21` | Flags: `devanagari=NO, pii=NO`
- User: API rate limiting kyun lagate hain servers?
- Assistant: Abuse, accidental loops aur overload se bachake availability fair rakhne ke liye.

### 50. `hg_v3_tech_programming_049`
- Category: `tech_programming` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Feature branch workflow solo project mein bhi useful hai kya?
- Assistant: Haan, experiments isolated rehte hain aur `main` hamesha clean working state mein rehta hai.

### 51. `hg_v3_tech_programming_050`
- Category: `tech_programming` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Environment variables (`.env`) mein API keys kyun rakhte hain?
- Assistant: Code mein hardcode karne se secrets Git history mein leak ho jaate hain; `.env` `.gitignore` mein rehna chahiye.

### 52. `hg_v3_tech_programming_051`
- Category: `tech_programming` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Big-O notation actually kya describe karta hai?
- Assistant: Input size `n` badhne par time ya memory requirement ki growth rate (worst/average asymptotic scaling).

### 53. `hg_v3_tech_programming_052`
- Category: `tech_programming` | Words: `22` | Flags: `devanagari=NO, pii=NO`
- User: Stack vs Queue ka real-world example?
- Assistant: Stack = plates pile (LIFO: browser Back button); Queue = ticket line (FIFO: task scheduler).

### 54. `hg_v3_tech_programming_053`
- Category: `tech_programming` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Python `dataclasses` boilerplate kaise kam karte hain?
- Assistant: `__init__`, `__repr__`, aur `__eq__` automatically generate ho jaate hain clean typed field definitions se.

### 55. `hg_v3_tech_programming_054`
- Category: `tech_programming` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Floating-point `0.1 + 0.2 == 0.3` False kyun hota hai?
- Assistant: Binary IEEE-754 representation `0.1` aur `0.2` ko exact store nahi kar paati; comparison ke liye `math.isclose()` use kar.

### 56. `hg_v3_tech_programming_055`
- Category: `tech_programming` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Atomic file save (`.tmp` + `replace`) checkpointing mein kyun zaroori hai?
- Assistant: Agar write ke beech crash ya disconnect ho jaaye toh purana valid checkpoint corrupt nahi hota.

### 57. `hg_v3_tech_programming_056`
- Category: `tech_programming` | Words: `22` | Flags: `devanagari=NO, pii=NO`
- User: Overfitting vs underfitting kaise pehchanein?
- Assistant: Low train loss + high val loss = overfitting; dono high = underfitting (model too small or undertrained).

### 58. `hg_v3_tech_programming_057`
- Category: `tech_programming` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Python `pathlib.Path` `os.path` se nicer kyun hai?
- Assistant: Object-oriented cross-platform path joining (`/`), suffix/parent helpers aur cleaner readability.

### 59. `hg_v3_tech_programming_058`
- Category: `tech_programming` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Test fixture isolation kyun zaroori hai?
- Assistant: Tests ek doosre ki global state pe depend na karein — `tempfile.TemporaryDirectory()` use karne se cleanup clean rehta hai.

### 60. `hg_v3_tech_programming_059`
- Category: `tech_programming` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Idempotent API ka matlab kya hota hai?
- Assistant: Same request ek baar ya paanch baar bhejo, server ka final state same rahega (e.g., GET, PUT, DELETE).

### 61. `hg_v3_tech_programming_060`
- Category: `tech_programming` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: DNS lookup fail (`getaddrinfo failed`) mostly kya batata hai?
- Assistant: Machine hostname resolve nahi kar pa rahi — offline network, firewall/sandbox block, ya typo domain.

### 62. `hg_v3_tech_programming_061`
- Category: `tech_programming` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Code review mein nitpicks vs real bugs kaise balance karein?
- Assistant: Correctness, security aur edge cases pe priority do; formatting style auto-formatter (Ruff) pe chhod do.

### 63. `hg_v3_tech_programming_062`
- Category: `tech_programming` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: `requirements.txt` vs `pyproject.toml`?
- Assistant: `pyproject.toml` modern Python standard metadata/tooling config hai; `requirements.txt` quick pip install snapshots ke liye handy rehta hai.

### 64. `hg_v3_tech_programming_063`
- Category: `tech_programming` | Words: `22` | Flags: `devanagari=NO, pii=NO`
- User: Regex greedy vs lazy (`.*` vs `.*?`)?
- Assistant: Greedy max possible text consume karta hai; lazy pehle valid match pe ruk jaata hai.

### 65. `hg_v3_tech_programming_064`
- Category: `tech_programming` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Pagination APIs mein kyun use hoti hai?
- Assistant: Ek response mein millions rows bhejne se timeout aur memory spike hota hai; chunked pages fast aur reliable hain.

### 66. `hg_v3_tech_programming_065`
- Category: `tech_programming` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Python `is` vs `==` mein farq?
- Assistant: `==` value equality check karta hai; `is` object identity (same memory object — e.g., `x is None`).

### 67. `hg_v3_tech_programming_066`
- Category: `tech_programming` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Determinism in ML tests kyun matter karta hai?
- Assistant: Fixed RNG seeds flaky failures hatate hain aur bug reproduction predictable banate hain.

### 68. `hg_v3_tech_programming_067`
- Category: `tech_programming` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: Context window size quadratic attention cost kyun badhata hai?
- Assistant: Standard self-attention har token ko har doosre token se compare karta hai (`T × T` matrix), so 4× context = 16× attention scores.

### 69. `hg_v3_tech_programming_068`
- Category: `tech_programming` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: SDPA / FlashAttention normal attention se faster kaise hai?
- Assistant: Full `T × T` matrix HBM memory mein materialize kiye bina tiled SRAM kernels mein compute karta hai, memory drastically kam hoti hai.

### 70. `hg_v3_tech_programming_069`
- Category: `tech_programming` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Checkpoint resume mein RNG state save kyun karein?
- Assistant: Dropout aur DataLoader shuffle sequence exact point se continue karne ke liye taaki reproducibility tight rahe.

### 71. `hg_v3_tech_programming_070`
- Category: `tech_programming` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: SQLite `PRAGMA foreign_keys = ON` explicitly kyun run karna padta hai?
- Assistant: Backward compatibility ke liye SQLite mein foreign-key enforcement default OFF hoti hai.

### 72. `hg_v3_tech_programming_071`
- Category: `tech_programming` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Git bisect kab lifesaver hota hai?
- Assistant: Jab pata ho old commit working tha aur new broken hai — binary search se exact bug-introducing commit jaldi mil jaata hai.

### 73. `hg_v3_tech_programming_072`
- Category: `tech_programming` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Python `try/except Exception` bina logging ke kyun bad practice hai?
- Assistant: Errors silently swallow ho jaate hain aur debugging nightmare ban jaata hai; specific exceptions pakad aur context log kar.

### 74. `hg_v3_tech_programming_073`
- Category: `tech_programming` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Thread safety basic concept?
- Assistant: Jab multiple threads shared mutable state access karein, locks/atomic ops ke bina race conditions corrupt data bana sakti hain.

### 75. `hg_v3_tech_programming_074`
- Category: `tech_programming` | Words: `29` | Flags: `devanagari=NO, pii=NO`
- User: Encoding `errors='replace'` silent corruption risk?
- Assistant: Invalid bytes `\ufffd` ban ke silently hide ho sakte hain; strict UTF-8 decode audit ke waqt problems jaldi pakadta hai.

### 76. `hg_v3_tech_programming_075`
- Category: `tech_programming` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: MinHash / Jaccard similarity deduplication mein kaise use hoti hai?
- Assistant: Documents ko n-gram shingle sets mein todke approximate overlap measure karte hain taaki near-duplicate paraphrases catch ho sakein.

### 77. `hg_v3_tech_programming_076`
- Category: `tech_programming` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: `dropout=0.0` unit tests mein kyun rakhte hain?
- Assistant: Random neuron masking off karne se forward pass deterministic aur gradient checks exact ho jaate hain.

### 78. `hg_v3_tech_programming_077`
- Category: `tech_programming` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Command-line `--dry-run` default rakhna kab smart hai?
- Assistant: Destructive, expensive ya irreversible workflows (file cleanup, training launches, migrations) mein accidental mistakes rokne ke liye.

### 79. `hg_v3_tech_programming_078`
- Category: `tech_programming` | Words: `23` | Flags: `devanagari=NO, pii=NO`
- User: Latency vs throughput mein difference?
- Assistant: Latency ek single request ka response time hai; throughput per second total completed requests/tokens hai.

### 80. `hg_v3_tech_programming_079`
- Category: `tech_programming` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: Python f-string debug trick (`f'{x=}'`)?
- Assistant: Variable ka naam aur value dono automatically print ho jaate hain — quick inspection mein super handy.

### 81. `hg_v3_tech_programming_080`
- Category: `tech_programming` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Static analysis (Ruff) runtime bugs kaise kam karta hai?
- Assistant: Unused imports, undefined names, risky idioms aur style drift ko code run hone se pehle hi flag kar deta hai.

### 82. `hg_v3_tech_programming_081`
- Category: `tech_programming` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Schema validation dataset ingestion se pehle kyun karein?
- Assistant: Missing fields, out-of-range token IDs aur unapproved provenance early fail hote hain — garbage-in/garbage-out bach jaata hai.

### 83. `hg_v3_tech_programming_082`
- Category: `tech_programming` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Tokenization mein Devanagari combining marks kyun sensitive hain?
- Assistant: Vowel signs (matras) base letters se attach hoti hain; split karne se character clusters toot ke awkward tokens ban jaate hain.

### 84. `hg_v3_tech_programming_083`
- Category: `tech_programming` | Words: `33` | Flags: `devanagari=NO, pii=NO`
- User: HTTP GET requests mein sensitive data URL query mein kyun nahi bhejte?
- Assistant: URLs server logs, browser history aur referrer headers mein plaintext record ho jaate hain; HTTPS POST body use kar.

### 85. `hg_v3_tech_programming_084`
- Category: `tech_programming` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: `lru_cache` Python mein kab kaam aata hai?
- Assistant: Pure deterministic expensive functions ke repeated inputs pe result memoize karke instant return deta hai.

### 86. `hg_v3_tech_programming_085`
- Category: `tech_programming` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Exponential backoff retries mein kyun better hai?
- Assistant: Struggling server pe hammering rokta hai aur transient blips ko recover hone ka time deta hai.

### 87. `hg_v3_tech_programming_086`
- Category: `tech_programming` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: Hash collision kya hota hai?
- Assistant: Do alag inputs same bucket/hash value map kar jaayein; good hash tables chaining ya open addressing se resolve karte hain.

### 88. `hg_v3_tech_programming_087`
- Category: `tech_programming` | Words: `28` | Flags: `devanagari=NO, pii=NO`
- User: `isinstance(True, int)` Python mein True kyun hai?
- Assistant: Kyunki `bool` `int` ka subclass hai — numeric validation mein `if isinstance(x, bool): raise TypeError` guard useful hai.

### 89. `hg_v3_tech_programming_088`
- Category: `tech_programming` | Words: `36` | Flags: `devanagari=NO, pii=NO`
- User: Line endings CRLF vs LF Windows/Linux repo mein issue kyun banate hain?
- Assistant: Git diffs noisy ho jaate hain aur hash mismatches aa sakte hain; `.gitattributes` aur explicit `newline='\n'` clean rakhte hain.

### 90. `hg_v3_tech_programming_089`
- Category: `tech_programming` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: Memory mapping / streaming datasets large corpora mein kyun important hai?
- Assistant: Limited RAM mein bhi terabyte-scale files ke small chunks sequentially process ho jaate hain.

### 91. `hg_v3_tech_programming_090`
- Category: `tech_programming` | Words: `30` | Flags: `devanagari=NO, pii=NO`
- User: Gradient accumulation GPU memory kaise bachata hai?
- Assistant: Chhote micro-batches ke gradients sum karke `k` steps baad ek optimizer step karta hai — bada effective batch bina OOM ke.

### 92. `hg_v3_tech_programming_091`
- Category: `tech_programming` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: `optimizer.zero_grad(set_to_none=True)` slightly faster kyun hai?
- Assistant: Zero-fill memset karne ki jagah gradient tensors ko `None` reset karta hai, memory traffic kam hota hai.

### 93. `hg_v3_tech_programming_092`
- Category: `tech_programming` | Words: `32` | Flags: `devanagari=NO, pii=NO`
- User: Pre-norm vs Post-norm Transformer stability difference?
- Assistant: Pre-norm (`norm` before attention/MLP) residual path clean rakhta hai isliye deep models bina heavy tuning ke smoothly train hote hain.

### 94. `hg_v3_tech_programming_093`
- Category: `tech_programming` | Words: `31` | Flags: `devanagari=NO, pii=NO`
- User: Embedding dimension `d_model` ko `n_heads` se divisible kyun rakhna padta hai?
- Assistant: Multi-head attention `d_model` ko `n_heads` equal `head_dim` slices mein split karta hai.

### 95. `hg_v3_tech_programming_094`
- Category: `tech_programming` | Words: `27` | Flags: `devanagari=NO, pii=NO`
- User: JSONL files mein `ensure_ascii=False` kyun useful hai?
- Assistant: Non-ASCII characters (`—`, `’`, Devanagari) readable UTF-8 mein store hote hain instead of bloated `\uXXXX` escapes.

### 96. `hg_v3_tech_programming_095`
- Category: `tech_programming` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: Config inheritance (`base.yaml` + override YAML) ka fayda?
- Assistant: Common defaults ek jagah rehte hain aur experiment presets chhote, diffable aur clean bante hain.

### 97. `hg_v3_tech_programming_096`
- Category: `tech_programming` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: `git status` aur `git diff` commit se pehle kyun dekhna chahiye?
- Assistant: Accidental temporary files, large artifacts ya secrets stage hone se bach jaate hain.

### 98. `hg_v3_tech_programming_097`
- Category: `tech_programming` | Words: `25` | Flags: `devanagari=NO, pii=NO`
- User: API backward compatibility kyun matter karti hai?
- Assistant: Existing callers aur tests bina toote naye features opt-in tarike se adopt kar sakte hain.

### 99. `hg_v3_tech_programming_098`
- Category: `tech_programming` | Words: `24` | Flags: `devanagari=NO, pii=NO`
- User: BM25 vs exact substring search advantage?
- Assistant: BM25 term frequency saturation, inverse document frequency aur length normalization use karke relevance rank karta hai.

### 100. `hg_v3_tech_programming_099`
- Category: `tech_programming` | Words: `26` | Flags: `devanagari=NO, pii=NO`
- User: SQLite WAL mode read/write concurrency kaise improve karta hai?
- Assistant: Write-Ahead Logging readers ko active writer ke saath block hone se bachata hai.
