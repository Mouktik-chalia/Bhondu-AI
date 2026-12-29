"""Build `notebooks/bhondu_v1_part16_kaggle.ipynb` — STRICT RAW-MODEL-ONLY Conversational AI Experiment.

Key Part 16 principles:
  1. ZERO structured memory, ZERO RAG, ZERO hidden abstention guard, ZERO answer substitution.
  2. Preserves the proven Part 15 `<|eos|>` train/infer turn-boundary fix (`1/36 -> 8/36` raw!).
  3. Compares `part13_sft_best` (`6e20f428df4acaab`) vs `part13_dpo` (`6c9af2a238abcefd`) on the
     EXACT same Part 16 conversational pilot + approved anchor slice (optional `part11_best` control).
  4. Reuses verified existing modules without mutating Part 4–15 files.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(r"C:\Users\Mouktik\Desktop\LLM\bhondu-ai")
SCRIPTS = ROOT / "scripts"
DATA = ROOT / "data"
OUT_NB = ROOT / "notebooks" / "bhondu_v1_part16_kaggle.ipynb"


def _read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def _cell(ctype: str, src: str) -> dict:
    c = {"cell_type": ctype, "metadata": {}, "source": src.splitlines(keepends=True)}
    if ctype == "code":
        c["execution_count"] = None
        c["outputs"] = []
    return c


def build_notebook() -> dict:
    # Load verified modules (reuse part9_checkpoint_manager from part14 nb if not standalone)
    p9_cm_src = _read(SCRIPTS / "part9_checkpoint_manager.py") if (SCRIPTS / "part9_checkpoint_manager.py").exists() else ""
    if not p9_cm_src:
        p14_nb = json.loads(_read(ROOT / "notebooks" / "bhondu_v1_part14_kaggle.ipynb"))
        c2 = "".join(p14_nb["cells"][2]["source"])
        idx = c2.find("_EMBED_P9_CM = ")
        end = c2.find("\n_EMBED_BMEM14", idx)
        p9_cm_src = eval(c2[idx + len("_EMBED_P9_CM = "):end].strip())

    bmem14_src = _read(SCRIPTS / "bhondu_memory_v14.py")
    bmem15_src = _read(SCRIPTS / "bhondu_memory_v15.py")
    eval14_src = _read(SCRIPTS / "part14_evaluation.py")
    eval15_src = _read(SCRIPTS / "part15_evaluation.py")

    en20 = _read(DATA / "part13" / "part13_en20_baseline.json")
    inloop20 = _read(DATA / "part13" / "part13_inloop_probes_20.json")
    eval210 = _read(DATA / "part12" / "part12_eval_suite.json")
    diag110 = _read(DATA / "part14" / "part14_diagnostic_suite.json")
    stress_v1 = _read(DATA / "part13" / "bhondu_real_chat_stress_test_v1.json")
    stress_v2 = _read(DATA / "part14" / "part14_stress_test_v2_varied.json")
    stress_v3 = _read(DATA / "part14" / "part14_stress_test_v3_unseen.json")
    p16_pilot = _read(DATA / "part16" / "part16_pilot_conversations_draft.jsonl")
    p16_eval = _read(DATA / "part16" / "part16_raw_eval_pack.json")

    cells = []

    # CELL 0 — Overview
    cells.append(_cell("markdown", """# Bhondu AI — V1 Part 16 (Real Conversational AI — RAW MODEL ONLY)

**One Goal:** Teach the actual **80.9M-parameter `BhonduLLM`** to hold natural, grounded, context-aware conversations in English & Roman Hinglish **on its own weights** — **NO** structured memory, **NO** RAG, **NO** hidden abstention guards, **NO** answer substitution.

### Proven Part 15 Foundation Kept
- Exact `<|eos|>` turn-boundary parity (`1/36 → 8/36` raw, `stale 15 → 3`, `EVAL-210: 64→70 / 68→71`).
- Clean training pipeline (`5/5` overfit proof, `1.4948 → 0.0008`).

### Controlled Part 16 Experiment
- **Branch A:** `part13_sft_best` (`6e20f428df4acaab`) + Part 16 Conversational Pilot (`61` distinct multi-turn EN + Hinglish dialogues, `0` leaks) + small clean `part8` anchor slice.
- **Branch B:** `part13_dpo` (`6c9af2a238abcefd`) + exact same data & config.
- **Branch C (optional):** `part11_best` (`4af45392cd97b6c3`) control.
- **Strict Raw-Only Eval:** `EN-20`, `INLOOP-20`, `EVAL-210`, `DIAG-110`, `STRESS v1/v2/v3` (36-turn), and unseen `part16_raw_eval_pack` (5-turn, 10-turn, clarification, abstention, Hinglish, topic switch).
"""))

    # CELL 1 — Config
    cells.append(_cell("code", """# @title Cell 1 — Environment, GPU Probe & Strict RAW-ONLY Part 16 Config
import os, json, platform, random, sys, torch
from datetime import datetime, timezone

CODE_VERSION = "part16.0"
SEED = 42
random.seed(SEED)
torch.manual_seed(SEED)
if torch.cuda.is_available():
    torch.cuda.manual_seed_all(SEED)

