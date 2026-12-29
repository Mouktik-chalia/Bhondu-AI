"""Build `notebooks/bhondu_v1_part15_kaggle.ipynb` directly from verified project modules & suites.

Reuses existing Part 14 data suites, manifests, and checkpoint manager while embedding the
repaired Part 15 modules (`bhondu_memory_v15.py`, `bhondu_local_rag_v15.py`, `part15_evaluation.py`).
Never mutates any Part 4–14 notebook, script, or checkpoint!
"""

from __future__ import annotations

import json
import os
from pathlib import Path

ROOT = Path(r"C:\Users\Mouktik\Desktop\LLM\bhondu-ai")
SCRIPTS = ROOT / "scripts"
DATA = ROOT / "data"
OUT_NB = ROOT / "notebooks" / "bhondu_v1_part15_kaggle.ipynb"


def _read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def _cell(ctype: str, src: str) -> dict:
    lines = src.splitlines(keepends=True)
    c = {"cell_type": ctype, "metadata": {}, "source": lines}
    if ctype == "code":
        c["execution_count"] = None
        c["outputs"] = []
    return c


def build_notebook() -> dict:
    # Load existing verified modules (dependencies first!)
    p9_cm_src = _read(SCRIPTS / "part9_checkpoint_manager.py") if (SCRIPTS / "part9_checkpoint_manager.py").exists() else ""
    bmem14_src = _read(SCRIPTS / "bhondu_memory_v14.py")
    bmem15_src = _read(SCRIPTS / "bhondu_memory_v15.py")
    brag14_src = _read(SCRIPTS / "bhondu_local_rag_v14.py")
    brag15_src = _read(SCRIPTS / "bhondu_local_rag_v15.py")
    eval14_src = _read(SCRIPTS / "part14_evaluation.py")
    eval15_src = _read(SCRIPTS / "part15_evaluation.py")

    # Protected suites & manifests
    en20 = _read(DATA / "part13" / "part13_en20_baseline.json")
    inloop20 = _read(DATA / "part13" / "part13_inloop_probes_20.json")
    eval210 = _read(DATA / "part12" / "part12_eval_suite.json")
    diag110 = _read(DATA / "part14" / "part14_diagnostic_suite.json")
    stress_v1 = _read(DATA / "part13" / "bhondu_real_chat_stress_test_v1.json")
    stress_v2 = _read(DATA / "part14" / "part14_stress_test_v2_varied.json")
    stress_v3 = _read(DATA / "part14" / "part14_stress_test_v3_unseen.json")
    kb14 = _read(DATA / "part14" / "part14_local_knowledge_kb.jsonl")
    ckpt_man = _read(DATA / "part14" / "part14_checkpoint_manifest_baseline.json")
    ds_man = _read(DATA / "part14" / "part14_dataset_manifest.json")

    # Fall back to extracting part9_checkpoint_manager from part14 notebook if not standalone
    if not p9_cm_src:
        p14_nb = json.loads(_read(ROOT / "notebooks" / "bhondu_v1_part14_kaggle.ipynb"))
        c2 = "".join(p14_nb["cells"][2]["source"])
        idx = c2.find("_EMBED_P9_CM = ")
        if idx != -1:
            end = c2.find("\n_EMBED_BMEM14", idx)
            p9_cm_src_lit = c2[idx + len("_EMBED_P9_CM = "):end].strip()
            p9_cm_src = eval(p9_cm_src_lit)  # trusted local notebook literal

    cells = []

    # CELL 0 — Markdown overview
    cells.append(_cell("markdown", """# Bhondu AI — V1 Part 15 (Controlled Capability-Repair Experiment)

**Objective:** Improve the **actual 80.9M-parameter `BhonduLLM` model**, not just its supporting application.

### Confirmed Part 14 Fixes Integrated in Part 15
1. **Inference `<|eos|>` parity (`ConversationEngineV15`):** Training puts `<|eos|>` after every assistant turn; Part 14 inference omitted it. Fixed!
2. **Stale-filter user-fact preservation:** Part 14 deleted user intro turn `st_03` because its assistant reply repeated `"Good evening!"`. Fixed!
3. **`abstention_guard` history isolation:** Part 14 appended canned refusals into `self.history`, contaminating later math/travel turns (`v2_17`, `v3_17`, `v3_18`). Fixed + separately reported (`neural_abstention_passes` vs `guard_blocked_abstentions`).
4. **No silent parent fallback:** Primary parent = **`part13_sft_best` (`6e20f428df4acaab`)**; control parent = **`part11_best` (`4af45392cd97`)**; `part9_best` added to `_hf_targets`.
5. **Phase 2 Controlled Overfit Proof:** Runs 5-example learning proof (factual QA, 2-turn memory, correction, valid JSON, Roman Hinglish) **before** full SFT.
6. **Phase 3 Data Repair:** Reconciles `583→576` Hinglish (`"Haan."` single-word backchannel bug), removes near-dup split overlaps, checks QASC `answerKey`, expands bare `"I'm sorry"` cliché audit, keeps pending skills / unverified teacher / CPT / DPO **OFF**, and keeps `RAG` strictly gated (`0` verified docs = `UNAVAILABLE`).
7. **Deterministic Checkpoint Selection:** Greedy (`temperature=0.0`) `INLOOP-20` with `val_bal <= parent_val_bal * 1.02` guard (prevents Part 14's step-40 noise selection) and identical `max_new_tokens=180` across training & evaluation.
"""))

    # CELL 1 — Environment, GPU probe & locked Part 15 config
    cells.append(_cell("code", """# @title Cell 1 — Environment, GPU Probe & Locked Part 15 Configuration
import os, json, platform, random, sys, torch
from datetime import datetime, timezone

CODE_VERSION = "part15.0"
SEED = 42
random.seed(SEED)
torch.manual_seed(SEED)
if torch.cuda.is_available():
    torch.cuda.manual_seed_all(SEED)

# Training runs automatically when Phase 2 overfit proof & readiness gates pass!
RUN_MODE = "TRAIN"
RUN_TRAINING = True
assert RUN_MODE in ("TRAIN", "EVAL_ONLY")

# Locked Part 15 Parent Strategy (NO silent fallback!)
PRIMARY_PARENT = "part13_sft_best"          # SHA prefix 6e20f428df4acaab (41/80 DIAG-110, 64/151 EVAL-210)
CONTROL_PARENT = "part11_best"              # SHA prefix 4af45392cd97 (controlled comparison branch)
RUN_CONTROL_BRANCH_P11 = True               # Branch C: same data & config from Part 11

# Locked Strict Defaults (NEVER silently changed!)
INCLUDE_PENDING_SKILLS_PACK = False         # Disabled pending owner review
INCLUDE_UNVERIFIED_TEACHER_SFT = False      # Disabled
RUN_OFFLINE_TEACHER_DATA_GEN = False        # Disabled by default
RUN_CPT_ABLATION = False                    # Disabled (Part 13 CPT regressed both languages)
RUN_EXPERIMENTAL_DPO = False                # Disabled (Part 13 98-pair DPO regressed INLOOP & 36-turn)
ALLOW_EXPERIMENTAL_UNVERIFIED_RAG = False   # Strict: 92/92 pending KB facts EXCLUDED -> RAG UNAVAILABLE
FETCH_LIVE_HF_VERIFIED = True               # CohereLabs/aya_dataset(eng), allenai/qasc, tau/commonsense_qa
PULL_MISSING_CKPTS_FROM_HF = True           # Read-only pull from private HF backup
ENABLE_PRIVATE_HF_BACKUP = True
HF_BACKUP_REPO_ID = "mouktik6782/Bhondu-AI"
USE_KV_CACHE_IF_VERIFIED = True

# Silent Kaggle Secret HF_TOKEN loader
HF_TOKEN_LOADED = False
try:
    from kaggle_secrets import UserSecretsClient
    _t = UserSecretsClient().get_secret("HF_TOKEN")
    if _t:
        os.environ["HF_TOKEN"] = _t
        HF_TOKEN_LOADED = True
    del _t
except Exception:
    pass

RUN_ID = "bhondu_v1_part15_" + datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
WORK_DIR = "/kaggle/working/bhondu-v1-part15" if os.path.exists("/kaggle/working") else os.path.abspath("./bhondu-v1-part15")
LIB_DIR = os.path.join(WORK_DIR, "lib")
CKPT_DIR = os.path.join(WORK_DIR, "checkpoints", "part15")
REPORT_DIR = os.path.join(WORK_DIR, "reports")
DATA_WORK_DIR = os.path.join(WORK_DIR, "data")
TRANSCRIPT_DIR = os.path.join(REPORT_DIR, "stress_test_transcripts")
DIAG_DIR = os.path.join(REPORT_DIR, "phase1_diagnostics")
for _d in (WORK_DIR, LIB_DIR, CKPT_DIR, REPORT_DIR, DATA_WORK_DIR, TRANSCRIPT_DIR, DIAG_DIR):
    os.makedirs(_d, exist_ok=True)

EXPECTED_TOKENIZER_SHA256 = "5201306d0eb08075c17a795e69082ce9c2c60eed49315b4b817b63ca59b282c0"
EXPECTED_80M_PARAMS = 80_898_560
KNOWN_PARENT_SHA = {
    "part9_best": "1445d195",
    "part11_best": "4af45392",
    "part13_sft_best": "6e20f428",
    "part13_dpo": "6c9af2a2",
}

# Locked baseline decoding matching Part 12/13/14 for fair apples-to-apples comparisons!
BASELINE_DECODING = {
    "max_new_tokens": 180,
    "temperature": 0.45,
    "top_k": 32,
    "top_p": 0.9,
    "repetition_penalty": 1.12,
    "no_repeat_ngram_size": 3,
}
# Deterministic greedy decoding for noisy-free in-loop checkpoint selection!
INLOOP_GREEDY_DECODING = {
    "max_new_tokens": 180,
    "temperature": 0.0,
    "top_k": 0,
    "top_p": 1.0,
    "repetition_penalty": 1.12,
    "no_repeat_ngram_size": 3,
}

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
GPU_CC = torch.cuda.get_device_capability(0) if DEVICE == "cuda" else (0, 0)
USE_BF16 = (DEVICE == "cuda" and GPU_CC[0] >= 8 and torch.cuda.is_bf16_supported())
USE_FP16 = (DEVICE == "cuda" and not USE_BF16)
AMP_DTYPE = torch.bfloat16 if USE_BF16 else (torch.float16 if USE_FP16 else torch.float32)

TRAIN_CONFIG = {
    "seq_len": 512,
    "micro_bs": 4,
    "grad_accum": 8,                     # eff_bs = 32 conversations/step
    "weight_decay": 0.01,
    "grad_clip": 1.0,
    "warmup_frac": 0.10,
    "use_grad_checkpoint": True,
    "eval_every_steps": 40,
    "early_stop_patience": 4,
    "max_val_bal_regression_factor": 1.02,  # Prevents Part 14 step-40 loss-spike selection!
    "lr": 1.0e-5,                        # Conservative LR for already-converged P13/P11 parents
    "min_lr_ratio": 0.15,
    "epochs": 1.0,
    "val_en_weight": 0.70,
    "val_hi_weight": 0.30,
    "hi_upsample": 1,                    # Do NOT repeatedly duplicate 583 Hinglish rows!
    "multiturn_upsample": 2,
    "oasst_max_asst_chars": 1400,
    "weights": {
        "en_human": 1.00,
        "en_multiturn": 1.20,
        "en_rag_grounded": 1.00,
        "hi_retention": 1.25,
    },
}

assert not INCLUDE_PENDING_SKILLS_PACK and not INCLUDE_UNVERIFIED_TEACHER_SFT
assert not RUN_CPT_ABLATION and not RUN_EXPERIMENTAL_DPO and not ALLOW_EXPERIMENTAL_UNVERIFIED_RAG

print(f"[PART 15.0 CONFIG] RUN_ID={RUN_ID} | MODE={RUN_MODE} | PRIMARY={PRIMARY_PARENT} | CONTROL={CONTROL_PARENT} (enabled={RUN_CONTROL_BRANCH_P11})")
print(f"[DEVICE] {DEVICE} | GPU={torch.cuda.get_device_name(0) if DEVICE=='cuda' else None} | CC={GPU_CC} | AMP={AMP_DTYPE} | HF_TOKEN={HF_TOKEN_LOADED}")
print(f"[STRICT DEFAULTS OK] pending_skills=False | unverified_teacher=False | CPT=False | DPO=False | unverified_rag=False")
print("[DONE] Cell 1 completed")
"""))

    # CELL 2 — Embedded Part 15 modules, suites & manifests
    embed_code = "\n".join([
        "# @title Cell 2 — Embedded Part 15 Modules (v15 Repaired Engine/RAG/Eval), Protected Suites & Manifests",
        "import json, os, sys",
        "sys.path.insert(0, LIB_DIR)",
        f"_FILES = {{",
        f"    'part9_checkpoint_manager.py': {p9_cm_src!r},",
        f"    'bhondu_memory_v14.py': {bmem14_src!r},",
        f"    'bhondu_memory_v15.py': {bmem15_src!r},",
        f"    'bhondu_local_rag_v14.py': {brag14_src!r},",
        f"    'bhondu_local_rag_v15.py': {brag15_src!r},",
        f"    'part14_evaluation.py': {eval14_src!r},",
        f"    'part15_evaluation.py': {eval15_src!r},",
        f"    'part13_en20_baseline.json': {en20!r},",
        f"    'part13_inloop_probes_20.json': {inloop20!r},",
        f"    'part12_eval_suite.json': {eval210!r},",
        f"    'part14_diagnostic_suite.json': {diag110!r},",
        f"    'bhondu_real_chat_stress_test_v1.json': {stress_v1!r},",
        f"    'part14_stress_test_v2_varied.json': {stress_v2!r},",
        f"    'part14_stress_test_v3_unseen.json': {stress_v3!r},",
        f"    'part14_local_knowledge_kb.jsonl': {kb14!r},",
        f"    'part14_checkpoint_manifest_baseline.json': {ckpt_man!r},",
        f"    'part14_dataset_manifest.json': {ds_man!r},",
        "}",
        "for _fn, _content in _FILES.items():",
        "    with open(os.path.join(LIB_DIR, _fn), 'w', encoding='utf-8') as _f:",
        "        _f.write(_content)",
        "import part9_checkpoint_manager as p9_cm",
        "import bhondu_memory_v15 as bmem15",
        "import bhondu_local_rag_v15 as brag15",
        "import part15_evaluation as p15_eval",
        "EN20_SUITE   = json.load(open(os.path.join(LIB_DIR, 'part13_en20_baseline.json'), encoding='utf-8'))['scenarios']",
        "INLOOP_20    = json.load(open(os.path.join(LIB_DIR, 'part13_inloop_probes_20.json'), encoding='utf-8'))['scenarios']",
        "EVAL_210     = json.load(open(os.path.join(LIB_DIR, 'part12_eval_suite.json'), encoding='utf-8'))['scenarios']",
        "DIAG_110     = json.load(open(os.path.join(LIB_DIR, 'part14_diagnostic_suite.json'), encoding='utf-8'))['scenarios']",
        "STRESS_V1    = json.load(open(os.path.join(LIB_DIR, 'bhondu_real_chat_stress_test_v1.json'), encoding='utf-8'))",
        "STRESS_V2    = json.load(open(os.path.join(LIB_DIR, 'part14_stress_test_v2_varied.json'), encoding='utf-8'))",
        "STRESS_V3    = json.load(open(os.path.join(LIB_DIR, 'part14_stress_test_v3_unseen.json'), encoding='utf-8'))",
        "KB14_PATH    = os.path.join(LIB_DIR, 'part14_local_knowledge_kb.jsonl')",
        "CKPT_MAN_P14 = json.load(open(os.path.join(LIB_DIR, 'part14_checkpoint_manifest_baseline.json'), encoding='utf-8'))",
        "DS_MAN_P14   = json.load(open(os.path.join(LIB_DIR, 'part14_dataset_manifest.json'), encoding='utf-8'))",
        "LOCAL_RAG    = brag15.LocalFactRetrieverV15(KB14_PATH, allow_unverified=ALLOW_EXPERIMENTAL_UNVERIFIED_RAG)",
        "assert len(EN20_SUITE)==20 and len(INLOOP_20)==20 and len(EVAL_210)==210 and len(DIAG_110)==110",
        "assert len(STRESS_V1['turns'])==36 and len(STRESS_V2['turns'])==36 and len(STRESS_V3['turns'])==36",
        "print('[MODULES READY] v15 Engine/RAG/Eval + all protected suites loaded')",
        "print('[RAG STATUS]', LOCAL_RAG.status_dict())",
        "print('[DONE] Cell 2 completed')",
    ])
    cells.append(_cell("code", embed_code))

    # CELL 3 — Checkpoint lineage discovery (NO silent fallback, includes part9_best!)
    cells.append(_cell("code", """# @title Cell 3 — Verified Checkpoint Lineage Discovery (NO Silent Fallback!)
import glob, json, os, torch

def find_all(pattern):
    hits = []
    for base in ("/kaggle/input", "/kaggle/working", DATA_WORK_DIR):
        if os.path.exists(base):
            hits.extend(sorted(glob.glob(os.path.join(base, "**", pattern), recursive=True)))
    seen, out = set(), []
    for h in hits:
        if h not in seen and os.path.exists(h):
            seen.add(h); out.append(h)
    return out

def find_first(cands, pat=None):
    for p in cands:
        if p and os.path.exists(p): return p
    if pat:
        h = find_all(pat)
        if h: return h[0]
    return None

def inspect_80m_ckpt(p):
    try:
        meta = torch.load(p, map_location="cpu", weights_only=True)
        cfg_d = meta.get("config", {})
        if not isinstance(cfg_d, dict): return None
        if (int(cfg_d.get("vocab_size", 0)) == 8192 and int(cfg_d.get("block_size", 0)) == 512
                and int(cfg_d.get("n_layer", 0)) == 26 and int(cfg_d.get("n_head", 0)) == 8
                and int(cfg_d.get("n_kv_head", 0)) == 4 and int(cfg_d.get("n_embd", 0)) == 512):
            sd = meta.get("model", {})
            n_params = sum(int(t.numel()) for t in sd.values()) if isinstance(sd, dict) else 0
            sha = p9_cm.sha256_file(p)
            return str(meta.get("run_id", "")), str(meta.get("stage", "")), int(meta.get("step", -1)), sha, n_params
    except Exception:
        pass
    return None

FOUND_80M = {}
CKPT_META = {}
for pat in ("best.pt", "best_skills.pt", "best_val_loss.pt", "dpo_candidate.pt"):
    for p in find_all(pat):
        pn = p.replace("\\\\", "/").lower()
        if "checkpoints/part15" in pn: continue
        info = inspect_80m_ckpt(p)
        if info is None: continue
        rid = pn + " " + info[0].lower()
        is_dpo = ("dpo_candidate" in pn or "dpo" in info[1].lower())
        key = None
        if "part14" in rid:
            if "best_val_loss" in pn: key = "part14_best_val_loss"
            elif "best_skills" in pn: key = "part14_best_skills"
        elif "part13" in rid:
            key = "part13_dpo" if is_dpo else "part13_sft_best"
        elif "part12" in rid:
            key = "part12_dpo" if is_dpo else "part12_sft_best"
        elif "part11" in rid:
            key = "part11_best"
        elif "part9" in rid:
            key = "part9_best"
        if key and key not in FOUND_80M:
            FOUND_80M[key] = p
            CKPT_META[key] = {"run_id": info[0], "stage": info[1], "step": info[2], "sha256": info[3], "n_params": info[4]}

# Read-only pull from private HF backup (NOW INCLUDES part9_best & part14 checkpoints!)
if PULL_MISSING_CKPTS_FROM_HF and HF_TOKEN_LOADED and HF_BACKUP_REPO_ID.strip():
    from huggingface_hub import hf_hub_download
    _hf_ro = os.path.join(WORK_DIR, "hf_cache_readonly")
    os.makedirs(_hf_ro, exist_ok=True)
    _hf_targets = [
        ("part13_sft_best",      "bhondu_v1_part13_20261227_105353/best_skills.pt"),
        ("part13_dpo",           "bhondu_v1_part13_20261227_105353/dpo_candidate.pt"),
        ("part11_best",          "bhondu_v1_part11_20261227_081002/best.pt"),
        ("part12_sft_best",      "bhondu_v1_part12_20261227_091500/best.pt"),
        ("part12_dpo",           "bhondu_v1_part12_20261227_091500/dpo_candidate.pt"),
        ("part14_best_skills",   "bhondu_v1_part14_20261228_023712/best_skills.pt"),
        ("part14_best_val_loss", "bhondu_v1_part14_20261228_023712/best_val_loss.pt"),
        ("part9_best",           "bhondu_v1_part9/best.pt"),
    ]
    _tok_hf = os.environ.get("HF_TOKEN")
    for _k, _repo_path in _hf_targets:
        if _k in FOUND_80M: continue
        try:
            _dl = hf_hub_download(repo_id=HF_BACKUP_REPO_ID, filename=_repo_path, repo_type="model", token=_tok_hf, local_dir=os.path.join(_hf_ro, _k))
            _info = inspect_80m_ckpt(_dl) if os.path.exists(_dl) else None
            if _info is not None:
                FOUND_80M[_k] = _dl
                CKPT_META[_k] = {"run_id": _info[0], "stage": _info[1], "step": _info[2], "sha256": _info[3], "n_params": _info[4]}
                print(f"  [HF PULL OK] {_k:22s} sha={_info[3][:16]}... step={_info[2]}")
        except Exception as _he:
            print(f"  [HF PULL SKIP] {_k:22s}: {type(_he).__name__}")

# Strict parent assertions — NO silent fallback like Part 14!
assert PRIMARY_PARENT in FOUND_80M, f"REQUIRED PRIMARY_PARENT {PRIMARY_PARENT} missing! Found={sorted(FOUND_80M)}"
assert CKPT_META[PRIMARY_PARENT]["sha256"].startswith(KNOWN_PARENT_SHA[PRIMARY_PARENT]), (
    f"SHA mismatch for {PRIMARY_PARENT}: {CKPT_META[PRIMARY_PARENT]['sha256'][:16]} != {KNOWN_PARENT_SHA[PRIMARY_PARENT]}"
)
if RUN_CONTROL_BRANCH_P11:
    assert CONTROL_PARENT in FOUND_80M, f"REQUIRED CONTROL_PARENT {CONTROL_PARENT} missing!"
    assert CKPT_META[CONTROL_PARENT]["sha256"].startswith(KNOWN_PARENT_SHA[CONTROL_PARENT])

TOK_PATH = find_first([], "tokenizer_8k.json")
BASE_TRAIN_JSONL = find_first([], "unified_train.jsonl")
assert TOK_PATH and os.path.exists(TOK_PATH), "Missing tokenizer_8k.json!"
assert BASE_TRAIN_JSONL and os.path.exists(BASE_TRAIN_JSONL), "Missing part-8 unified_train.jsonl!"
BASE_DATA_DIR = os.path.dirname(os.path.abspath(BASE_TRAIN_JSONL))
BASE_VAL_JSONL = os.path.join(BASE_DATA_DIR, "unified_validation.jsonl")
BASE_TEST_JSONL = os.path.join(BASE_DATA_DIR, "unified_test.jsonl")
assert os.path.exists(BASE_VAL_JSONL) and os.path.exists(BASE_TEST_JSONL)

print("[VERIFIED CHECKPOINTS]")
for k in sorted(FOUND_80M):
    m = CKPT_META[k]
    print(f"  - {k:22s} | sha={m['sha256'][:16]}... | params={m['n_params']:,} | step={m['step']}")
print(f"[DATA DIR OK] {BASE_DATA_DIR}")
print("[DONE] Cell 3 completed")
"""))

    # CELL 4 — Tokenizer, BhonduLLM, KV-cache & EXACT train/infer `<|eos|>` parity check
    cells.append(_cell("code", """# @title Cell 4 — ByteBPETokenizer, 80.9M BhonduLLM, KV-Cache Check & Train/Infer EOS Parity Assert
from dataclasses import dataclass
import json, re, torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.checkpoint import checkpoint as grad_checkpoint

SPECIAL_TOKENS = ["<|pad|>", "<|eos|>", "<|user|>", "<|assistant|>"]
PRETOKENIZE_RE = re.compile(r" ?[A-Za-z]+| ?[0-9]+| ?[^\\sA-Za-z0-9]+|\\n+|\\s+")
SPECIAL_SPLIT_RE = re.compile("(" + "|".join(re.escape(t) for t in SPECIAL_TOKENS) + ")")

class ByteBPETokenizer:
    def __init__(self, merges=None):
        self.special_to_id = {tok: i for i, tok in enumerate(SPECIAL_TOKENS)}
        self.id_to_special = {i: tok for i, tok in enumerate(SPECIAL_TOKENS)}
        self.byte_offset = len(SPECIAL_TOKENS); self.merges = merges or []
        self.merge_map = {(a, b): nid for a, b, nid in self.merges}
        self.token_bytes = {self.byte_offset + b: bytes([b]) for b in range(256)}
        for a, b, nid in self.merges: self.token_bytes[nid] = self.token_bytes[a] + self.token_bytes[b]
    @property
    def vocab_size(self): return self.byte_offset + 256 + len(self.merges)
    @property
    def pad_id(self): return self.special_to_id["<|pad|>"]
    @property
    def eos_id(self): return self.special_to_id["<|eos|>"]
    def encode(self, text, allow_special_tokens=True):
        ids, cache, mm, off = [], {}, self.merge_map, self.byte_offset
        segments = SPECIAL_SPLIT_RE.split(text) if allow_special_tokens else [text]
        for seg in segments:
            if not seg: continue
            if allow_special_tokens:
                sp = self.special_to_id.get(seg)
                if sp is not None: ids.append(sp); continue
            for piece in PRETOKENIZE_RE.findall(seg):
                c = cache.get(piece)
                if c is not None: ids.extend(c); continue
                seq = [off + b for b in piece.encode("utf-8")]
                while len(seq) >= 2:
                    br = bp = None
                    for i in range(len(seq) - 1):
                        r = mm.get((seq[i], seq[i + 1]))
                        if r is not None and (br is None or r < br): br, bp = r, (seq[i], seq[i + 1])
                    if bp is None: break
                    a, b = bp; ns, i = [], 0
                    while i < len(seq):
                        if i + 1 < len(seq) and seq[i] == a and seq[i + 1] == b: ns.append(br); i += 2
                        else: ns.append(seq[i]); i += 1
                    seq = ns
                cache[piece] = seq; ids.extend(seq)
        return ids
    def decode(self, ids):
        parts, buf = [], bytearray()
        for tid in ids:
            if tid in self.id_to_special:
                if buf: parts.append(buf.decode("utf-8", errors="replace")); buf.clear()
                parts.append(self.id_to_special[tid])
            elif tid in self.token_bytes: buf.extend(self.token_bytes[tid])
        if buf: parts.append(buf.decode("utf-8", errors="replace"))
        return "".join(parts)
    @classmethod
    def load(cls, path):
        d = json.load(open(path, encoding="utf-8"))
        return cls(merges=[(int(a), int(b), int(n)) for a, b, n in d["merges"]])

@dataclass
class ModelConfig:
    vocab_size: int = 8192; block_size: int = 512; n_layer: int = 26
    n_head: int = 8; n_kv_head: int = 4; n_embd: int = 512; dropout: float = 0.05

class RMSNorm(nn.Module):
    def __init__(self, dim, eps=1e-6):
        super().__init__(); self.eps = eps; self.weight = nn.Parameter(torch.ones(dim))
    def forward(self, x):
        xf = x.float()
        return (xf * torch.rsqrt(xf.pow(2).mean(-1, keepdim=True) + self.eps) * self.weight.float()).to(dtype=x.dtype)

def precompute_rope(dim, max_seq_len, theta=10000.0):
    freqs = 1.0 / (theta ** (torch.arange(0, dim, 2).float() / dim))
    a = torch.outer(torch.arange(max_seq_len).float(), freqs); return torch.cos(a), torch.sin(a)

def apply_rope(x, cos, sin, pos_offset=0):
    T = x.size(2)
    c = cos[pos_offset:pos_offset + T].unsqueeze(0).unsqueeze(0).to(device=x.device, dtype=x.dtype)
    s = sin[pos_offset:pos_offset + T].unsqueeze(0).unsqueeze(0).to(device=x.device, dtype=x.dtype)
    x1, x2 = x[..., ::2], x[..., 1::2]
    return torch.stack([x1 * c - x2 * s, x1 * s + x2 * c], dim=-1).flatten(-2)

class GroupedQueryAttention(nn.Module):
    def __init__(self, cfg):
        super().__init__(); self.n_head, self.n_kv_head = cfg.n_head, cfg.n_kv_head
        self.n_rep = cfg.n_head // cfg.n_kv_head; self.head_dim = cfg.n_embd // cfg.n_head
        self.wq = nn.Linear(cfg.n_embd, cfg.n_head * self.head_dim, bias=False)
        self.wk = nn.Linear(cfg.n_embd, cfg.n_kv_head * self.head_dim, bias=False)
        self.wv = nn.Linear(cfg.n_embd, cfg.n_kv_head * self.head_dim, bias=False)
        self.wo = nn.Linear(cfg.n_embd, cfg.n_embd, bias=False); self.drop = cfg.dropout
    def forward(self, x, cos, sin, kv_cache=None, pos_offset=0):
        B, T, C = x.shape
        q = apply_rope(self.wq(x).view(B, T, self.n_head, self.head_dim).transpose(1, 2), cos, sin, pos_offset)
        k = apply_rope(self.wk(x).view(B, T, self.n_kv_head, self.head_dim).transpose(1, 2), cos, sin, pos_offset)
        v = self.wv(x).view(B, T, self.n_kv_head, self.head_dim).transpose(1, 2)
        if kv_cache is not None:
            pk, pv = kv_cache; k = torch.cat([pk, k], dim=2); v = torch.cat([pv, v], dim=2)
            new_cache = (k, v); is_c = False
        else:
            new_cache = (k, v) if not self.training else None; is_c = True
        k_exp = k.repeat_interleave(self.n_rep, dim=1) if self.n_rep > 1 else k
        v_exp = v.repeat_interleave(self.n_rep, dim=1) if self.n_rep > 1 else v
        out = F.scaled_dot_product_attention(q, k_exp, v_exp, dropout_p=self.drop if self.training else 0.0, is_causal=is_c)
        return self.wo(out.transpose(1, 2).contiguous().view(B, T, C)), new_cache

class SwiGLU(nn.Module):
    def __init__(self, cfg):
        super().__init__(); hid = ((int(cfg.n_embd * 8 / 3) + 63) // 64) * 64
        self.w_gate = nn.Linear(cfg.n_embd, hid, bias=False); self.w_up = nn.Linear(cfg.n_embd, hid, bias=False)
        self.w_down = nn.Linear(hid, cfg.n_embd, bias=False); self.drop = nn.Dropout(cfg.dropout)
    def forward(self, x): return self.drop(self.w_down(F.silu(self.w_gate(x)) * self.w_up(x)))

class TransformerBlock(nn.Module):
    def __init__(self, cfg):
        super().__init__(); self.norm1 = RMSNorm(cfg.n_embd); self.attn = GroupedQueryAttention(cfg)
        self.norm2 = RMSNorm(cfg.n_embd); self.mlp = SwiGLU(cfg)
    def forward(self, x, cos, sin, kv_cache=None, pos_offset=0):
        a, nc = self.attn(self.norm1(x), cos, sin, kv_cache=kv_cache, pos_offset=pos_offset)
        x = x + a; return x + self.mlp(self.norm2(x)), nc

class BhonduLLM(nn.Module):
    def __init__(self, cfg, use_grad_checkpoint=False):
        super().__init__(); self.cfg = cfg; self.use_grad_checkpoint = use_grad_checkpoint
        self.tok_emb = nn.Embedding(cfg.vocab_size, cfg.n_embd)
        self.blocks = nn.ModuleList([TransformerBlock(cfg) for _ in range(cfg.n_layer)])
        self.norm_f = RMSNorm(cfg.n_embd)
        self.lm_head = nn.Linear(cfg.n_embd, cfg.vocab_size, bias=False)
        self.tok_emb.weight = self.lm_head.weight
        cos, sin = precompute_rope(cfg.n_embd // cfg.n_head, cfg.block_size)
        self.register_buffer("rope_cos", cos, persistent=False)
        self.register_buffer("rope_sin", sin, persistent=False)
    def _block_train(self, blk, x): return blk(x, self.rope_cos, self.rope_sin, None, 0)[0]
    def forward(self, idx, targets=None):
        x = self.tok_emb(idx)
        for b in self.blocks:
            if self.use_grad_checkpoint and self.training: x = grad_checkpoint(self._block_train, b, x, use_reentrant=False)
            else: x, _ = b(x, self.rope_cos, self.rope_sin, None, 0)
        logits = self.lm_head(self.norm_f(x))
        loss = None if targets is None else F.cross_entropy(logits.reshape(-1, logits.size(-1)), targets.reshape(-1), ignore_index=-100)
        return logits, loss
    def forward_kv(self, idx, kv_caches=None, pos_offset=0):
        x = self.tok_emb(idx); nc = []
        for i, b in enumerate(self.blocks):
            x, c_out = b(x, self.rope_cos, self.rope_sin, kv_cache=(None if kv_caches is None else kv_caches[i]), pos_offset=pos_offset)
            nc.append(c_out)
        return self.lm_head(self.norm_f(x)), nc
    def _sample_next(self, logits, generated, temperature, top_k, top_p, repetition_penalty, no_repeat_ngram_size):
        logits = logits.clone().float()
        if repetition_penalty != 1.0 and generated:
            for tid in set(generated):
                logits[0, tid] = logits[0, tid] * repetition_penalty if logits[0, tid] < 0 else logits[0, tid] / repetition_penalty
        if no_repeat_ngram_size >= 2 and len(generated) >= no_repeat_ngram_size - 1:
            prefix = tuple(generated[-(no_repeat_ngram_size - 1):])
            for i in range(len(generated) - no_repeat_ngram_size + 1):
                if tuple(generated[i:i + no_repeat_ngram_size - 1]) == prefix:
                    logits[0, generated[i + no_repeat_ngram_size - 1]] = -float("inf")
        if temperature <= 0.0: return torch.argmax(logits, dim=-1, keepdim=True)
        logits = logits / max(temperature, 1e-5)
        if top_k and top_k > 0:
            v, _ = torch.topk(logits, min(top_k, logits.size(-1)))
            logits[logits < v[:, [-1]]] = -float("inf")
        probs = F.softmax(logits, dim=-1)
        if top_p and 0.0 < top_p < 1.0:
            sp, si = torch.sort(probs, descending=True)
            rem = torch.cumsum(sp, dim=-1) > top_p; rem[..., 0] = False; sp[rem] = 0.0
            sp = sp / sp.sum(-1, keepdim=True).clamp(min=1e-12)
            return si.gather(-1, torch.multinomial(sp, 1))
        return torch.multinomial(probs, 1)
    @torch.no_grad()
    def generate(self, idx, max_new_tokens=180, temperature=0.45, top_k=32, top_p=0.90, repetition_penalty=1.12, no_repeat_ngram_size=3, eos_id=None, return_meta=False):
        self.eval(); generated = []; stop_reason = "max_new_tokens"
        for _ in range(max_new_tokens):
            logits = self(idx[:, -self.cfg.block_size:])[0][:, -1, :]
            nxt = self._sample_next(logits, generated, temperature, top_k, top_p, repetition_penalty, no_repeat_ngram_size)
            tid = int(nxt.item()); idx = torch.cat([idx, nxt], dim=1)
            if eos_id is not None and tid == eos_id: stop_reason = "eos"; break
            generated.append(tid)
        return (idx, stop_reason) if return_meta else idx
    @torch.no_grad()
    def generate_kv(self, idx, max_new_tokens=180, temperature=0.45, top_k=32, top_p=0.90, repetition_penalty=1.12, no_repeat_ngram_size=3, eos_id=None, return_meta=False):
        self.eval(); room = self.cfg.block_size - max_new_tokens
        if room < 32 or idx.size(1) > room:
            return self.generate(idx[:, -max(32, room):], max_new_tokens, temperature, top_k, top_p, repetition_penalty, no_repeat_ngram_size, eos_id, return_meta)
        lf, caches = self.forward_kv(idx, None, 0); pos = idx.size(1); logits = lf[:, -1, :]
        generated = []; stop_reason = "max_new_tokens"; out_idx = idx
        for _ in range(max_new_tokens):
            nxt = self._sample_next(logits, generated, temperature, top_k, top_p, repetition_penalty, no_repeat_ngram_size)
            tid = int(nxt.item()); out_idx = torch.cat([out_idx, nxt], dim=1)
            if eos_id is not None and tid == eos_id: stop_reason = "eos"; break
            generated.append(tid)
            if pos >= self.cfg.block_size: stop_reason = "context_limit"; break
            ls, caches = self.forward_kv(nxt, caches, pos); logits = ls[:, -1, :]; pos += 1
        return (out_idx, stop_reason) if return_meta else out_idx

def smart_generate_meta(m, idx, **kw):
    return m.generate_kv(idx, return_meta=True, **kw) if (KV_CACHE_VERIFIED and hasattr(m, "generate_kv")) else m.generate(idx, return_meta=True, **kw)

def load_bhondu_ckpt(path, device="cpu", use_grad_checkpoint=False):
    ck = torch.load(path, map_location="cpu", weights_only=True)
    m = BhonduLLM(ModelConfig(**ck["config"]), use_grad_checkpoint=use_grad_checkpoint)
    m.load_state_dict(ck["model"], strict=True)
    assert m.tok_emb.weight.data_ptr() == m.lm_head.weight.data_ptr()
    assert sum(p.numel() for p in m.parameters()) == EXPECTED_80M_PARAMS
    return m.to(device), ck

tokenizer = ByteBPETokenizer.load(TOK_PATH)
TOKENIZER_SHA256 = p9_cm.sha256_file(TOK_PATH)
assert TOKENIZER_SHA256 == EXPECTED_TOKENIZER_SHA256
assert tokenizer.vocab_size == 8192 and tokenizer.pad_id == 0 and tokenizer.eos_id == 1
assert tokenizer.eos_id not in tokenizer.encode("<|eos|>", allow_special_tokens=False)
for _s in [
    "Hey! Good evening — how is your day going?",
    "I'm Kabir, I live in Jaipur, my parrot is named Kiwi, and I love iced lemon tea.",
    '{"pet": "parrot", "name": "Kiwi", "city": "Pune"}',
    "Aur bhai, sab theek hai? Aaj bahut thakaan ho rahi hai.",
    "Explain what RAM does vs what an SSD does in simple everyday words.",
    "I bought 3 notebooks for $4 each and paid with a $20 bill.",
]:
    assert tokenizer.decode(tokenizer.encode(_s, allow_special_tokens=False)) == _s

def encode_sft_pair_v15(messages, tok, max_len=512):
    turns = []
    for m in messages:
        role = m["role"]
        hdr = tok.encode(f"<|{role}|>\\n", allow_special_tokens=True)
        body = tok.encode(m["content"].strip() + "\\n", allow_special_tokens=False)
        if role == "assistant":
            turns.append((hdr + body + [tok.eos_id], [-100] * len(hdr) + body + [tok.eos_id]))
        else:
            turns.append((hdr + body, [-100] * (len(hdr) + len(body))))
    while len(turns) > 2 and sum(len(t[0]) for t in turns) > max_len + 1:
        turns.pop(0)
        while len(turns) > 2 and turns[0][0][0] != tok.special_to_id["<|user|>"]:
            turns.pop(0)
    ids, lbs = [], []
    for ti, tl in turns: ids.extend(ti); lbs.extend(tl)
    if len(ids) > max_len + 1:
        ids = ids[:max_len] + [tok.eos_id]; lbs = lbs[:max_len] + [tok.eos_id]
    if len(ids) < 2: return None
    x, y = ids[:-1], lbs[1:]
    return (x, y) if any(t != -100 for t in y) else None

# CRITICAL v15 ASSERT: Exact train == infer prompt prefix parity (including <|eos|> after prior assistant turns!)
conv_engine_v15 = bmem15.ConversationEngineV15(block_size=TRAIN_CONFIG["seq_len"], max_turns_window=36, eos_between_turns=True)
_sample_mt = [
    {"role": "user", "content": "My dog is named Toby."},
    {"role": "assistant", "content": "Nice, Toby is a great name!"},
    {"role": "user", "content": "What is my dog's name?"},
    {"role": "assistant", "content": "Your dog's name is Toby."},
]
_tx, _ty = encode_sft_pair_v15(_sample_mt, tokenizer, 512)
_asst_hdr = tokenizer.encode("<|assistant|>\\n", allow_special_tokens=True)
_inf = conv_engine_v15.build_prompt_ids(_sample_mt[:-1], tokenizer, max_new_tokens=180)
assert _tx[:len(_inf.token_ids)] == _inf.token_ids, "TRAIN/INFER PROMPT PREFIX MISMATCH!"
assert _inf.eos_after_prior_assistant is True
print("[TRAIN==INFER PARITY PASS] Exact token-by-token match verified INCLUDING <|eos|> after prior assistant turn!")

# KV-cache check on PRIMARY_PARENT
_m_test, _ = load_bhondu_ckpt(FOUND_80M[PRIMARY_PARENT], device=DEVICE)
_m_test.eval()
KV_CACHE_VERIFIED = False
if USE_KV_CACHE_IF_VERIFIED:
    max_kv_diff = 0.0
    with torch.inference_mode():
        for txt in ["<|user|>\\nList 3 colors.\\n<|assistant|>\\nRed", "<|user|>\\nAur bhai?\\n<|assistant|>\\nSab badhiya"]:
            inp = torch.tensor([tokenizer.encode(txt)], dtype=torch.long, device=DEVICE)
            lr, _ = _m_test(inp); lp, cc = _m_test.forward_kv(inp, None, 0)
            max_kv_diff = max(max_kv_diff, float((lr - lp).abs().max().item()))
            pos = inp.size(1); cur = inp
            for ex in tokenizer.encode(" and blue, green"):
                nxt = torch.tensor([[ex]], dtype=torch.long, device=DEVICE); cur = torch.cat([cur, nxt], dim=1)
                lf, _ = _m_test(cur); ls, cc = _m_test.forward_kv(nxt, cc, pos)
                max_kv_diff = max(max_kv_diff, float((lf[:, -1, :] - ls[:, -1, :]).abs().max().item())); pos += 1
    tol = 1e-2 if DEVICE == "cuda" else 1e-4
    KV_CACHE_VERIFIED = max_kv_diff < tol
    print(f"[KV-CACHE TEST] max_abs_logit_diff={max_kv_diff:.3e} | VERIFIED={KV_CACHE_VERIFIED}")
del _m_test
if DEVICE == "cuda": torch.cuda.empty_cache()
print("[DONE] Cell 4 completed")
"""))

    # CELL 5 — Phase 1: Deep Inference Failure Diagnosis (EOS OFF vs EOS ON!)
    cells.append(_cell("code", """# @title Cell 5 — Phase 1: Deep Inference Failure Diagnosis (Part 14 vs Repaired v15 EOS Parity!)
import json, os, torch

def make_gen_cb(m):
    def _gen(p_ids, dc):
        inp = torch.tensor([p_ids], dtype=torch.long, device=DEVICE)
        with torch.inference_mode(), torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=(DEVICE == "cuda")):
            out, sr = smart_generate_meta(
                m, inp,
                max_new_tokens=int(dc["max_new_tokens"]),
                temperature=float(dc["temperature"]),
                top_k=int(dc["top_k"]),
                top_p=float(dc["top_p"]),
                repetition_penalty=float(dc["repetition_penalty"]),
                no_repeat_ngram_size=int(dc["no_repeat_ngram_size"]),
                eos_id=tokenizer.eos_id,
            )
        return out[0, len(p_ids):].tolist(), sr
    return _gen

def run_stress_v15(m, proto, mode_name, ckpt_sha="", engine=None, decoding=None, seed=SEED):
    torch.manual_seed(seed)
    if torch.cuda.is_available(): torch.cuda.manual_seed_all(seed)
    sess = bmem15.ChatSessionV15(
        engine=(engine or conv_engine_v15), tokenizer=tokenizer, generate_fn=make_gen_cb(m),
        decoding=dict(decoding or proto["baseline_decoding"]), mode=mode_name,
        retriever=(LOCAL_RAG if mode_name == "memory_rag" else None),
        checkpoint_sha256=ckpt_sha, tokenizer_sha256=TOKENIZER_SHA256,
    )
    for t in proto["turns"]:
        sess.send(t["user"], turn_id=t["id"])
    ev = p15_eval.evaluate_stress_transcript_v15(proto, sess.transcript)
    return ev, sess.transcript

# Controlled A/B diagnosis on PRIMARY_PARENT: exact Part 14 (no EOS between turns) vs repaired v15 (EOS between turns!)
_pm, _ = load_bhondu_ckpt(FOUND_80M[PRIMARY_PARENT], device=DEVICE)
_pm.eval()
_psha = CKPT_META[PRIMARY_PARENT]["sha256"]
_eng_no_eos = bmem15.ConversationEngineV15(block_size=TRAIN_CONFIG["seq_len"], max_turns_window=36, eos_between_turns=False)

PHASE1_REPORT = {"checkpoint": PRIMARY_PARENT, "sha256": _psha, "comparisons": {}}
for _lbl, _eng, _mode in [
    ("p14_format_no_eos__raw",    _eng_no_eos,     "raw_baseline"),
    ("p15_eos_fixed__raw",        conv_engine_v15, "raw_baseline"),
    ("p15_eos_fixed__memory",     conv_engine_v15, "memory"),
]:
    _ev, _tr = run_stress_v15(_pm, STRESS_V1, _mode, ckpt_sha=_psha, engine=_eng)
    PHASE1_REPORT["comparisons"][_lbl] = {
        "passes": _ev["objective_passes"], "total": _ev["turns_evaluated"],
        "stale_repeats": _ev["stale_repeat_count"],
        "neural_abstention": _ev["neural_abstention_passes"],
        "guard_blocked_abst": _ev["guard_blocked_abstentions"],
        "gates_ok": _ev["all_release_gates_passed"],
    }
    json.dump({"label": _lbl, "evaluation": _ev, "transcript": _tr}, open(os.path.join(DIAG_DIR, f"phase1_v1_{_lbl}.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print(f"  [PHASE 1 {_lbl:26s}] {_ev['objective_passes']:2d}/36 | stale={_ev['stale_repeat_count']:2d} | neural_abst={_ev['neural_abstention_passes']} guard={_ev['guard_blocked_abstentions']}")

json.dump(PHASE1_REPORT, open(os.path.join(REPORT_DIR, "part15_phase1_diagnosis.json"), "w", encoding="utf-8"), indent=2)
del _pm
if DEVICE == "cuda": torch.cuda.empty_cache()
print("[DONE] Cell 5 (Phase 1 Diagnosis) completed")
"""))

    # CELL 6 — Phase 2: Controlled Overfit / Learning Proof Experiment
    cells.append(_cell("code", """# @title Cell 6 — Phase 2: Controlled 5-Example Overfit Proof (Proves Pipeline Learns BEFORE Full SFT!)
import json, math, os, torch, torch.nn.functional as F

def collate_dynamic(batch, pad_id, device):
    max_l = max(len(it[0]) for it in batch)
    pad_l = min(TRAIN_CONFIG["seq_len"], ((max_l + 15) // 16) * 16)
    xs, ys, ws = [], [], []
    for x, y, w in batch:
        pn = pad_l - len(x)
        xs.append(x + [pad_id] * pn); ys.append(y + [-100] * pn); ws.append(w)
    return (torch.tensor(xs, dtype=torch.long, device=device),
            torch.tensor(ys, dtype=torch.long, device=device),
            torch.tensor(ws, dtype=torch.float32, device=device))

def per_example_weighted_loss(logits, targets, weights):
    B, T, V = logits.shape
    tl = F.cross_entropy(logits.reshape(-1, V), targets.reshape(-1), ignore_index=-100, reduction="none").reshape(B, T)
    mask = (targets != -100).float()
    per_ex = (tl * mask).sum(dim=1) / mask.sum(dim=1).clamp(min=1.0)
    return (per_ex * weights).sum() / weights.sum().clamp(min=1e-6)

def build_adamw_grouped(m, lr, weight_decay=0.01):
    decay, no_decay, seen = [], [], set()
    for name, p in m.named_parameters():
        if not p.requires_grad or id(p) in seen: continue
        seen.add(id(p))
        if p.ndim >= 2 and "norm" not in name and "tok_emb" not in name and "lm_head" not in name: decay.append(p)
        else: no_decay.append(p)
    return torch.optim.AdamW([{"params": decay, "weight_decay": weight_decay}, {"params": no_decay, "weight_decay": 0.0}], lr=lr, betas=(0.9, 0.95))

# 5 synthetic PIPELINE-ONLY diagnostic examples (distinct from ALL eval/stress tests!)
OVERFIT_PROBES = [
    {"id": "ov_fact", "messages": [{"role": "user", "content": "What is the chemical symbol for copper?"}, {"role": "assistant", "content": "The chemical symbol for copper is Cu."}]},
    {"id": "ov_mem",  "messages": [{"role": "user", "content": "Hi, my name is Arjun and my turtle is named Shelly."}, {"role": "assistant", "content": "Nice to meet you, Arjun! Shelly is a fun name for a turtle."}, {"role": "user", "content": "What is my turtle's name?"}, {"role": "assistant", "content": "Your turtle's name is Shelly."}]},
    {"id": "ov_corr", "messages": [{"role": "user", "content": "I live in Surat."}, {"role": "assistant", "content": "Got it, you live in Surat."}, {"role": "user", "content": "Update: I moved from Surat to Nagpur."}, {"role": "assistant", "content": "Updated! You live in Nagpur now."}]},
    {"id": "ov_json", "messages": [{"role": "user", "content": 'Return valid JSON only with keys "fruit" and "color" for a ripe banana.'}, {"role": "assistant", "content": '{"fruit": "banana", "color": "yellow"}'}]},
    {"id": "ov_hi",   "messages": [{"role": "user", "content": "Arre dost, aaj bahut dhoop hai, kya piyun?"}, {"role": "assistant", "content": "Thanda nimbu paani ya chhaach piyo, garmi mein aaram milega."}]},
]

_om, _ = load_bhondu_ckpt(FOUND_80M[PRIMARY_PARENT], device=DEVICE, use_grad_checkpoint=False)
_om.train()
_opt_ov = build_adamw_grouped(_om, lr=5e-5, weight_decay=0.0)
_ov_enc = [encode_sft_pair_v15(ex["messages"], tokenizer, 512) + (1.0,) for ex in OVERFIT_PROBES]
_xb, _yb, _wb = collate_dynamic(_ov_enc, tokenizer.pad_id, DEVICE)

with torch.no_grad():
    _lg0, _ = _om(_xb)
    _init_loss = float(per_example_weighted_loss(_lg0, _yb, _wb).item())
_p0 = _om.blocks[0].attn.wq.weight.detach().clone()

for _st in range(1, 36):
    _opt_ov.zero_grad(set_to_none=True)
    with torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=(DEVICE == "cuda")):
        _lg, _ = _om(_xb); _loss = per_example_weighted_loss(_lg, _yb, _wb)
    assert torch.isfinite(_loss)
    _loss.backward()
    _gn = float(torch.nn.utils.clip_grad_norm_(_om.parameters(), 1.0).item())
    _opt_ov.step()

_final_loss = float(_loss.item())
_param_delta = float((_om.blocks[0].attn.wq.weight.detach() - _p0).abs().max().item())

# Save/reload parity check & greedy recall check on all 5 probes!
_ov_ckpt = os.path.join(WORK_DIR, "phase2_overfit_diag.pt")
torch.save({"model": {k: v.detach().cpu() for k, v in _om.state_dict().items()}, "config": {"vocab_size": _om.cfg.vocab_size, "block_size": _om.cfg.block_size, "n_layer": _om.cfg.n_layer, "n_head": _om.cfg.n_head, "n_kv_head": _om.cfg.n_kv_head, "n_embd": _om.cfg.n_embd, "dropout": _om.cfg.dropout}}, _ov_ckpt)
del _om, _opt_ov
_om2, _ = load_bhondu_ckpt(_ov_ckpt, device=DEVICE)
_om2.eval()
_ov_results = []
for ex in OVERFIT_PROBES:
    _b = conv_engine_v15.build_prompt_ids(ex["messages"][:-1], tokenizer, max_new_tokens=64)
    _inp = torch.tensor([_b.token_ids], dtype=torch.long, device=DEVICE)
    _out, _sr = smart_generate_meta(_om2, _inp, max_new_tokens=64, temperature=0.0, top_k=0, top_p=1.0, repetition_penalty=1.0, no_repeat_ngram_size=0, eos_id=tokenizer.eos_id)
    _gen, _ = bmem15.strip_stop_tokens(tokenizer.decode(_out[0, len(_b.token_ids):].tolist()))
    _exp = ex["messages"][-1]["content"]
    _match = (_gen.strip().lower() == _exp.strip().lower())
    _ov_results.append({"id": ex["id"], "exact_match": _match, "expected": _exp, "generated": _gen, "stop": _sr})
    print(f"  [OVERFIT {ex['id']:7s}] match={str(_match):5s} | gen={_gen[:80]}")

os.remove(_ov_ckpt)
del _om2
if DEVICE == "cuda": torch.cuda.empty_cache()

PHASE2_OVERFIT_PASS = (_final_loss < _init_loss * 0.25) and (_param_delta > 0) and (sum(r["exact_match"] for r in _ov_results) >= 4)
PHASE2_REPORT = {"init_loss": round(_init_loss, 4), "final_loss": round(_final_loss, 4), "param_max_delta": _param_delta, "exact_matches": sum(r["exact_match"] for r in _ov_results), "total": len(_ov_results), "passed": PHASE2_OVERFIT_PASS, "details": _ov_results}
json.dump(PHASE2_REPORT, open(os.path.join(REPORT_DIR, "part15_phase2_overfit.json"), "w", encoding="utf-8"), indent=2)
print(f"[PHASE 2 OVERFIT RESULT] init={_init_loss:.4f} -> final={_final_loss:.4f} | matches={PHASE2_REPORT['exact_matches']}/5 | PASSED={PHASE2_OVERFIT_PASS}")
assert PHASE2_OVERFIT_PASS, "Phase 2 overfit proof FAILED — do NOT start full SFT until training pipeline bug is fixed!"
print("[DONE] Cell 6 (Phase 2 Overfit Proof) completed")
"""))

    # CELL 7 — Phase 3: Rights-Gated Data Repair, Audit & Zero-Leakage Splits
    cells.append(_cell("code", """# @title Cell 7 — Phase 3: Rights-Gated Dataset Repair (583 Reconciled, Near-Dup Clean, Bare 'I'm sorry' Audit, Effective Token Share)
import hashlib, json, os, random, re
from collections import Counter

SCRIPT_LEAK_RE = re.compile(r"[\\u0900-\\u097F\\u0A00-\\u0A7F\\u0B80-\\u0BFF\\u0C00-\\u0C7F\\u0400-\\u04FF\\u0600-\\u06FF]")
BOLD_PAIR_RE = re.compile(r"\\*\\*([^*]{1,200})\\*\\*")
# Expanded v15 cliché filter: catches bare apology loops too!
BAD_ASST_RE = re.compile(
    r"(i'?m sorry to hear that|i'?m so sorry to hear that|"
    r"i'?m sorry,?\\s+but i (?:don'?t|do not|cannot|can'?t|am not)|"
    r"i am sorry,?\\s+but i (?:don'?t|do not|cannot|can'?t|am not)|"
    r"^\\s*i'?m sorry[,.!]\\s*|"
    r"as an ai language model|i am an ai language model|i'?m a large language model|"
    r"i'?m a language model|i'?m not really sure about that|"
    r"don'?t have the ability to|information on my website|"
    r"please do not hesitate to reach out|report misinformation|<tool_call>)",
    re.IGNORECASE,
)
LOW_ENTROPY_SPAM_RE = re.compile(r"^(?:got it|okay,? added those|noted|sure|ok|thanks|yes|no)[.!]*$", re.IGNORECASE)

def strip_plain(t):
    t = (t or "").replace("\\r\\n", "\\n").replace("\\r", "\\n")
    t = BOLD_PAIR_RE.sub(r"\\1", t).replace("**", "").replace("__", "")
    return re.sub(r"(?m)^\\s*\\*\\s+", "- ", t).strip()

def norm_t(t): return re.sub(r"\\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", (t or "").lower())).strip()
def tokset_t(t): return {w for w in norm_t(t).split() if len(w) >= 2}
def jaccard_t(a, b): return (len(a & b) / len(a | b)) if (a and b) else 0.0
# Fix Part 14 'Haan.' bug: ignore 1-word backchannels in cross-split user_set matching!
def substantive_user_set(r):
    return {norm_t(m["content"]) for m in r.get("messages", []) if m.get("role") == "user" and len(norm_t(m.get("content", "")).split()) >= 2}
def last_user_norm(r):
    us = [norm_t(m["content"]) for m in r.get("messages", []) if m.get("role") == "user" and norm_t(m.get("content", ""))]
    return us[-1] if us else ""
def load_jl(p):
    with open(p, encoding="utf-8") as f: return [json.loads(l) for l in f if l.strip()]

DROP_LOG = []; q_stats = Counter()

def clean_record(rec, max_asst_chars=None, drop_spam=True):
    rid = rec.get("record_id", "unknown"); msgs = []
    for m in rec.get("messages", []):
        role = m.get("role")
        if role not in ("user", "assistant"): continue
        txt = strip_plain(m.get("content", ""))
        if not txt or SCRIPT_LEAK_RE.search(txt):
            q_stats["script_or_empty_drop"] += 1; DROP_LOG.append({"id": rid, "reason": "script_or_empty"}); return None
        if role == "assistant":
            if drop_spam and LOW_ENTROPY_SPAM_RE.match(txt):
                q_stats["low_entropy_spam_drop"] += 1; DROP_LOG.append({"id": rid, "reason": "spam"}); return None
            if max_asst_chars and len(txt) > max_asst_chars:
                q_stats["too_verbose_drop"] += 1; return None
            if BAD_ASST_RE.search(txt):
                q_stats["cliche_or_sorry_drop"] += 1; DROP_LOG.append({"id": rid, "reason": "cliche_or_sorry"}); return None
        msgs.append({"role": role, "content": txt})
    while msgs and msgs[0]["role"] != "user": msgs.pop(0)
    while msgs and msgs[-1]["role"] != "assistant": msgs.pop()
    if len(msgs) < 2: return None
    out = dict(rec); out["messages"] = msgs; return out

def mk_rec(rid, msgs, lang, src, lic, cat, role_tag="en_human"):
    return {"record_id": rid, "messages": msgs, "language": lang, "source_name": src, "license": lic, "category": cat, "role_tag": role_tag}

# Unit test QASC answerKey conversion logic before fetching!
def convert_qasc_row(ex, idx):
    q = str(ex.get("question") or "").strip(); cf = str(ex.get("combinedfact") or "").strip()
    ak = str(ex.get("answerKey") or "").strip()
    ch = ex.get("choices") or {}; labels, texts = ch.get("label") or [], ch.get("text") or []
    if len(q) < 15 or len(cf) < 12 or not labels or ak not in labels or len(labels) != len(texts):
        return None
    ans_txt = str(texts[labels.index(ak)]).strip()
    opts = ", ".join(f"{l}) {t}" for l, t in zip(labels, texts))
    cf_s = cf if cf.endswith(".") else cf + "."
    return mk_rec(f"qasc_{idx}", [{"role": "user", "content": f"{q}\\nChoices: {opts}"}, {"role": "assistant", "content": f"{ak}) {ans_txt}. {cf_s}"}], "en", "allenai_qasc", "cc-by-4.0", "explanation")

_qt = convert_qasc_row({"question": "What gas do plants absorb during photosynthesis?", "combinedfact": "plants absorb carbon dioxide", "answerKey": "B", "choices": {"label": ["A", "B"], "text": ["oxygen", "carbon dioxide"]}}, 0)
assert _qt is not None and _qt["messages"][1]["content"].startswith("B) carbon dioxide.")
assert convert_qasc_row({"question": "Valid long enough question?", "combinedfact": "some valid fact here", "answerKey": "Z", "choices": {"label": ["A", "B"], "text": ["x", "y"]}}, 1) is None
print("[QASC CONVERTER UNIT TEST PASS]")

max_oasst = TRAIN_CONFIG["oasst_max_asst_chars"]
p8_tr = [c for r in load_jl(BASE_TRAIN_JSONL) if (c := clean_record(r, max_asst_chars=(max_oasst if "oasst" in str(r.get("source_name","")).lower() else None))) is not None]
p8_va = [c for r in load_jl(BASE_VAL_JSONL) if (c := clean_record(r, drop_spam=False)) is not None]
p8_te = [c for r in load_jl(BASE_TEST_JSONL) if (c := clean_record(r, drop_spam=False)) is not None]
for r in p8_tr + p8_va + p8_te:
    if r.get("language") == "roman_hinglish": r["role_tag"] = "hi_retention"
    elif len(r.get("messages", [])) >= 4: r["role_tag"] = "en_multiturn"
    else: r["role_tag"] = "en_human"

HF_FETCH_REPORT = {}
hf_tr = []
if FETCH_LIVE_HF_VERIFIED:
    from datasets import load_dataset
    try:
        ds = load_dataset("CohereLabs/aya_dataset", split="train")
        out_en, out_hi, seen = [], [], set()
        for i, ex in enumerate(ds):
            lc = str(ex.get("language_code") or ex.get("language") or "").lower()
            inp = str(ex.get("inputs") or "").strip(); tgt = str(ex.get("targets") or "").strip()
            if len(inp) < 12 or len(tgt) < 8 or len(tgt) > 900: continue
            k = norm_t(inp)
            if not k or k in seen: continue
            if lc in ("eng", "english"):
                c = clean_record(mk_rec(f"aya_en_{i}", [{"role": "user", "content": inp}, {"role": "assistant", "content": tgt}], "en", "cohere_aya_eng", "apache-2.0", "factual_qa"))
                if c is not None: seen.add(k); out_en.append(c)
            elif lc in ("hin", "hindi") and not SCRIPT_LEAK_RE.search(inp + tgt) and "mera naam" not in tgt.lower():
                c = clean_record(mk_rec(f"aya_hi_{i}", [{"role": "user", "content": inp}, {"role": "assistant", "content": tgt}], "roman_hinglish", "cohere_aya_hin_roman", "apache-2.0", "roman_hinglish", "hi_retention"))
                if c is not None: seen.add(k); out_hi.append(c)
        random.Random(1501).shuffle(out_en); out_en = out_en[:1000]
        hf_tr.extend(out_en); hf_tr.extend(out_hi[:200])
        HF_FETCH_REPORT["aya"] = {"en": len(out_en), "roman_hi": len(out_hi[:200])}
    except Exception as e:
        HF_FETCH_REPORT["aya"] = {"err": f"{type(e).__name__}: {str(e)[:120]}"}
    try:
        ds = load_dataset("allenai/qasc", split="train")
        out, skipped = [], 0
        for i, ex in enumerate(ds):
            r = convert_qasc_row(ex, i)
            if r is None: skipped += 1; continue
            c = clean_record(r)
            if c is not None: out.append(c)
        random.Random(1502).shuffle(out); out = out[:1200]
        hf_tr.extend(out); HF_FETCH_REPORT["qasc"] = {"rows": len(out), "skipped_bad_ak": skipped}
    except Exception as e:
        HF_FETCH_REPORT["qasc"] = {"err": f"{type(e).__name__}: {str(e)[:120]}"}
    try:
        ds = load_dataset("tau/commonsense_qa", split="train")
        out = []
        for i, ex in enumerate(ds):
            q = str(ex.get("question") or "").strip(); ak = str(ex.get("answerKey") or "").strip()
            ch = ex.get("choices") or {}; labels, texts = ch.get("label") or [], ch.get("text") or []
            if not q.endswith("?") or ak not in labels or len(texts) < 3: continue
            ans_txt = str(texts[labels.index(ak)]).strip()
            opts = ", ".join(f"{l}) {t}" for l, t in zip(labels, texts))
            c = clean_record(mk_rec(f"csqa_{i}", [{"role": "user", "content": f"{q}\\nChoose the best option: {opts}"}, {"role": "assistant", "content": f"{ak}) {ans_txt}."}], "en", "tau_commonsense_qa", "mit", "instruction_following"))
            if c is not None: out.append(c)
        random.Random(1503).shuffle(out); out = out[:400]
        hf_tr.extend(out); HF_FETCH_REPORT["csqa"] = {"rows": len(out)}
    except Exception as e:
        HF_FETCH_REPORT["csqa"] = {"err": f"{type(e).__name__}: {str(e)[:120]}"}

blocked_eval_last = (
    {norm_t(sc["messages"][-1]["content"]) for sc in (EN20_SUITE + INLOOP_20 + EVAL_210 + DIAG_110)}
    | {norm_t(t["user"]) for t in (STRESS_V1["turns"] + STRESS_V2["turns"] + STRESS_V3["turns"])}
)
blocked_eval_last.discard("")
blocked_toksets = [tokset_t(x) for x in blocked_eval_last if len(x.split()) >= 4]

def dedup_and_block(rows, blocked_last, blocked_subst=None, blocked_toks_extra=None):
    seen, out, dropped = set(), [], 0
    bl_s = blocked_subst or set()
    ex_ts = blocked_toks_extra or []
    for r in rows:
        lu = last_user_norm(r)
        if not lu or lu in blocked_last or (substantive_user_set(r) & bl_s):
            dropped += 1; DROP_LOG.append({"id": r.get("record_id","?"), "reason": "exact_overlap"}); continue
        lts = tokset_t(" ".join(m["content"] for m in r["messages"] if m["role"] == "user"))
        if len(lts) >= 4 and (any(jaccard_t(lts, bt) >= 0.75 for bt in blocked_toksets) or any(jaccard_t(lts, bt) >= 0.75 for bt in ex_ts)):
            dropped += 1; DROP_LOG.append({"id": r.get("record_id","?"), "reason": "near_dup_075"}); continue
        key = norm_t(r["messages"][0]["content"]) + "||" + lu + "||" + norm_t(r["messages"][-1]["content"][:50])
        if key in seen: dropped += 1; continue
        seen.add(key); out.append(r)
    return out, dropped

sp_te, d_te = dedup_and_block(p8_te, blocked_eval_last)
te_s = set().union(*(substantive_user_set(r) for r in sp_te)) if sp_te else set()
te_ts = [tokset_t(" ".join(m["content"] for m in r["messages"] if m["role"] == "user")) for r in sp_te]
sp_va, d_va = dedup_and_block(p8_va, blocked_eval_last, te_s, [s for s in te_ts if len(s) >= 4])
va_s = set().union(*(substantive_user_set(r) for r in sp_va)) if sp_va else set()
va_ts = [tokset_t(" ".join(m["content"] for m in r["messages"] if m["role"] == "user")) for r in sp_va]
sp_tr, d_tr = dedup_and_block(p8_tr + hf_tr, blocked_eval_last, te_s | va_s, [s for s in (te_ts + va_ts) if len(s) >= 4])
splits = {"train": sp_tr, "val": sp_va, "test": sp_te}

# Raw & Effective post-upsample token share accounting
def make_stage_pool_v15(rows, seed=42):
    rng = random.Random(seed)
    mt = [r for r in rows if r.get("role_tag") == "en_multiturn"]
    en_h = [r for r in rows if r.get("role_tag") == "en_human"]
    hi_h = [r for r in rows if r.get("role_tag") == "hi_retention"]
    pool = en_h + (mt * TRAIN_CONFIG["multiturn_upsample"]) + (hi_h * TRAIN_CONFIG["hi_upsample"])
    rng.shuffle(pool); return pool

eff_pool_preview = make_stage_pool_v15(splits["train"], seed=1500)
raw_tok, eff_tok = Counter(), Counter()
for r in splits["train"]:
    raw_tok[r.get("role_tag", "en_human")] += sum(len(tokenizer.encode(m["content"] + "\\n", allow_special_tokens=False)) + 1 for m in r["messages"] if m["role"] == "assistant")
for r in eff_pool_preview:
    eff_tok[r.get("role_tag", "en_human")] += sum(len(tokenizer.encode(m["content"] + "\\n", allow_special_tokens=False)) + 1 for m in r["messages"] if m["role"] == "assistant")

print("[SPLITS]", {k: len(v) for k, v in splits.items()}, "| dropped:", {"tr": d_tr, "va": d_va, "te": d_te})
print("[CLEANING STATS]", dict(q_stats))
print("[HI IN TRAIN]", sum(1 for r in splits["train"] if r.get("language") == "roman_hinglish"))
print("[RAW TOK SHARE]", {k: f"{v:,} ({100*v/max(1,sum(raw_tok.values())):.1f}%)" for k, v in sorted(raw_tok.items())})
print("[EFFECTIVE POST-UPSAMPLE TOK SHARE]", {k: f"{v:,} ({100*v/max(1,sum(eff_tok.values())):.1f}%)" for k, v in sorted(eff_tok.items())})
json.dump({"splits": {k: len(v) for k, v in splits.items()}, "dropped": {"tr": d_tr, "va": d_va, "te": d_te}, "cleaning": dict(q_stats), "hf_fetch": HF_FETCH_REPORT, "raw_tok": dict(raw_tok), "eff_tok": dict(eff_tok)}, open(os.path.join(REPORT_DIR, "part15_dataset_manifest.json"), "w", encoding="utf-8"), indent=2)
print("[DONE] Cell 7 (Phase 3 Data Repair) completed")
"""))

    # CELL 8 — Phase 4: Controlled Training Branches (Primary P13 SFT vs Control P11)
    cells.append(_cell("code", """# @title Cell 8 — Phase 4: Controlled Training Branches (Branch B: from part13_sft_best | Branch C: from part11_best)
import json, math, os, random, time, torch

def encode_pool(rows):
    out = []
    for r in rows:
        enc = encode_sft_pair_v15(r["messages"], tokenizer, TRAIN_CONFIG["seq_len"])
        if enc is not None:
            w = TRAIN_CONFIG["weights"].get(r.get("role_tag", "en_human"), 1.0)
            out.append((enc[0], enc[1], w))
    return out

def eval_val_en_hi(m, ve_pool, vh_pool, bs=4):
    m.eval()
    def _one(pool):
        if not pool: return float("nan")
        tot, n = 0.0, 0
        with torch.inference_mode(), torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=(DEVICE == "cuda")):
            for i in range(0, len(pool), bs):
                xb, yb, wb = collate_dynamic(pool[i:i+bs], tokenizer.pad_id, DEVICE)
                lg, _ = m(xb); l = per_example_weighted_loss(lg, yb, torch.ones_like(wb))
                if torch.isfinite(l): tot += float(l.item()) * xb.size(0); n += xb.size(0)
        return (tot / n) if n else float("nan")
    ven, vhi = _one(ve_pool), _one(vh_pool)
    bal = (TRAIN_CONFIG["val_en_weight"] * ven + TRAIN_CONFIG["val_hi_weight"] * vhi) if (math.isfinite(ven) and math.isfinite(vhi)) else ven
    m.train(); return bal, ven, vhi

# Deterministic greedy INLOOP-20 matching Cell 9 max_new_tokens=180!
def eval_inloop_20_greedy(m):
    m.eval(); passed = 0
    with torch.inference_mode(), torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=(DEVICE == "cuda")):
        for sc in INLOOP_20:
            built = conv_engine_v15.build_prompt_ids(sc["messages"], tokenizer, max_new_tokens=INLOOP_GREEDY_DECODING["max_new_tokens"])
            inp = torch.tensor([built.token_ids], dtype=torch.long, device=DEVICE)
            out, _ = smart_generate_meta(m, inp, max_new_tokens=INLOOP_GREEDY_DECODING["max_new_tokens"], temperature=0.0, top_k=0, top_p=1.0, repetition_penalty=INLOOP_GREEDY_DECODING["repetition_penalty"], no_repeat_ngram_size=INLOOP_GREEDY_DECODING["no_repeat_ngram_size"], eos_id=tokenizer.eos_id)
            txt, _ = bmem15.strip_stop_tokens(tokenizer.decode(out[0, len(built.token_ids):].tolist()))
            if p15_eval.check_spec(txt, sc["check"])[0]: passed += 1
    m.train(); return passed

def get_cosine_lr(step, total, peak_lr, min_ratio):
    warm = max(1, int(total * TRAIN_CONFIG["warmup_frac"]))
    if step <= warm: return peak_lr * (step / warm)
    prog = min(1.0, (step - warm) / max(1, total - warm))
    mlr = peak_lr * min_ratio
    return mlr + 0.5 * (peak_lr - mlr) * (1.0 + math.cos(math.pi * prog))

def _atomic_save(path, ms_cpu, cfg_d, meta):
    tmp = path + ".tmp"
    torch.save({"model": ms_cpu, "config": cfg_d, **meta}, tmp)
    with open(tmp, "rb") as _f: os.fsync(_f.fileno())
    os.replace(tmp, path)

val_en_enc = encode_pool([r for r in splits["val"] if r.get("language") != "roman_hinglish"])
val_hi_enc = encode_pool([r for r in splits["val"] if r.get("language") == "roman_hinglish"])
BRANCHES = [(f"p15_from_{PRIMARY_PARENT}", PRIMARY_PARENT)]
if RUN_CONTROL_BRANCH_P11:
    BRANCHES.append((f"p15_from_{CONTROL_PARENT}", CONTROL_PARENT))

BRANCH_REPORTS = {}
TRAINED_CKPTS = {}

if RUN_MODE == "TRAIN" and RUN_TRAINING:
    assert DEVICE == "cuda"
    for b_name, p_key in BRANCHES:
        b_dir = os.path.join(CKPT_DIR, b_name); os.makedirs(b_dir, exist_ok=True)
        m, _ = load_bhondu_ckpt(FOUND_80M[p_key], device=DEVICE, use_grad_checkpoint=TRAIN_CONFIG["use_grad_checkpoint"])
        base_bal, base_en, base_hi = eval_val_en_hi(m, val_en_enc, val_hi_enc, bs=TRAIN_CONFIG["micro_bs"])
        base_il = eval_inloop_20_greedy(m)
        bal_cap = base_bal * TRAIN_CONFIG["max_val_bal_regression_factor"]
        print(f"\\n=== BRANCH {b_name} | parent={p_key} ({CKPT_META[p_key]['sha256'][:12]}) | BASE bal={base_bal:.4f} (en={base_en:.4f}/hi={base_hi:.4f}) cap={bal_cap:.4f} | INLOOP_GREEDY={base_il}/20 ===")

        opt = build_adamw_grouped(m, TRAIN_CONFIG["lr"], TRAIN_CONFIG["weight_decay"])
        scaler = torch.amp.GradScaler("cuda", enabled=USE_FP16)
        mb, ga = TRAIN_CONFIG["micro_bs"], TRAIN_CONFIG["grad_accum"]; eff_bs = mb * ga
        pool = encode_pool(make_stage_pool_v15(splits["train"], seed=1550))
        total_steps = max(1, int(math.ceil((len(pool) * TRAIN_CONFIG["epochs"]) / eff_bs)))
        rng_b = random.Random(1560)
        pool = sorted(pool, key=lambda x: len(x[0]) + rng_b.randint(-24, 24))
        chunks = [pool[i:i+mb] for i in range(0, len(pool), mb)]; rng_b.shuffle(chunks)
        cfg_d = {"vocab_size": m.cfg.vocab_size, "block_size": m.cfg.block_size, "n_layer": m.cfg.n_layer, "n_head": m.cfg.n_head, "n_kv_head": m.cfg.n_kv_head, "n_embd": m.cfg.n_embd, "dropout": m.cfg.dropout}

        ptr = 0; t0 = time.time(); no_imp = 0; hist = []
        best_val = base_bal; best_il = base_il; best_il_bal = base_bal; opt_steps = 0
        best_skills_p = os.path.join(b_dir, "best_skills.pt"); best_val_p = os.path.join(b_dir, "best_val_loss.pt"); latest_p = os.path.join(b_dir, "latest.pt")

        for step_i in range(1, total_steps + 1):
            cur_lr = get_cosine_lr(step_i, total_steps, TRAIN_CONFIG["lr"], TRAIN_CONFIG["min_lr_ratio"])
            for pg in opt.param_groups: pg["lr"] = cur_lr
            opt.zero_grad(set_to_none=True); st_loss = 0.0
            for _ in range(ga):
                if ptr >= len(chunks): rng_b.shuffle(chunks); ptr = 0
                xb, yb, wb = collate_dynamic(chunks[ptr], tokenizer.pad_id, DEVICE); ptr += 1
                with torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=True):
                    lg, _ = m(xb); loss = per_example_weighted_loss(lg, yb, wb)
                assert torch.isfinite(loss)
                scaler.scale(loss / ga).backward(); st_loss += float(loss.item()) / ga
            scaler.unscale_(opt)
            gn = float(torch.nn.utils.clip_grad_norm_(m.parameters(), TRAIN_CONFIG["grad_clip"]).item())
            old_sc = scaler.get_scale(); scaler.step(opt); scaler.update()
            if not USE_FP16 or scaler.get_scale() >= old_sc: opt_steps += 1

            if step_i % TRAIN_CONFIG["eval_every_steps"] == 0 or step_i == total_steps:
                vbal, ven, vhi = eval_val_en_hi(m, val_en_enc, val_hi_enc, bs=mb)
                il_g = eval_inloop_20_greedy(m)
                ms_cpu = {k: v.detach().cpu() for k, v in m.state_dict().items()}
                meta = {"run_id": RUN_ID, "branch": b_name, "parent": p_key, "parent_sha256": CKPT_META[p_key]["sha256"], "step": opt_steps, "val_bal": vbal, "val_en": ven, "val_hi": vhi, "inloop_greedy_20": il_g}
                _atomic_save(latest_p, ms_cpu, cfg_d, meta)
                hist.append({"step": step_i, "opt_steps": opt_steps, "lr": cur_lr, "tr_loss": round(st_loss, 4), "val_bal": round(vbal, 4), "val_en": round(ven, 4), "val_hi": round(vhi, 4), "inloop_greedy_20": il_g, "gn": round(gn, 3)})
                print(f"  [{b_name}] {step_i:3d}/{total_steps} | lr {cur_lr:.2e} | tr {st_loss:.3f} | bal {vbal:.4f} (en {ven:.3f}/hi {vhi:.3f}) | IL_GREEDY {il_g:2d}/20 | gn {gn:.2f}", flush=True)
                improved = False
                if vbal < best_val:
                    best_val = vbal; _atomic_save(best_val_p, ms_cpu, cfg_d, meta); improved = True
                if vbal <= bal_cap and (il_g > best_il or (il_g == best_il and vbal < best_il_bal)):
                    best_il = il_g; best_il_bal = vbal; _atomic_save(best_skills_p, ms_cpu, cfg_d, meta); improved = True
                    print(f"    -> NEW BEST_SKILLS saved (step={opt_steps}, IL_GREEDY={il_g}/20, bal={vbal:.4f} <= cap {bal_cap:.4f})")
                no_imp = 0 if improved else (no_imp + 1)
                if no_imp >= TRAIN_CONFIG["early_stop_patience"]:
                    print(f"  [EARLY STOP] {b_name} after {no_imp} evals without guarded improvement."); break

        for _suf, _pp in [("best_skills", best_skills_p), ("best_val_loss", best_val_p)]:
            if os.path.exists(_pp): TRAINED_CKPTS[f"{b_name}__{_suf}"] = _pp
        BRANCH_REPORTS[b_name] = {"parent": p_key, "base": {"bal": base_bal, "en": base_en, "hi": base_hi, "inloop_greedy": base_il}, "best_val": best_val, "best_inloop_greedy": best_il, "steps": opt_steps, "history": hist}
        del m, opt
        if DEVICE == "cuda": torch.cuda.empty_cache()

json.dump(BRANCH_REPORTS, open(os.path.join(REPORT_DIR, "part15_training_report.json"), "w", encoding="utf-8"), indent=2)
print("[TRAINED CKPT CANDIDATES]", list(TRAINED_CKPTS.keys()))
print("[DONE] Cell 8 (Phase 4 Controlled Training) completed")
"""))

    # CELL 9 — Phase 5: Fair Re-Evaluation of All Eligible Part 11-15 Checkpoints
    cells.append(_cell("code", """# @title Cell 9 — Phase 5: Strict Fair Evaluation (Part 11–15, Raw Base vs Memory SEPARATE, RAG Unavailable When 0 Docs!)
import json, math, os, time, torch

def run_suite_gen_v15(m, scenarios, label, mode="raw_baseline", ckpt_sha=""):
    torch.manual_seed(SEED)
    if torch.cuda.is_available(): torch.cuda.manual_seed_all(SEED)
    t0 = time.time(); outs = []; n = len(scenarios); gen_cb = make_gen_cb(m)
    with torch.inference_mode(), torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=(DEVICE == "cuda")):
        for i, sc in enumerate(scenarios, 1):
            sess = bmem15.ChatSessionV15(
                engine=conv_engine_v15, tokenizer=tokenizer, generate_fn=gen_cb,
                decoding=dict(BASELINE_DECODING), mode=mode,
                retriever=(LOCAL_RAG if mode == "memory_rag" else None),
                checkpoint_sha256=ckpt_sha, tokenizer_sha256=TOKENIZER_SHA256,
            )
            for prior in sc["messages"][:-1]:
                sess.history.append({"role": prior["role"], "content": prior["content"]})
                if mode in ("memory", "memory_rag") and prior["role"] == "user":
                    sess.memory.ingest_user_turn(prior["content"], len(sess.history))
            rec = sess.send(sc["messages"][-1]["content"], turn_id=sc["id"])
            outs.append(rec["assistant"])
            if i % 50 == 0 or i == n:
                dt = max(1e-3, time.time() - t0)
                print(f"  [{label}/{mode}] {i:3d}/{n} | {dt:5.1f}s", flush=True)
    return outs

def test_ppl(m, rows):
    if not rows: return None
    tot_l = 0.0; tot_t = 0
    with torch.inference_mode(), torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=(DEVICE == "cuda")):
        for r in rows:
            enc = encode_sft_pair_v15(r["messages"], tokenizer, 512)
            if enc is None: continue
            xb = torch.tensor([enc[0]], dtype=torch.long, device=DEVICE); yb = torch.tensor([enc[1]], dtype=torch.long, device=DEVICE)
            _, l = m(xb, yb); nt = int((yb != -100).sum().item())
            if nt > 0 and torch.isfinite(l): tot_l += float(l.item()) * nt; tot_t += nt
    return round(math.exp(min(tot_l / tot_t, 20.0)), 2) if tot_t else None

COMPARE_TARGETS = []
for k in ("part9_best", "part11_best", "part13_sft_best", "part13_dpo", "part14_best_skills", "part14_best_val_loss"):
    if k in FOUND_80M: COMPARE_TARGETS.append((k, FOUND_80M[k]))
for k, p in sorted(TRAINED_CKPTS.items()):
    COMPARE_TARGETS.append((k, p))

en_test_rows = [r for r in splits["test"] if r.get("language") != "roman_hinglish"]
hi_test_rows = [r for r in splits["test"] if r.get("language") == "roman_hinglish"]
BENCH_RAW_EN20, BENCH_RAW_INLOOP, BENCH_RAW_210, BENCH_RAW_DIAG110, PPL_TABLE = {}, {}, {}, {}, {}

for lbl, path in COMPARE_TARGETS:
    sha = p9_cm.sha256_file(path)
    em, _ = load_bhondu_ckpt(path, device=DEVICE); em.eval()
    ep = test_ppl(em, en_test_rows); hp = test_ppl(em, hi_test_rows)
    PPL_TABLE[lbl] = {"en_ppl": ep, "hi_ppl": hp, "sha256": sha[:16]}
    r20 = p15_eval.evaluate_scenarios_v15(lbl, EN20_SUITE, run_suite_gen_v15(em, EN20_SUITE, f"{lbl}/EN20", "raw_baseline", sha))
    ril = p15_eval.evaluate_scenarios_v15(lbl, INLOOP_20, run_suite_gen_v15(em, INLOOP_20, f"{lbl}/INLOOP20", "raw_baseline", sha))
    r210 = p15_eval.evaluate_scenarios_v15(lbl, EVAL_210, run_suite_gen_v15(em, EVAL_210, f"{lbl}/EVAL210", "raw_baseline", sha), apply_p14_en20_fixes=False)
    rd110 = p15_eval.evaluate_scenarios_v15(lbl, DIAG_110, run_suite_gen_v15(em, DIAG_110, f"{lbl}/DIAG110", "raw_baseline", sha), apply_p14_en20_fixes=False)
    BENCH_RAW_EN20[lbl], BENCH_RAW_INLOOP[lbl], BENCH_RAW_210[lbl], BENCH_RAW_DIAG110[lbl] = r20, ril, r210, rd110
    print(f"\\n[SUMMARY {lbl}] EN_PPL={ep} HI_PPL={hp} | EN20={r20['auto_passes']}/20 | IL20={ril['auto_passes']}/20 | 210={r210['auto_passes']}/151 | DIAG110={rd110['auto_passes']}/80 | hall210={r210['hallucination_failures']} abst210={r210['abstention_passes']}/{r210['abstention_total']}")
    del em
    if DEVICE == "cuda": torch.cuda.empty_cache()

json.dump({
    "decoding": BASELINE_DECODING, "rag_status": LOCAL_RAG.status_dict(), "ppl": PPL_TABLE,
    "raw_en20": {k: {kk: vv for kk, vv in v.items() if kk != "per_id"} for k, v in BENCH_RAW_EN20.items()},
    "raw_inloop20": {k: {kk: vv for kk, vv in v.items() if kk != "per_id"} for k, v in BENCH_RAW_INLOOP.items()},
    "raw_eval210": {k: {kk: vv for kk, vv in v.items() if kk != "per_id"} for k, v in BENCH_RAW_210.items()},
    "raw_diag110": {k: {kk: vv for kk, vv in v.items() if kk != "per_id"} for k, v in BENCH_RAW_DIAG110.items()},
}, open(os.path.join(REPORT_DIR, "part15_benchmark_results.json"), "w", encoding="utf-8"), indent=2)
print("[DONE] Cell 9 (Phase 5 Fair Evaluation) completed")
"""))

    # CELL 10 — Candidate Selection, Export & Private HF Backup
    cells.append(_cell("code", """# @title Cell 10 — Candidate Selection, Export & Private HF Backup (Never Overwrites Part 11–14!)
import json, os, zipfile

def _rank_raw(lbl):
    return (
        BENCH_RAW_DIAG110[lbl]["auto_passes"],
        BENCH_RAW_210[lbl]["auto_passes"],
        BENCH_RAW_INLOOP[lbl]["auto_passes"],
        -BENCH_RAW_210[lbl]["hallucination_failures"],
        -(PPL_TABLE[lbl]["en_ppl"] or 999),
    )

SELECTED_FINAL_LABEL = max(BENCH_RAW_210.keys(), key=_rank_raw)
SELECTED_FINAL_PATH = dict(COMPARE_TARGETS)[SELECTED_FINAL_LABEL]
SELECTED_FINAL_SHA = p9_cm.sha256_file(SELECTED_FINAL_PATH)
print(f"[SELECTED FOR FINAL CELL 11] {SELECTED_FINAL_LABEL} | sha={SELECTED_FINAL_SHA[:16]}... | path={SELECTED_FINAL_PATH}")

EXEC_SUMMARY = {
    "code_version": CODE_VERSION, "run_id": RUN_ID,
    "primary_parent": PRIMARY_PARENT, "control_parent": CONTROL_PARENT,
    "selected_raw_model": SELECTED_FINAL_LABEL, "selected_sha256": SELECTED_FINAL_SHA,
    "tokenizer_sha256": TOKENIZER_SHA256, "rag_status": LOCAL_RAG.status_dict(),
    "phase2_overfit_passed": PHASE2_OVERFIT_PASS,
    "kv_cache_verified": KV_CACHE_VERIFIED,
    "release_status": "PENDING_CELL11_STRESS_TESTS",
}
json.dump(EXEC_SUMMARY, open(os.path.join(REPORT_DIR, "part15_execution_summary.json"), "w", encoding="utf-8"), indent=2)

zip_path = os.path.join(WORK_DIR, f"{RUN_ID}_reports.zip")
with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for fn in sorted(os.listdir(REPORT_DIR)):
        fp = os.path.join(REPORT_DIR, fn)
        if os.path.isfile(fp): zf.write(fp, arcname=f"reports/{fn}")
with zipfile.ZipFile(zip_path, "r") as zf: assert zf.testzip() is None

if ENABLE_PRIVATE_HF_BACKUP and HF_BACKUP_REPO_ID.strip() and os.environ.get("HF_TOKEN"):
    try:
        from huggingface_hub import HfApi
        _api = HfApi(token=os.environ.get("HF_TOKEN"))
        if getattr(_api.repo_info(HF_BACKUP_REPO_ID, repo_type="model"), "private", False):
            _api.upload_file(path_or_fileobj=zip_path, path_in_repo=f"{RUN_ID}/{os.path.basename(zip_path)}", repo_id=HF_BACKUP_REPO_ID, repo_type="model")
            for _lbl, _pp in TRAINED_CKPTS.items():
                if os.path.exists(_pp):
                    _api.upload_file(path_or_fileobj=_pp, path_in_repo=f"{RUN_ID}/{_lbl}.pt", repo_id=HF_BACKUP_REPO_ID, repo_type="model")
            print(f"[PRIVATE HF BACKUP OK] {HF_BACKUP_REPO_ID}/{RUN_ID}")
    except Exception as _e:
        print(f"[HF BACKUP SKIP] {type(_e).__name__}: {str(_e)[:120]}")
print("[DONE] Cell 10 completed — Proceed to FINAL Cell 11!")
"""))

    # CELL 11 (FINAL CELL) — Phase 6 Stress Tests v1/v2/v3 + Live Interactive Chat
    cells.append(_cell("code", """# @title Cell 11 (FINAL CELL) — Phase 6: 36-Turn Stress Tests (v1, v2, v3) + Honest Release Gates + Live Interactive Chat
import json, os, torch, zipfile
from datetime import datetime, timezone

CHECKPOINT_PATH_OVERRIDE = None
START_INTERACTIVE_CHAT = False

_target_ckpt = CHECKPOINT_PATH_OVERRIDE or SELECTED_FINAL_PATH
_target_sha = p9_cm.sha256_file(_target_ckpt)
_st_model, _ = load_bhondu_ckpt(_target_ckpt, device=DEVICE); _st_model.eval()

# Only run memory_rag when approved human-verified KB docs actually exist!
MODES_TO_RUN = ["raw_baseline", "memory"]
if LOCAL_RAG.is_available:
    MODES_TO_RUN.append("memory_rag")
else:
    print(f"[RAG UNAVAILABLE] {LOCAL_RAG.availability_reason} — NOT misreporting memory as memory_rag!")

_final_results = {}; _saved = []
for _key, _proto in [("v1", STRESS_V1), ("v2", STRESS_V2), ("v3", STRESS_V3)]:
    for _mode in MODES_TO_RUN:
        _ev, _tr = run_stress_v15(_st_model, _proto, _mode, ckpt_sha=_target_sha)
        _stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        _jp = os.path.join(TRANSCRIPT_DIR, f"{_proto['protocol_id']}_{_target_sha[:8]}_{_mode}_{_stamp}.json")
        json.dump({"protocol_id": _proto["protocol_id"], "mode": _mode, "checkpoint_sha256": _target_sha, "tokenizer_sha256": TOKENIZER_SHA256, "code_version": CODE_VERSION, "evaluation": _ev, "transcript": _tr}, open(_jp, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        _final_results[f"{_key}_{_mode}"] = _ev; _saved.append(_jp)
        print(f"[{_key:2s} | {_mode:12s}] {_ev['objective_passes']:2d}/36 ({_ev['objective_pass_rate_pct']:5.1f}%) | stale={_ev['stale_repeat_count']:2d} | neural_abst={_ev['neural_abstention_passes']} guard={_ev['guard_blocked_abstentions']} | GATES={_ev['all_release_gates_passed']}")

_raw_ok = all(v["all_release_gates_passed"] for k, v in _final_results.items() if k.endswith("_raw_baseline"))
_mem_ok = all(v["all_release_gates_passed"] for k, v in _final_results.items() if k.endswith("_memory"))
_post_status = {
    "code_version": CODE_VERSION, "run_id": RUN_ID,
    "selected_label": SELECTED_FINAL_LABEL, "checkpoint_sha256": _target_sha, "tokenizer_sha256": TOKENIZER_SHA256,
    "rag_status": LOCAL_RAG.status_dict(),
    "raw_base_ready": _raw_ok, "app_layer_memory_ready": _mem_ok,
    "scores": {k: f"{v['objective_passes']}/36 (neural_abst={v['neural_abstention_passes']}, guard={v['guard_blocked_abstentions']}, gates={v['all_release_gates_passed']})" for k, v in _final_results.items()},
    "human_review": "PENDING_HUMAN_REVIEW",
}
_post_json = os.path.join(REPORT_DIR, "part15_post_stress_release_status.json")
json.dump(_post_status, open(_post_json, "w", encoding="utf-8"), indent=2)
print("\\n" + "=" * 88)
print(f"[FINAL HONEST RELEASE STATUS] RAW_BASE_READY={_raw_ok} | APP_LAYER_MEMORY_READY={_mem_ok} | RAG_AVAILABLE={LOCAL_RAG.is_available}")
print(json.dumps(_post_status["scores"], indent=2))
print("=" * 88)

if START_INTERACTIVE_CHAT:
    _chat_mode = "memory_rag" if LOCAL_RAG.is_available else "memory"
    print(f"\\n[LIVE INTERACTIVE CHAT | mode={_chat_mode}] Type 'exit' to quit, 'reset' to clear history.")
    _isess = bmem15.ChatSessionV15(conv_engine_v15, tokenizer, make_gen_cb(_st_model), dict(BASELINE_DECODING), mode=_chat_mode, retriever=(LOCAL_RAG if LOCAL_RAG.is_available else None), checkpoint_sha256=_target_sha, tokenizer_sha256=TOKENIZER_SHA256)
    while True:
        try: _um = input("\\nYou: ").strip()
        except EOFError: break
        if not _um: continue
        if _um.lower() in ("exit", "quit", "/exit", "/quit"): break
        if _um.lower() in ("reset", "/reset"): _isess.reset(); print("[HISTORY CLEARED]"); continue
        _rec = _isess.send(_um)
        print(f"Bhondu: {_rec['assistant']}")
        print(f"  [ptok={_rec['prompt_tokens']}/{_rec['prompt_budget']} mem={bool(_rec['memory_note'])} guard={_rec['abstention_guard_triggered']} stop={_rec['stop_reason']}]")

del _st_model
if DEVICE == "cuda": torch.cuda.empty_cache()
"""))

    nb = {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.11"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    return nb


if __name__ == "__main__":
    nb = build_notebook()
    OUT_NB.write_text(json.dumps(nb, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {OUT_NB} ({OUT_NB.stat().st_size:,} bytes, {len(nb['cells'])} cells)")