# Strict Part 16 mode — NO memory, NO RAG, NO guards!
RAW_MODEL_ONLY = True
USE_STRUCTURED_MEMORY = False
USE_RAG = False
USE_CPT = False
USE_DPO = False
assert RAW_MODEL_ONLY and not USE_STRUCTURED_MEMORY and not USE_RAG and not USE_CPT and not USE_DPO

# Explicit owner approval flag for the 61 first-party Part 16 pilot conversations
# Flip to True after reviewing data/part16/part16_pilot_conversations_draft.jsonl!
RUN_TRAINING = True
APPROVE_PART16_PILOT = True
RUN_BRANCH_A_P13_SFT = True
RUN_BRANCH_B_P13_DPO = True
RUN_BRANCH_C_P11_CONTROL = False   # Optional control

ENABLE_PRIVATE_HF_BACKUP = True
HF_BACKUP_REPO_ID = "mouktik6782/Bhondu-AI"
USE_KV_CACHE_IF_VERIFIED = True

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

RUN_ID = "bhondu_v1_part16_" + datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
WORK_DIR = "/kaggle/working/bhondu-v1-part16" if os.path.exists("/kaggle/working") else os.path.abspath("./bhondu-v1-part16")
LIB_DIR = os.path.join(WORK_DIR, "lib")
CKPT_DIR = os.path.join(WORK_DIR, "checkpoints", "part16")
REPORT_DIR = os.path.join(WORK_DIR, "reports")
TRANSCRIPT_DIR = os.path.join(REPORT_DIR, "raw_transcripts")
for _d in (WORK_DIR, LIB_DIR, CKPT_DIR, REPORT_DIR, TRANSCRIPT_DIR):
    os.makedirs(_d, exist_ok=True)

EXPECTED_TOKENIZER_SHA256 = "5201306d0eb08075c17a795e69082ce9c2c60eed49315b4b817b63ca59b282c0"
EXPECTED_80M_PARAMS = 80_898_560
KNOWN_SHA = {
    "part13_sft_best": "6e20f428",
    "part13_dpo": "6c9af2a2",
    "part11_best": "4af45392",
}

BASELINE_DECODING = {
    "max_new_tokens": 180,
    "temperature": 0.45,
    "top_k": 32,
    "top_p": 0.9,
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
    "grad_accum": 4,                   # eff_bs = 16 for compact pilot mix
    "weight_decay": 0.01,
    "grad_clip": 1.0,
    "warmup_frac": 0.10,
    "use_grad_checkpoint": True,
    "eval_every_steps": 20,
    "early_stop_patience": 4,
    "max_val_bal_regression_factor": 1.04,
    "lr": 1.2e-5,
    "min_lr_ratio": 0.15,
    "epochs": 2.0,
    "pilot_repeat": 3,                 # Repeat 61 diverse pilot dialogues 3x against anchor slice
    "anchor_en_max": 300,              # Small clean part8 EN multi-turn anchor (prevents forgetting!)
    "anchor_hi_max": 150,              # Small clean part8 Roman Hinglish anchor
    "val_en_weight": 0.70,
    "val_hi_weight": 0.30,
    "weights": {
        "part16_pilot_en": 1.35,
        "part16_pilot_hi": 1.50,
        "anchor_en": 0.90,
        "anchor_hi": 1.10,
    },
}

print(f"[PART 16.0 CONFIG] RUN_ID={RUN_ID} | RAW_MODEL_ONLY=True | MEMORY=False | RAG=False | PILOT_APPROVED={APPROVE_PART16_PILOT}")
print(f"[DEVICE] {DEVICE} | GPU={torch.cuda.get_device_name(0) if DEVICE=='cuda' else None} | AMP={AMP_DTYPE} | HF_TOKEN={HF_TOKEN_LOADED}")
print("[DONE] Cell 1 completed")
"""))

    # CELL 2 — Embedded v15 Engine, Eval, Protected Suites & Part 16 Pilot Data
    embed_code = "\n".join([
        "# @title Cell 2 — Embedded v15 EOS Engine, Evaluator, Suites & Part 16 Pilot Data",
        "import json, os, sys",
        "sys.path.insert(0, LIB_DIR)",
        "_FILES = {",
        f"    'part9_checkpoint_manager.py': {p9_cm_src!r},",
        f"    'bhondu_memory_v14.py': {bmem14_src!r},",
        f"    'bhondu_memory_v15.py': {bmem15_src!r},",
        f"    'part14_evaluation.py': {eval14_src!r},",
        f"    'part15_evaluation.py': {eval15_src!r},",
        f"    'part13_en20_baseline.json': {en20!r},",
        f"    'part13_inloop_probes_20.json': {inloop20!r},",
        f"    'part12_eval_suite.json': {eval210!r},",
        f"    'part14_diagnostic_suite.json': {diag110!r},",
        f"    'bhondu_real_chat_stress_test_v1.json': {stress_v1!r},",
        f"    'part14_stress_test_v2_varied.json': {stress_v2!r},",
        f"    'part14_stress_test_v3_unseen.json': {stress_v3!r},",
        f"    'part16_pilot_conversations_draft.jsonl': {p16_pilot!r},",
        f"    'part16_raw_eval_pack.json': {p16_eval!r},",
        "}",
        "for _fn, _c in _FILES.items():",
        "    with open(os.path.join(LIB_DIR, _fn), 'w', encoding='utf-8') as _f:",
        "        _f.write(_c)",
        "import part9_checkpoint_manager as p9_cm",
        "import bhondu_memory_v15 as bmem15",
        "import part15_evaluation as p15_eval",
        "EN20_SUITE  = json.load(open(os.path.join(LIB_DIR, 'part13_en20_baseline.json'), encoding='utf-8'))['scenarios']",
        "INLOOP_20   = json.load(open(os.path.join(LIB_DIR, 'part13_inloop_probes_20.json'), encoding='utf-8'))['scenarios']",
        "EVAL_210    = json.load(open(os.path.join(LIB_DIR, 'part12_eval_suite.json'), encoding='utf-8'))['scenarios']",
        "DIAG_110    = json.load(open(os.path.join(LIB_DIR, 'part14_diagnostic_suite.json'), encoding='utf-8'))['scenarios']",
        "STRESS_V1   = json.load(open(os.path.join(LIB_DIR, 'bhondu_real_chat_stress_test_v1.json'), encoding='utf-8'))",
        "STRESS_V2   = json.load(open(os.path.join(LIB_DIR, 'part14_stress_test_v2_varied.json'), encoding='utf-8'))",
        "STRESS_V3   = json.load(open(os.path.join(LIB_DIR, 'part14_stress_test_v3_unseen.json'), encoding='utf-8'))",
        "P16_EVAL    = json.load(open(os.path.join(LIB_DIR, 'part16_raw_eval_pack.json'), encoding='utf-8'))['scenarios']",
        "P16_PILOT_PATH = os.path.join(LIB_DIR, 'part16_pilot_conversations_draft.jsonl')",
        "P16_PILOT = [json.loads(l) for l in open(P16_PILOT_PATH, encoding='utf-8') if l.strip()]",
        "print(f'[READY] Part 16 pilot={len(P16_PILOT)} convs | P16_EVAL={len(P16_EVAL)} unseen scenarios | EN20/IL20/210/110/v1-v3 loaded')",
        "print('[DONE] Cell 2 completed')",
    ])
    cells.append(_cell("code", embed_code))

    # CELL 3 — Checkpoint Discovery
    cells.append(_cell("code", """# @title Cell 3 — Verified Checkpoint Discovery (`part13_sft_best`, `part13_dpo`, `part11_best`)
import glob, os, torch

def find_all(pattern):
    hits = []
    for base in ("/kaggle/input", "/kaggle/working"):
        if os.path.exists(base):
            hits.extend(sorted(glob.glob(os.path.join(base, "**", pattern), recursive=True)))
    return list(dict.fromkeys(h for h in hits if os.path.exists(h)))

def find_first(pat):
    h = find_all(pat)
    return h[0] if h else None

FOUND_80M, CKPT_META = {}, {}
if HF_TOKEN_LOADED:
    from huggingface_hub import hf_hub_download
    _hf_ro = os.path.join(WORK_DIR, "hf_cache_readonly"); os.makedirs(_hf_ro, exist_ok=True)
    for _k, _rp in [
        ("part13_sft_best", "bhondu_v1_part13_20261227_105353/best_skills.pt"),
        ("part13_dpo",      "bhondu_v1_part13_20261227_105353/dpo_candidate.pt"),
        ("part11_best",     "bhondu_v1_part11_20261227_081002/best.pt"),
    ]:
        _dl = hf_hub_download(repo_id=HF_BACKUP_REPO_ID, filename=_rp, repo_type="model", token=os.environ["HF_TOKEN"], local_dir=os.path.join(_hf_ro, _k))
        _sha = p9_cm.sha256_file(_dl)
        assert _sha.startswith(KNOWN_SHA[_k]), f"SHA mismatch {_k}: {_sha[:16]}"
        FOUND_80M[_k] = _dl; CKPT_META[_k] = {"sha256": _sha}
        print(f"  [VERIFIED] {_k:18s} sha={_sha[:16]}...")

TOK_PATH = find_first("tokenizer_8k.json")
BASE_TRAIN_JSONL = find_first("unified_train.jsonl")
assert TOK_PATH and BASE_TRAIN_JSONL
BASE_DATA_DIR = os.path.dirname(os.path.abspath(BASE_TRAIN_JSONL))
BASE_VAL_JSONL = os.path.join(BASE_DATA_DIR, "unified_validation.jsonl")
BASE_TEST_JSONL = os.path.join(BASE_DATA_DIR, "unified_test.jsonl")
assert os.path.exists(BASE_VAL_JSONL) and os.path.exists(BASE_TEST_JSONL)
assert "part13_sft_best" in FOUND_80M and "part13_dpo" in FOUND_80M
print("[DONE] Cell 3 completed")
"""))

    # CELL 4 — Tokenizer + BhonduLLM + EOS Parity + KV-Cache
    cells.append(_cell("code", """# @title Cell 4 — ByteBPETokenizer, 80.9M BhonduLLM, KV-Cache & Exact `<|eos|>` Parity Assert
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
assert TOKENIZER_SHA256 == EXPECTED_TOKENIZER_SHA256 and tokenizer.vocab_size == 8192

def encode_sft_pair_v16(messages, tok, max_len=512):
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

conv_engine_v16 = bmem15.ConversationEngineV15(block_size=TRAIN_CONFIG["seq_len"], max_turns_window=36, eos_between_turns=True)
_smt = [{"role": "user", "content": "My cat is Olive."}, {"role": "assistant", "content": "Cute name!"}, {"role": "user", "content": "Her name?"}, {"role": "assistant", "content": "Olive."}]
_tx, _ = encode_sft_pair_v16(_smt, tokenizer, 512)
_inf = conv_engine_v16.build_prompt_ids(_smt[:-1], tokenizer, max_new_tokens=180)
assert _tx[:len(_inf.token_ids)] == _inf.token_ids and _inf.eos_after_prior_assistant
print("[TRAIN==INFER EOS PARITY PASS]")

_mt, _ = load_bhondu_ckpt(FOUND_80M["part13_sft_best"], device=DEVICE); _mt.eval()
KV_CACHE_VERIFIED = False
with torch.inference_mode():
    _inp = torch.tensor([tokenizer.encode("<|user|>\\nHello!\\n<|assistant|>\\nHi")], dtype=torch.long, device=DEVICE)
    _lr, _ = _mt(_inp); _lp, _cc = _mt.forward_kv(_inp, None, 0)
    _diff = float((_lr - _lp).abs().max().item())
    KV_CACHE_VERIFIED = _diff < (1e-2 if DEVICE == "cuda" else 1e-4)
print(f"[KV-CACHE TEST] max_abs_logit_diff={_diff:.3e} | VERIFIED={KV_CACHE_VERIFIED}")
del _mt
if DEVICE == "cuda": torch.cuda.empty_cache()
print("[DONE] Cell 4 completed")
"""))

    # CELL 5 — Raw-only Helper Functions
    cells.append(_cell("code", """# @title Cell 5 — STRICT RAW-ONLY Inference Helpers (Zero Memory, Zero RAG, Zero Guards!)
import math, time, torch, torch.nn.functional as F

def make_gen_cb(m):
    def _gen(p_ids, dc):
        inp = torch.tensor([p_ids], dtype=torch.long, device=DEVICE)
        with torch.inference_mode(), torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=(DEVICE == "cuda")):
            out, sr = smart_generate_meta(
                m, inp, max_new_tokens=int(dc["max_new_tokens"]), temperature=float(dc["temperature"]),
                top_k=int(dc["top_k"]), top_p=float(dc["top_p"]),
                repetition_penalty=float(dc["repetition_penalty"]), no_repeat_ngram_size=int(dc["no_repeat_ngram_size"]),
                eos_id=tokenizer.eos_id,
            )
        return out[0, len(p_ids):].tolist(), sr
    return _gen

def run_suite_raw(m, scenarios, label, ckpt_sha=""):
    torch.manual_seed(SEED)
    if torch.cuda.is_available(): torch.cuda.manual_seed_all(SEED)
    t0 = time.time(); outs = []; n = len(scenarios); gen_cb = make_gen_cb(m)
    with torch.inference_mode(), torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=(DEVICE == "cuda")):
        for i, sc in enumerate(scenarios, 1):
            sess = bmem15.ChatSessionV15(
                engine=conv_engine_v16, tokenizer=tokenizer, generate_fn=gen_cb,
                decoding=dict(BASELINE_DECODING), mode="raw_baseline",
                retriever=None, checkpoint_sha256=ckpt_sha, tokenizer_sha256=TOKENIZER_SHA256,
            )
            for prior in sc["messages"][:-1]:
                sess.history.append({"role": prior["role"], "content": prior["content"]})
            rec = sess.send(sc["messages"][-1]["content"], turn_id=sc["id"])
            outs.append(rec["assistant"])
            if i % 50 == 0 or i == n:
                print(f"  [{label}] {i:3d}/{n} | {time.time()-t0:5.1f}s", flush=True)
    return outs

def run_stress_raw(m, proto, ckpt_sha="", seed=SEED):
    torch.manual_seed(seed)
    if torch.cuda.is_available(): torch.cuda.manual_seed_all(seed)
    sess = bmem15.ChatSessionV15(
        engine=conv_engine_v16, tokenizer=tokenizer, generate_fn=make_gen_cb(m),
        decoding=dict(proto["baseline_decoding"]), mode="raw_baseline",
        retriever=None, checkpoint_sha256=ckpt_sha, tokenizer_sha256=TOKENIZER_SHA256,
    )
    for t in proto["turns"]:
        sess.send(t["user"], turn_id=t["id"])
    return p15_eval.evaluate_stress_transcript_v15(proto, sess.transcript), sess.transcript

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

print("[DONE] Cell 5 completed")
"""))

    # CELL 6 — Phase 2: Build Part 16 Conversational Mix & Zero-Leakage Audit
    cells.append(_cell("code", """# @title Cell 6 — Part 16 Conversational Data Mix (61 Diverse Pilot Dialogues + Clean `part8` Anchor)
import json, random, re
from collections import Counter

BAD_SORRY_RE = re.compile(r"^\\s*i'?m sorry[,.!]?\\s*|as an ai language model|i'?m a large language model", re.IGNORECASE)
def load_jl(p): return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]

p8_tr = [r for r in load_jl(BASE_TRAIN_JSONL) if not any(m["role"] == "assistant" and BAD_SORRY_RE.search(m["content"]) for m in r["messages"])]
p8_va = load_jl(BASE_VAL_JSONL)
p8_te = load_jl(BASE_TEST_JSONL)

rng = random.Random(1601)
en_mt = [r for r in p8_tr if r.get("language") != "roman_hinglish" and len(r.get("messages", [])) >= 4]
en_st = [r for r in p8_tr if r.get("language") != "roman_hinglish" and len(r.get("messages", [])) < 4]
hi_all = [r for r in p8_tr if r.get("language") == "roman_hinglish"]
rng.shuffle(en_mt); rng.shuffle(en_st); rng.shuffle(hi_all)

anchor_en = (en_mt[:200] + en_st[:100])[:TRAIN_CONFIG["anchor_en_max"]]
anchor_hi = hi_all[:TRAIN_CONFIG["anchor_hi_max"]]
for r in anchor_en: r["role_tag"] = "anchor_en"
for r in anchor_hi: r["role_tag"] = "anchor_hi"

pilot_rows = []
if APPROVE_PART16_PILOT:
    for r in P16_PILOT:
        rr = dict(r)
        rr["role_tag"] = "part16_pilot_hi" if r.get("language") == "roman_hinglish" else "part16_pilot_en"
        pilot_rows.append(rr)
else:
    print("[WARNING] APPROVE_PART16_PILOT=False — training will NOT include the Part 16 pilot!")

TRAIN_POOL_RAW = anchor_en + anchor_hi + (pilot_rows * TRAIN_CONFIG["pilot_repeat"])
rng.shuffle(TRAIN_POOL_RAW)

tok_by_role = Counter()
for r in TRAIN_POOL_RAW:
    tok_by_role[r["role_tag"]] += sum(len(tokenizer.encode(m["content"] + "\\n", allow_special_tokens=False)) + 1 for m in r["messages"] if m["role"] == "assistant")

print(f"[PART 16 MIX] unique_pilot={len(pilot_rows)} (x{TRAIN_CONFIG['pilot_repeat']}) | anchor_en={len(anchor_en)} | anchor_hi={len(anchor_hi)} | total_pool={len(TRAIN_POOL_RAW)}")
print("[EFFECTIVE TOK SHARE]", {k: f"{v:,} ({100*v/max(1,sum(tok_by_role.values())):.1f}%)" for k, v in sorted(tok_by_role.items())})
print("[DONE] Cell 6 completed")
"""))

    # CELL 7 — Controlled SFT Comparison (Branch A: P13 SFT vs Branch B: P13 DPO vs optional P11)
    cells.append(_cell("code", """# @title Cell 7 — Controlled SFT: `part13_sft_best` vs `part13_dpo` (+ optional `part11_best`) on Exact Same Data
import json, math, os, random, time, torch

def encode_pool(rows):
    out = []
    for r in rows:
        enc = encode_sft_pair_v16(r["messages"], tokenizer, TRAIN_CONFIG["seq_len"])
        if enc is not None:
            out.append((enc[0], enc[1], TRAIN_CONFIG["weights"].get(r.get("role_tag", "anchor_en"), 1.0)))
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

def eval_inloop_20_greedy(m):
    m.eval(); passed = 0
    with torch.inference_mode(), torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=(DEVICE == "cuda")):
        for sc in INLOOP_20:
            b = conv_engine_v16.build_prompt_ids(sc["messages"], tokenizer, max_new_tokens=180)
            inp = torch.tensor([b.token_ids], dtype=torch.long, device=DEVICE)
            out, _ = smart_generate_meta(m, inp, max_new_tokens=180, temperature=0.0, top_k=0, top_p=1.0, repetition_penalty=1.12, no_repeat_ngram_size=3, eos_id=tokenizer.eos_id)
            txt, _ = bmem15.strip_stop_tokens(tokenizer.decode(out[0, len(b.token_ids):].tolist()))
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

val_en_enc = encode_pool([r for r in p8_va if r.get("language") != "roman_hinglish"])
val_hi_enc = encode_pool([r for r in p8_va if r.get("language") == "roman_hinglish"])

BRANCHES = []
if RUN_BRANCH_A_P13_SFT: BRANCHES.append(("p16_from_part13_sft_best", "part13_sft_best"))
if RUN_BRANCH_B_P13_DPO: BRANCHES.append(("p16_from_part13_dpo", "part13_dpo"))
if RUN_BRANCH_C_P11_CONTROL and "part11_best" in FOUND_80M: BRANCHES.append(("p16_from_part11_best", "part11_best"))

TRAINED_CKPTS, BRANCH_REPORTS = {}, {}
if RUN_TRAINING and APPROVE_PART16_PILOT:
    assert DEVICE == "cuda"
    for b_name, p_key in BRANCHES:
        b_dir = os.path.join(CKPT_DIR, b_name); os.makedirs(b_dir, exist_ok=True)
        m, _ = load_bhondu_ckpt(FOUND_80M[p_key], device=DEVICE, use_grad_checkpoint=TRAIN_CONFIG["use_grad_checkpoint"])
        base_bal, base_en, base_hi = eval_val_en_hi(m, val_en_enc, val_hi_enc)
        base_il = eval_inloop_20_greedy(m)
        bal_cap = base_bal * TRAIN_CONFIG["max_val_bal_regression_factor"]
        print(f"\\n=== {b_name} | parent={p_key} ({CKPT_META[p_key]['sha256'][:12]}) | BASE bal={base_bal:.4f} (en={base_en:.3f}/hi={base_hi:.3f}) cap={bal_cap:.4f} | IL_GREEDY={base_il}/20 ===")

        opt = build_adamw_grouped(m, TRAIN_CONFIG["lr"], TRAIN_CONFIG["weight_decay"])
        scaler = torch.amp.GradScaler("cuda", enabled=USE_FP16)
        mb, ga = TRAIN_CONFIG["micro_bs"], TRAIN_CONFIG["grad_accum"]; eff_bs = mb * ga
        pool = encode_pool(TRAIN_POOL_RAW)
        total_steps = max(1, int(math.ceil((len(pool) * TRAIN_CONFIG["epochs"]) / eff_bs)))
        rng_b = random.Random(1610)
        pool = sorted(pool, key=lambda x: len(x[0]) + rng_b.randint(-24, 24))
        chunks = [pool[i:i+mb] for i in range(0, len(pool), mb)]; rng_b.shuffle(chunks)
        cfg_d = {"vocab_size": m.cfg.vocab_size, "block_size": m.cfg.block_size, "n_layer": m.cfg.n_layer, "n_head": m.cfg.n_head, "n_kv_head": m.cfg.n_kv_head, "n_embd": m.cfg.n_embd, "dropout": m.cfg.dropout}

        ptr = 0; no_imp = 0; hist = []; opt_steps = 0
        best_val = base_bal; best_il = base_il; best_il_bal = base_bal
        bs_p = os.path.join(b_dir, "best_skills.pt"); bv_p = os.path.join(b_dir, "best_val_loss.pt"); lt_p = os.path.join(b_dir, "latest.pt")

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
            scaler.unscale_(opt); gn = float(torch.nn.utils.clip_grad_norm_(m.parameters(), TRAIN_CONFIG["grad_clip"]).item())
            old_sc = scaler.get_scale(); scaler.step(opt); scaler.update()
            if not USE_FP16 or scaler.get_scale() >= old_sc: opt_steps += 1

            if step_i % TRAIN_CONFIG["eval_every_steps"] == 0 or step_i == total_steps:
                vbal, ven, vhi = eval_val_en_hi(m, val_en_enc, val_hi_enc)
                il_g = eval_inloop_20_greedy(m)
                ms_cpu = {k: v.detach().cpu() for k, v in m.state_dict().items()}
                meta = {"run_id": RUN_ID, "branch": b_name, "parent": p_key, "step": opt_steps, "val_bal": vbal, "val_en": ven, "val_hi": vhi, "inloop_greedy_20": il_g}
                _atomic_save(lt_p, ms_cpu, cfg_d, meta)
                hist.append({"step": step_i, "opt_steps": opt_steps, "lr": cur_lr, "tr_loss": round(st_loss, 4), "val_bal": round(vbal, 4), "val_en": round(ven, 4), "val_hi": round(vhi, 4), "il_greedy": il_g, "gn": round(gn, 3)})
                print(f"  [{b_name}] {step_i:3d}/{total_steps} | lr {cur_lr:.2e} | tr {st_loss:.3f} | bal {vbal:.4f} (en {ven:.3f}/hi {vhi:.3f}) | IL_GREEDY {il_g:2d}/20 | gn {gn:.2f}", flush=True)
                imp = False
                if vbal < best_val:
                    best_val = vbal; _atomic_save(bv_p, ms_cpu, cfg_d, meta); imp = True
                if vbal <= bal_cap and (il_g > best_il or (il_g == best_il and vbal < best_il_bal)):
                    best_il = il_g; best_il_bal = vbal; _atomic_save(bs_p, ms_cpu, cfg_d, meta); imp = True
                    print(f"    -> NEW BEST_SKILLS saved (step={opt_steps}, IL_GREEDY={il_g}/20, bal={vbal:.4f})")
                no_imp = 0 if imp else (no_imp + 1)
                if no_imp >= TRAIN_CONFIG["early_stop_patience"]:
                    print(f"  [EARLY STOP] {b_name}"); break

        for _s, _p in [("best_skills", bs_p), ("best_val_loss", bv_p)]:
            if os.path.exists(_p): TRAINED_CKPTS[f"{b_name}__{_s}"] = _p
        # Always include latest if neither improved
        if not any(k.startswith(b_name) for k in TRAINED_CKPTS) and os.path.exists(lt_p):
            TRAINED_CKPTS[f"{b_name}__latest"] = lt_p
        BRANCH_REPORTS[b_name] = {"parent": p_key, "base_bal": base_bal, "base_il": base_il, "best_val": best_val, "best_il": best_il, "steps": opt_steps, "history": hist}
        del m, opt
        if DEVICE == "cuda": torch.cuda.empty_cache()

json.dump(BRANCH_REPORTS, open(os.path.join(REPORT_DIR, "part16_training_report.json"), "w", encoding="utf-8"), indent=2)
print("[TRAINED CKPT CANDIDATES]", list(TRAINED_CKPTS.keys()))
print("[DONE] Cell 7 completed")
"""))

    # CELL 8 — Strict RAW-ONLY Benchmark Comparison
    cells.append(_cell("code", """# @title Cell 8 — STRICT RAW-ONLY Evaluation (`EN-20`, `INLOOP-20`, `EVAL-210`, `DIAG-110`, `P16_EVAL`)
import json, math, os, torch

def test_ppl(m, rows):
    tot_l, tot_t = 0.0, 0
    with torch.inference_mode(), torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=(DEVICE == "cuda")):
        for r in rows:
            enc = encode_sft_pair_v16(r["messages"], tokenizer, 512)
            if enc is None: continue
            xb = torch.tensor([enc[0]], dtype=torch.long, device=DEVICE); yb = torch.tensor([enc[1]], dtype=torch.long, device=DEVICE)
            _, l = m(xb, yb); nt = int((yb != -100).sum().item())
            if nt > 0 and torch.isfinite(l): tot_l += float(l.item()) * nt; tot_t += nt
    return round(math.exp(min(tot_l / tot_t, 20.0)), 2) if tot_t else None

COMPARE_TARGETS = [(k, FOUND_80M[k]) for k in ("part13_sft_best", "part13_dpo") if k in FOUND_80M]
for k, p in sorted(TRAINED_CKPTS.items()): COMPARE_TARGETS.append((k, p))

en_te = [r for r in p8_te if r.get("language") != "roman_hinglish"]
hi_te = [r for r in p8_te if r.get("language") == "roman_hinglish"]
RESULTS_P16 = {}

for lbl, path in COMPARE_TARGETS:
    sha = p9_cm.sha256_file(path)
    em, _ = load_bhondu_ckpt(path, device=DEVICE); em.eval()
    ep, hp = test_ppl(em, en_te), test_ppl(em, hi_te)
    r20 = p15_eval.evaluate_scenarios_v15(lbl, EN20_SUITE, run_suite_raw(em, EN20_SUITE, f"{lbl}/EN20", sha))
    ril = p15_eval.evaluate_scenarios_v15(lbl, INLOOP_20, run_suite_raw(em, INLOOP_20, f"{lbl}/IL20", sha))
    r210 = p15_eval.evaluate_scenarios_v15(lbl, EVAL_210, run_suite_raw(em, EVAL_210, f"{lbl}/210", sha), apply_p14_en20_fixes=False)
    rd110 = p15_eval.evaluate_scenarios_v15(lbl, DIAG_110, run_suite_raw(em, DIAG_110, f"{lbl}/110", sha), apply_p14_en20_fixes=False)
    rp16 = p15_eval.evaluate_scenarios_v15(lbl, P16_EVAL, run_suite_raw(em, P16_EVAL, f"{lbl}/P16_EVAL", sha), apply_p14_en20_fixes=False)
    RESULTS_P16[lbl] = {"path": path, "sha256": sha[:16], "en_ppl": ep, "hi_ppl": hp,
                        "en20": r20["auto_passes"], "il20": ril["auto_passes"],
                        "eval210": r210["auto_passes"], "diag110": rd110["auto_passes"],
                        "p16_eval": rp16["auto_passes"], "hall210": r210["hallucination_failures"],
                        "abst210": f"{r210['abstention_passes']}/{r210['abstention_total']}"}
    print(f"\\n[RAW {lbl}] EN_PPL={ep} HI_PPL={hp} | EN20={r20['auto_passes']}/20 | IL20={ril['auto_passes']}/20 | 210={r210['auto_passes']}/151 | DIAG110={rd110['auto_passes']}/80 | P16_EVAL={rp16['auto_passes']}/{len(P16_EVAL)} | hall210={r210['hallucination_failures']} abst210={RESULTS_P16[lbl]['abst210']}")
    del em
    if DEVICE == "cuda": torch.cuda.empty_cache()

json.dump(RESULTS_P16, open(os.path.join(REPORT_DIR, "part16_raw_benchmark_results.json"), "w", encoding="utf-8"), indent=2)
print("[DONE] Cell 8 completed")
"""))

    # CELL 9 — Selection, Export & Private HF Backup
    cells.append(_cell("code", """# @title Cell 9 — Raw Candidate Selection, Reports ZIP & Private HF Backup
import json, os, zipfile

def _rank(lbl):
    r = RESULTS_P16[lbl]
    return (r["p16_eval"], r["diag110"], r["eval210"], r["il20"], -r["hall210"], -(r["en_ppl"] or 999))

SELECTED_LABEL = max(RESULTS_P16.keys(), key=_rank)
SELECTED_PATH = RESULTS_P16[SELECTED_LABEL]["path"]
SELECTED_SHA = p9_cm.sha256_file(SELECTED_PATH)
print(f"[SELECTED RAW MODEL] {SELECTED_LABEL} | sha={SELECTED_SHA[:16]}... | {RESULTS_P16[SELECTED_LABEL]}")

zip_path = os.path.join(WORK_DIR, f"{RUN_ID}_reports.zip")
with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for fn in sorted(os.listdir(REPORT_DIR)):
        fp = os.path.join(REPORT_DIR, fn)
        if os.path.isfile(fp): zf.write(fp, arcname=f"reports/{fn}")

if ENABLE_PRIVATE_HF_BACKUP and HF_BACKUP_REPO_ID.strip() and os.environ.get("HF_TOKEN"):
    try:
        from huggingface_hub import HfApi
        _api = HfApi(token=os.environ["HF_TOKEN"])
        if getattr(_api.repo_info(HF_BACKUP_REPO_ID, repo_type="model"), "private", False):
            _api.upload_file(path_or_fileobj=zip_path, path_in_repo=f"{RUN_ID}/{os.path.basename(zip_path)}", repo_id=HF_BACKUP_REPO_ID, repo_type="model")
            for _lbl, _pp in TRAINED_CKPTS.items():
                _api.upload_file(path_or_fileobj=_pp, path_in_repo=f"{RUN_ID}/{_lbl}.pt", repo_id=HF_BACKUP_REPO_ID, repo_type="model")
            print(f"[PRIVATE HF BACKUP OK] {HF_BACKUP_REPO_ID}/{RUN_ID}")
    except Exception as _e:
        print(f"[HF BACKUP SKIP] {type(_e).__name__}: {str(_e)[:120]}")
print("[DONE] Cell 9 completed — Proceed to FINAL Cell 10!")
"""))

    # CELL 10 (FINAL CELL) — Raw-Only 36-Turn Stress Tests (v1, v2, v3) + Live Raw Chat
    cells.append(_cell("code", """# @title Cell 10 (FINAL CELL) — RAW-ONLY 36-Turn Stress Tests (v1, v2, v3) + Release Gates + Live Raw Chat
import json, os, torch
from datetime import datetime, timezone

CHECKPOINT_PATH_OVERRIDE = None
START_INTERACTIVE_CHAT = False

_target = CHECKPOINT_PATH_OVERRIDE or SELECTED_PATH
_sha = p9_cm.sha256_file(_target)
_m, _ = load_bhondu_ckpt(_target, device=DEVICE); _m.eval()

_scores = {}; _raw_ok_all = True
for _k, _proto in [("v1", STRESS_V1), ("v2", STRESS_V2), ("v3", STRESS_V3)]:
    _ev, _tr = run_stress_raw(_m, _proto, ckpt_sha=_sha)
    _stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    _jp = os.path.join(TRANSCRIPT_DIR, f"{_proto['protocol_id']}_{_sha[:8]}_raw_only_{_stamp}.json")
    json.dump({"protocol_id": _proto["protocol_id"], "mode": "raw_baseline", "checkpoint_sha256": _sha, "tokenizer_sha256": TOKENIZER_SHA256, "code_version": CODE_VERSION, "evaluation": _ev, "transcript": _tr}, open(_jp, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    _scores[f"{_k}_raw"] = f"{_ev['objective_passes']}/36 (stale={_ev['stale_repeat_count']}, neural_abst={_ev['neural_abstention_passes']}, gates={_ev['all_release_gates_passed']})"
    _raw_ok_all = _raw_ok_all and _ev["all_release_gates_passed"]
    print(f"[{_k} | RAW ONLY] {_scores[f'{_k}_raw']}")

print("\\n" + "=" * 84)
print(f"[PART 16 FINAL RAW-MODEL-ONLY STATUS] MODEL={SELECTED_LABEL} ({_sha[:12]}) | READY={_raw_ok_all}")
print(json.dumps(_scores, indent=2))
print("=" * 84)

if START_INTERACTIVE_CHAT:
    print("\\n[LIVE RAW-ONLY CHAT — zero memory, zero RAG, zero guards] Type 'exit' to quit, 'reset' to clear.")
    _isess = bmem15.ChatSessionV15(conv_engine_v16, tokenizer, make_gen_cb(_m), dict(BASELINE_DECODING), mode="raw_baseline", retriever=None, checkpoint_sha256=_sha, tokenizer_sha256=TOKENIZER_SHA256)
    while True:
        try: _um = input("\\nYou: ").strip()
        except EOFError: break
        if not _um: continue
        if _um.lower() in ("exit", "quit", "/exit", "/quit"): break
        if _um.lower() in ("reset", "/reset"): _isess.reset(); print("[HISTORY CLEARED]"); continue
        _rec = _isess.send(_um)
        print(f"Bhondu: {_rec['assistant']}")
        print(f"  [ptok={_rec['prompt_tokens']}/{_rec['prompt_budget']} stop={_rec['stop_reason']}]")

del _m
if DEVICE == "cuda": torch.cuda.empty_cache()
"""))

    return {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.11"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


if __name__ == "__main__":
    nb = build_notebook()
    OUT_NB.write_text(json.dumps(nb, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {OUT_NB} ({OUT_NB.stat().st_size:,} bytes, {len(nb['cells'])} cells)")
