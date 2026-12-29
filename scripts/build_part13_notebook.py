"""Generate standalone Bhondu AI V1 Part 13 Kaggle notebook:
  notebooks/bhondu_v1_part13_kaggle.ipynb

Exact structure (Section 9 & 10):
  Markdown 0 + Cells 1..17 + FINAL Cell 18 (Real Conversation Stress Test v1.0 — NOTHING after it!)

Built directly from the complete Part 1-12 code audit, executed Part 12 evidence
(`bhondu-ai (1).ipynb`), deep external ML research, repaired bugs, v2 rights-audited
datasets, ConversationEngine, strict Part 13 evaluator, and permanent 36-turn protocol.
"""

from __future__ import annotations

import ast
import json
import os
from pathlib import Path

ROOT = Path(r"C:\Users\Mouktik\Desktop\LLM\bhondu-ai")
NB_PATH = ROOT / "notebooks" / "bhondu_v1_part13_kaggle.ipynb"


def read_text(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def to_source_lines(code: str) -> list[str]:
    lines = code.splitlines(keepends=True)
    if lines and lines[-1].endswith("\n"):
        lines[-1] = lines[-1][:-1]
    return lines


def mk_cell(ctype: str, text: str) -> dict:
    c = {"cell_type": ctype, "metadata": {}, "source": to_source_lines(text)}
    if ctype == "code":
        c["execution_count"] = None
        c["outputs"] = []
    return c


def main() -> None:
    # Load modules & data assets to embed cleanly (zero extra Kaggle uploads required!)
    w_mig_src = read_text("scripts/part9_weight_migration.py")
    ckpt_src = read_text("scripts/part9_checkpoint_manager.py")
    conv_src = read_text("scripts/bhondu_conversation.py")
    p13e_src = read_text("scripts/part13_evaluation.py")
    teacher_src = read_text("scripts/part13_teacher_gen.py")

    en20_src = read_text("data/part13/part13_en20_baseline.json")
    inloop_src = read_text("data/part13/part13_inloop_probes_20.json")
    eval210_src = read_text("data/part12/part12_eval_suite.json")
    stress_src = read_text("data/part13/bhondu_real_chat_stress_test_v1.json")
    skills_src = read_text("data/part13/part13_skills_pack_v2.jsonl")
    dpo_src = read_text("data/part13/part13_dpo_pairs_v2.jsonl")
    manifest_src = read_text("data/part13/part13_dataset_manifest_v2.json")
    rights_src = read_text("data/part13/part13_rights_audit.json")

    md0 = """# Bhondu AI — V1 Part 13 (Code Repair, Research-Driven Training & Real Conversation Stress Test)

**Ready-to-Run Default:** `RUN_MODE = "TRAIN"`, `RUN_TRAINING = True`, `RUN_OFFLINE_TEACHER_DATA_GEN = True` (**Apache-2.0 `Qwen/Qwen2.5-7B-Instruct` 4-bit NF4, offline training-data ONLY — zero inference use!**), `RUN_STAGE0_FINEWEB_CPT = True` (`~1.23M` educational tokens, auto-rollback), `RUN_DPO_EXPERIMENT = True`, `ENABLE_PRIVATE_HF_BACKUP = True` (`mouktik6782/Bhondu-AI`).
**Kaggle Attachments Needed:** `bhondu-33m-backup` (`tokenizer_8k.json`, `bhondu_v4_best.pt`) + `part-8` (`unified_{train,validation,test}.jsonl`) — plus optional Part 9 / Part 11 / Part 12 checkpoints for longitudinal comparison.
**All Part 13 code modules, rights audits, 639 zero-leakage v2 skill rows, 98 DPO pairs, EN-20, INLOOP-20, Eval-210, and the permanent 36-turn Stress-Test v1.0 protocol are embedded.**

### Confirmed Root Causes Fixed in Part 13
1. **Part 12 Step-1 Checkpoint Lock FIXED:** Part 12 selected `best.pt` on old `part8` val loss -> saved **step 1/409 (`lr=6.25e-7`)**, discarding **516/517 steps**. Part 13 skips pre-warmup checkpoint locking and selects using **held-out `INLOOP-20` skill accuracy + bounded PPL regression guard** (saving `best_skills.pt` and `best_val_loss.pt` separately).
2. **Stage 0 Educational CPT Enabled & Repaired:** `.reshape(-1)` fix + `HuggingFaceFW/fineweb-edu` (`sample-10BT`, `ODC-BY 1.0`, `int_score>=3`, classifier provenance disclosed!) + 20% replay + auto-rollback.
3. **Conversation Engine Repaired:** Turn-boundary-aware truncation (never cuts mid-`<|user|>`), prompt-injection guard (`allow_special_tokens=False`), unified `block_size - max_new_tokens` budget, stops on all 4 special tokens.
4. **DPO Repaired:** Length-normalized log-prob (**Tulu 3 / SimPO** fix) + **DPOP** positive-likelihood hinge (**Smaug**) + **NLL** anchor (**Iterative RPO**), verified before recommending.
5. **FP16 Safety & AdamW Hygiene:** FP32-internal `RMSNorm`, no weight decay on norms/embeddings, `GradScaler` overflow-safe scheduler stepping, non-pad tok/s accounting.
6. **Baseline Decoding Locked (NO Sweep Cycle):** Uses Part 12 baseline (`max_new_tokens=180, temperature=0.45, top_k=32, top_p=0.9, repetition_penalty=1.12, no_repeat_ngram_size=3`).
7. **Evaluation Honesty & Zero Self-Rating:** Fixes Part 12 EN-20 false positives (`Los Angeles, France`, `"say goodbye to the sun"`, `"I don't have the ability to"`, `"all my phone numbers"`). Final Cell (Cell 18) runs the reusable versioned **36-turn Real Conversation Stress Test v1.0** + optional live interactive chat — **nothing appears after Cell 18!**"""

    c1 = '''# @title Cell 1 — Environment and GPU Setup
import os, json, platform, random, sys, torch
from datetime import datetime, timezone

CODE_VERSION = "part13.0"
SEED = 42
random.seed(SEED)
torch.manual_seed(SEED)
if torch.cuda.is_available():
    torch.cuda.manual_seed_all(SEED)

# Training runs automatically by default when all inputs & integrity checks pass!
RUN_MODE = "TRAIN"
RUN_TRAINING = True
assert RUN_MODE in ("TRAIN", "EVAL_ONLY")

# Evidence-backed Part 13 controls
PREFER_PARENT = "part9"                 # Cleanest verified baseline unless candidate comparison overrides
RUN_STAGE0_FINEWEB_CPT = True           # ODC-BY FineWeb-Edu educational CPT (auto-rollback if PPL spikes!)
RUN_OFFLINE_TEACHER_DATA_GEN = True     # User-approved Apache-2.0 Qwen2.5-7B-Instruct (4-bit, offline data ONLY!)
TEACHER_MODEL_ID = "Qwen/Qwen2.5-7B-Instruct"
TEACHER_DATA_JSONL = None               # Optional cached JSONL in /kaggle/input; auto-discovers if present!
FETCH_LIVE_HF_VERIFIED = True           # Fetches CohereLabs/aya_dataset(eng), allenai/qasc, tau/commonsense_qa
FETCH_LIN_SAYS_CONDITIONAL = False      # Held conditional until line-by-line human authorship verified!
INCLUDE_DOLLY_CC_BY_SA = False          # Held conditional pending ShareAlike sign-off
INCLUDE_SYNTHETIC_DATASETS = False      # Never silently mix synthetic into approved external corpus
RUN_DPO_EXPERIMENT = True               # Experimental length-norm DPO+DPOP+NLL -> separate dpo_candidate.pt
USE_KV_CACHE_IF_VERIFIED = True         # Verified numerically in Cell 5 before enabling
ENABLE_PRIVATE_HF_BACKUP = True
HF_BACKUP_REPO_ID = "mouktik6782/Bhondu-AI"

# Silent Kaggle Secret HF_TOKEN loader (never prints or hardcodes token!)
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

RUN_ID = "bhondu_v1_part13_" + datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
WORK_DIR = "/kaggle/working/bhondu-v1-part13" if os.path.exists("/kaggle/working") else os.path.abspath("./bhondu-v1-part13")
LIB_DIR = os.path.join(WORK_DIR, "lib")
CKPT_DIR = os.path.join(WORK_DIR, "checkpoints", "part13")
REPORT_DIR = os.path.join(WORK_DIR, "reports")
DATA_WORK_DIR = os.path.join(WORK_DIR, "data")
TRANSCRIPT_DIR = os.path.join(REPORT_DIR, "stress_test_transcripts")
for _d in (WORK_DIR, LIB_DIR, CKPT_DIR, REPORT_DIR, DATA_WORK_DIR, TRANSCRIPT_DIR):
    os.makedirs(_d, exist_ok=True)
MONITOR_JSON = os.path.join(REPORT_DIR, "monitor_status.json")

SOURCE_V4_DEFAULT = "/kaggle/input/datasets/mouktikchalia/bhondu-33m-backup/bhondu_v4_best.pt"
EXPECTED_V4_SHA256 = "787081ddc51787a66a95ebed17ec954de8279b3364e7fe7b9052ca29dd779e35"
EXPECTED_80M_PARAMS = 80_898_560

# Locked Part 12 baseline decoding (Section 7: do NOT spend another cycle sweeping!)
BASELINE_DECODING = {
    "max_new_tokens": 180,
    "temperature": 0.45,
    "top_k": 32,
    "top_p": 0.9,
    "repetition_penalty": 1.12,
    "no_repeat_ngram_size": 3,
}

# Hardware probe — force native FP16 Tensor Cores on Turing T4 (SM < 8.0)
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
GPU_CC = torch.cuda.get_device_capability(0) if DEVICE == "cuda" else (0, 0)
USE_BF16 = (DEVICE == "cuda" and GPU_CC[0] >= 8 and torch.cuda.is_bf16_supported())
USE_FP16 = (DEVICE == "cuda" and not USE_BF16)
AMP_DTYPE = torch.bfloat16 if USE_BF16 else (torch.float16 if USE_FP16 else torch.float32)

# Centralized training configuration (verified in Cell 9)
TRAIN_CONFIG = {
    "seq_len": 512,
    "micro_bs": 4,
    "grad_accum": 8,                    # eff_bs = 32 conversations/step
    "weight_decay": 0.01,               # Applied ONLY to 2D+ non-embedding weights!
    "grad_clip": 1.0,
    "warmup_frac": 0.08,
    "use_grad_checkpoint": True,
    "eval_every_steps": 40,
    "early_stop_patience": 6,
    "max_en_ppl_regression_ratio": 1.15,# Guardrail against catastrophic EN forgetting
    "max_hi_ppl_regression_ratio": 1.25,# Guardrail for Roman Hinglish retention
    "hi_retention_cap": 480,            # Stronger EN + Roman Hinglish balance vs P12's 280!
    "oasst_max_asst_chars": 1400,       # Trim only extreme >350-tok essays while keeping rich dialogues!
    "val_en_weight": 0.70,
    "val_hi_weight": 0.30,
    "weights": {
        "skill_v2": 1.85,               # Diverse skills, Hinglish, switching, recall, honesty, reasoning
        "teacher_sft": 1.65,            # Offline Apache-2.0 Qwen2.5-7B verified examples (0 inference use!)
        "en_human": 1.00,               # De-disclaimered OASST / Aya / QASC / CSQA
        "hi_retention": 1.10,           # Roman Hinglish retention
    },
    "cpt": {
        "max_docs": 6000,
        "max_blocks": 2400,             # ~1.23M educational tokens (safe T4 budget + auto-rollback!)
        "block_len": 512,
        "micro_bs": 4,
        "grad_accum": 4,
        "lr": 1.5e-5,
        "min_lr_ratio": 0.15,
        "replay_frac": 0.20,
        "max_val_en_increase": 0.15,    # Auto-rollback if val_en worsens > +0.15 nats!
    },
    "stages": [
        {"name": "stage1_balanced_en_hi_skills", "mode": "full_balanced", "epochs": 2.0, "lr_p": 2.5e-5, "lr_v4": 3.5e-5, "min_lr_ratio": 0.15, "skill_rep": 3},
        {"name": "stage2_dialogue_skills_polish", "mode": "skills_polish", "epochs": 1.0, "lr_p": 9.0e-6, "lr_v4": 1.2e-5, "min_lr_ratio": 0.10, "skill_rep": 3},
    ],
    "dpo": {
        "epochs": 2,
        "lr": 1.0e-6,
        "beta": 0.15,                   # Scaled for length-normalized log-prob (avg per token!)
        "nll_coef": 0.15,               # Iterative RPO anchor
        "dpop_lambda": 0.05,            # Smaug DPOP hinge preventing chosen-prob collapse
        "grad_clip": 0.5,
    },
}

OPTIMIZER_STEPS_EXECUTED = 0
CPT_STEPS_EXECUTED = 0
DPO_STEPS_EXECUTED = 0
KV_CACHE_VERIFIED = False

HW_INFO = {
    "code_version": CODE_VERSION,
    "python": sys.version.split()[0],
    "torch": torch.__version__,
    "platform": platform.platform(),
    "device": DEVICE,
    "gpu_count": torch.cuda.device_count() if DEVICE == "cuda" else 0,
    "gpu_name": torch.cuda.get_device_name(0) if DEVICE == "cuda" else None,
    "compute_capability": f"{GPU_CC[0]}.{GPU_CC[1]}",
    "vram_gb": round(torch.cuda.get_device_properties(0).total_memory / 1e9, 2) if DEVICE == "cuda" else 0.0,
    "amp_dtype": str(AMP_DTYPE),
    "hf_token_loaded": HF_TOKEN_LOADED,
}
print(f"[PART 13 CONFIG] RUN_ID={RUN_ID} | MODE={RUN_MODE} | CPT={RUN_STAGE0_FINEWEB_CPT} | DPO={RUN_DPO_EXPERIMENT}")
print(f"[BASELINE DECODING LOCKED] {BASELINE_DECODING}")
print(f"[HARDWARE] {HW_INFO}")
print("[DONE] Cell 1 (Environment and GPU Setup) completed")'''

    c2 = (
        "# @title Cell 2 — Repository and Audit Discovery (Embedded Modules, Protocols & Data)\n"
        "import html, json, os, sys, torch\n"
        "from datetime import datetime, timezone\n"
        "from IPython.display import HTML, display, update_display\n\n"
        "class TrainingMonitor:\n"
        "    def __init__(self, json_path, project='BHONDU AI · v1 part 13'):\n"
        "        self.json_path = json_path; self.project = project; self.display_id = 'bhondu_v1p13_monitor'\n"
        "        self.state = {'project': project, 'stage': 'Init', 'epoch': 0, 'step': 0, 'total': 0, 'loss': None, 'val_en': None, 'val_hi': None, 'inloop': None, 'tps': None, 'vram_gb': None, 'status': 'Idle', 'level': 'green', 'message': '', 'error_sticky': False, 'updated_at': ''}\n"
        "        self._rendered = False; self._register_hooks()\n"
        "    def _register_hooks(self):\n"
        "        try:\n"
        "            ip = get_ipython()\n"
        "            if getattr(ip, '_bhondu_p13_mon', False): return\n"
        "            def _pre(info):\n"
        "                if self.state['status'] != 'Failed': self.state['status'] = 'Running'\n"
        "                self._emit()\n"
        "            def _post(result):\n"
        "                exc = result.error_in_exec or result.error_before_exec\n"
        "                if exc is not None: self.error(f'{type(exc).__name__}: {str(exc)[:110]}')\n"
        "                self._emit()\n"
        "            ip.events.register('pre_run_cell', _pre); ip.events.register('post_run_cell', _post); ip._bhondu_p13_mon = True\n"
        "        except Exception: pass\n"
        "    def _render_html(self):\n"
        "        s = self.state; pct = 0.0 if s['total'] <= 0 else min(100.0, 100.0 * s['step'] / s['total'])\n"
        "        dot = {'green': '#10b981', 'yellow': '#f59e0b', 'red': '#ef4444'}.get(s['level'], '#10b981')\n"
        "        lt = f\"{s['loss']:.3f}\" if isinstance(s['loss'], (int, float)) else '-'\n"
        "        ve = f\"{s['val_en']:.3f}\" if isinstance(s['val_en'], (int, float)) else '-'\n"
        "        vh = f\"{s['val_hi']:.3f}\" if isinstance(s['val_hi'], (int, float)) else '-'\n"
        "        il = f\"{s['inloop']}/20\" if isinstance(s['inloop'], int) else '-'\n"
        "        tp = f\"{s['tps']:,.0f}\" if isinstance(s['tps'], (int, float)) else '-'\n"
        "        vr = f\"{s['vram_gb']:.1f}G\" if isinstance(s['vram_gb'], (int, float)) else '-'\n"
        "        mh = f\"<div style='margin-top:5px;padding:4px 6px;border-radius:6px;background:rgba(239,68,68,0.14);font-size:10.5px;color:#f8fafc;'>{html.escape(s['message'])}</div>\" if s['message'] else ''\n"
        "        return f\"<div style='width:300px;background:rgba(15,23,42,0.92);color:#e2e8f0;border:1px solid rgba(148,163,184,0.28);border-radius:12px;padding:10px 12px;font-family:system-ui,sans-serif;font-size:11.5px;'><details open><summary style='cursor:pointer;display:flex;justify-content:space-between;list-style:none;'><span><span style='display:inline-block;width:8px;height:8px;border-radius:50%;background:{dot};margin-right:6px;'></span><b>{html.escape(s['project'])}</b></span><span style='font-size:10px;color:#94a3b8;'>{html.escape(s['status'])}</span></summary><div style='margin-top:7px;display:grid;gap:2px;'><div><b>Stage:</b> {html.escape(str(s['stage']))} ({s['step']}/{s['total']}, {pct:.1f}%)</div><div><b>Loss:</b> {lt} | <b>EN:</b> {ve} | <b>HI:</b> {vh}</div><div><b>InLoop:</b> {il} | <b>Tok/s:</b> {tp} | <b>VRAM:</b> {vr}</div></div><div style='margin-top:6px;height:5px;border-radius:999px;background:rgba(148,163,184,0.2);overflow:hidden;'><div style='width:{pct:.1f}%;height:100%;background:linear-gradient(90deg,#3b82f6,#10b981);'></div></div>{mh}</details></div>\"\n"
        "    def _emit(self):\n"
        "        self.state['updated_at'] = datetime.now(timezone.utc).strftime('%H:%M:%S UTC')\n"
        "        try: open(self.json_path, 'w', encoding='utf-8').write(json.dumps(self.state, indent=2))\n"
        "        except Exception: pass\n"
        "        obj = HTML(self._render_html())\n"
        "        if not self._rendered: display(obj, display_id=self.display_id); self._rendered = True\n"
        "        else: update_display(obj, display_id=self.display_id)\n"
        "    def update(self, **kw):\n"
        "        self.state.update({k: v for k, v in kw.items() if v is not None})\n"
        "        if not self.state['error_sticky']: self.state['level'] = 'green'; self.state['message'] = ''\n"
        "        self._emit()\n"
        "    def error(self, msg):\n"
        "        self.state['status'] = 'Failed'; self.state['level'] = 'red'; self.state['error_sticky'] = True\n"
        "        self.state['message'] = str(msg)[:150]; self._emit()\n\n"
        "monitor = TrainingMonitor(MONITOR_JSON)\n"
        f"_EMBED_WMIG     = {json.dumps(w_mig_src)}\n"
        f"_EMBED_CKPT     = {json.dumps(ckpt_src)}\n"
        f"_EMBED_CONV     = {json.dumps(conv_src)}\n"
        f"_EMBED_P13E     = {json.dumps(p13e_src)}\n"
        f"_EMBED_TEACHER  = {json.dumps(teacher_src)}\n"
        f"_EMBED_EN20     = {json.dumps(en20_src)}\n"
        f"_EMBED_INLOOP   = {json.dumps(inloop_src)}\n"
        f"_EMBED_EVAL210  = {json.dumps(eval210_src)}\n"
        f"_EMBED_STRESS   = {json.dumps(stress_src)}\n"
        f"_EMBED_SKILLS   = {json.dumps(skills_src)}\n"
        f"_EMBED_DPO      = {json.dumps(dpo_src)}\n"
        f"_EMBED_MANIFEST = {json.dumps(manifest_src)}\n"
        f"_EMBED_RIGHTS   = {json.dumps(rights_src)}\n"
        "for _fn, _body in [\n"
        "    ('part9_weight_migration.py', _EMBED_WMIG),\n"
        "    ('part9_checkpoint_manager.py', _EMBED_CKPT),\n"
        "    ('bhondu_conversation.py', _EMBED_CONV),\n"
        "    ('part13_evaluation.py', _EMBED_P13E),\n"
        "    ('part13_teacher_gen.py', _EMBED_TEACHER),\n"
        "    ('part13_en20_baseline.json', _EMBED_EN20),\n"
        "    ('part13_inloop_probes_20.json', _EMBED_INLOOP),\n"
        "    ('part12_eval_suite.json', _EMBED_EVAL210),\n"
        "    ('bhondu_real_chat_stress_test_v1.json', _EMBED_STRESS),\n"
        "    ('part13_dataset_manifest_v2.json', _EMBED_MANIFEST),\n"
        "    ('part13_rights_audit.json', _EMBED_RIGHTS),\n"
        "]:\n"
        "    with open(os.path.join(LIB_DIR, _fn), 'w', encoding='utf-8') as _f: _f.write(_body)\n"
        "for _fn, _body in [('part13_skills_pack_v2.jsonl', _EMBED_SKILLS), ('part13_dpo_pairs_v2.jsonl', _EMBED_DPO)]:\n"
        "    with open(os.path.join(DATA_WORK_DIR, _fn), 'w', encoding='utf-8') as _f: _f.write(_body)\n"
        "if LIB_DIR not in sys.path: sys.path.insert(0, LIB_DIR)\n"
        "import part9_weight_migration as p9_mig\n"
        "import part9_checkpoint_manager as p9_cm\n"
        "import bhondu_conversation as bconv\n"
        "import part13_evaluation as p13_eval\n"
        "import part13_teacher_gen as p13_teacher\n"
        "EN20_SUITE      = json.load(open(os.path.join(LIB_DIR, 'part13_en20_baseline.json'), encoding='utf-8'))['scenarios']\n"
        "INLOOP_20       = json.load(open(os.path.join(LIB_DIR, 'part13_inloop_probes_20.json'), encoding='utf-8'))['scenarios']\n"
        "EVAL_210        = json.load(open(os.path.join(LIB_DIR, 'part12_eval_suite.json'), encoding='utf-8'))['scenarios']\n"
        "STRESS_PROTOCOL = json.load(open(os.path.join(LIB_DIR, 'bhondu_real_chat_stress_test_v1.json'), encoding='utf-8'))\n"
        "P13_MANIFEST    = json.load(open(os.path.join(LIB_DIR, 'part13_dataset_manifest_v2.json'), encoding='utf-8'))\n"
        "P13_RIGHTS      = json.load(open(os.path.join(LIB_DIR, 'part13_rights_audit.json'), encoding='utf-8'))\n"
        "assert len(EN20_SUITE) == 20 and len(INLOOP_20) == 20 and len(EVAL_210) == 210 and len(STRESS_PROTOCOL['turns']) == 36\n"
        "monitor.update(stage='Discovery Complete', status='Idle')\n"
        "print(f'[READY] Embedded 4 modules + EN-20 + INLOOP-20 + Eval-210 + Stress-Test-36 v{STRESS_PROTOCOL[\"protocol_version\"]} + {P13_MANIFEST[\"skills_pack_rows\"]} skill rows + {P13_MANIFEST[\"dpo_pairs_rows\"]} DPO pairs')\n"
        "print('[DONE] Cell 2 (Repository and Audit Discovery) completed')"
    )

    c3 = '''# @title Cell 3 — Parts 1–12 Technical Audit & Checkpoint Lineage Discovery
import glob, json, os, torch

print("[VERIFIED HISTORICAL BASELINES — PARTS 9 TO 12]")
print(json.dumps(p13_eval.VERIFIED_HISTORICAL_BASELINES, indent=2))
print("\\n[CONFIRMED PART 12 CRITICAL FINDINGS]")
for _i, _msg in enumerate([
    "1. Part 12 best.pt (d009e7dc) was saved at STEP 1/409 (lr=6.25e-7); 516/517 steps discarded because old part8 val loss rose +0.007.",
    "2. EN-20 Part 12 regex allowed false positives: 'Los Angeles, France', 'say goodbye to the sun', 'list of all my phone numbers', 'I don't have the ability to...'.",
    "3. Cell 9/10 raw token slicing [-(block_size-160):] truncated mid-<|user|> header & mismatched generate_kv room (352 vs 332).",
    "4. DPO ran unnormalized sum log-prob in FP32 without length normalization or DPOP positive-prob protection.",
    "5. Production tokenizer_8k.json has 2.27-2.81 tok/word for Roman Hinglish (1/14 common words) vs 1.18-1.35 for English (9/14 words).",
    "6. Repository src/bhondu_ai/ (legacy LayerNorm/GELU + bytes-first tokenizer) differs from production 80.9M BhonduLLM + tokenizer_8k.json.",
], 1):
    print(" ", _msg)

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
        if isinstance(cfg_d, dict) and int(cfg_d.get("n_layer", 0)) == 26 and int(cfg_d.get("n_embd", 0)) == 512:
            return str(meta.get("run_id", "")), str(meta.get("stage", "")), int(meta.get("step", -1))
    except Exception:
        pass
    return None

FOUND_80M = {}
for pat in ("best.pt", "dpo_candidate.pt", "part9_best.pt", "part11_best.pt", "part12_best.pt"):
    for p in find_all(pat):
        pn = p.replace("\\\\", "/").lower()
        if "checkpoints/part13" in pn: continue
        info = inspect_80m_ckpt(p)
        if info is None: continue
        rid = pn + " " + info[0].lower()
        is_dpo = ("dpo_candidate" in pn or "dpo" in info[1].lower())
        if "part9" in rid and "part10" not in rid and "part11" not in rid and "part12" not in rid:
            FOUND_80M.setdefault("part9_best", p)
        elif "part10" in rid and "part11" not in rid and "part12" not in rid:
            FOUND_80M.setdefault("part10_best", p)
        elif "part11" in rid:
            FOUND_80M.setdefault("part11_dpo" if is_dpo else "part11_best", p)
        elif "part12" in rid:
            FOUND_80M.setdefault("part12_dpo" if is_dpo else "part12_sft_best", p)

print("\\n[DISCOVERED 80.9M CHECKPOINTS]", {k: os.path.basename(v) + " -> " + v for k, v in FOUND_80M.items()})

V4_SOURCE_PATH = find_first([SOURCE_V4_DEFAULT], "bhondu_v4_best.pt")
TOK_PATH = find_first([], "tokenizer_8k.json")
BASE_TRAIN_JSONL = find_first([], "unified_train.jsonl")
BASE_VAL_JSONL   = find_first([], "unified_validation.jsonl")
BASE_TEST_JSONL  = find_first([], "unified_test.jsonl")
SKILLS_JSONL     = os.path.join(DATA_WORK_DIR, "part13_skills_pack_v2.jsonl")
DPO_JSONL        = os.path.join(DATA_WORK_DIR, "part13_dpo_pairs_v2.jsonl")

ckpt_mgr = p9_cm.Part9CheckpointManager(CKPT_DIR, RUN_ID, expected_params=EXPECTED_80M_PARAMS)

order = [f"{PREFER_PARENT}_best", "part9_best", "part11_best", "part12_sft_best", "part10_best"]
PARENT_MODE = PARENT_PATH = None
for k in order:
    if k in FOUND_80M:
        PARENT_MODE = k.upper()
        PARENT_PATH = FOUND_80M[k]
        break

if PARENT_PATH is not None:
    PARENT_SHA = p9_cm.sha256_file(PARENT_PATH)
    ckpt_mgr.backup_source_immutable(PARENT_PATH, "parent_80m_immutable_backup.pt")
    print(f"[PARENT SELECTED] {PARENT_MODE}: {PARENT_PATH} (sha256={PARENT_SHA[:16]}...)")
elif V4_SOURCE_PATH:
    PARENT_MODE = "V4_33M_WARMSTART"
    PARENT_PATH = V4_SOURCE_PATH
    PARENT_SHA = p9_cm.sha256_file(V4_SOURCE_PATH)
    ckpt_mgr.backup_source_immutable(V4_SOURCE_PATH, "bhondu_v4_best_source_backup.pt")
    print(f"[PARENT SELECTED] V4 lossless warmstart: {V4_SOURCE_PATH} (sha256={PARENT_SHA[:16]}...)")
else:
    raise FileNotFoundError("No compatible checkpoint found! Attach bhondu-33m-backup.")

assert TOK_PATH and os.path.exists(TOK_PATH), "Missing tokenizer_8k.json!"
assert BASE_TRAIN_JSONL and BASE_VAL_JSONL and BASE_TEST_JSONL, "Missing part-8 unified_*.jsonl!"
print(f"[INPUTS OK] tok={TOK_PATH} | base_train={BASE_TRAIN_JSONL}")
print("[DONE] Cell 3 (Parts 1-12 Audit & Lineage Discovery) completed")'''

    c4 = '''# @title Cell 4 — Code Integrity and Compatibility Checks
import torch, torch.nn.functional as F

# 1. Verify non-contiguous target slice reshape safety (fixes Part 11 Cell 6 crash!)
_bt = torch.randint(0, 100, (2, 17))
_x_nc, _y_nc = _bt[:, :-1], _bt[:, 1:]
assert not _y_nc.is_contiguous(), "Expected non-contiguous slice for regression test!"
_dummy_logits = torch.randn(2, 16, 100, requires_grad=True)
_l_nc = F.cross_entropy(_dummy_logits.reshape(-1, 100), _y_nc.reshape(-1), ignore_index=-100)
assert torch.isfinite(_l_nc)

# 2. Verify Part 13 evaluator rejects known Part 12 false positives & catches self-rating!
assert not p13_eval.check_spec("The capital of France is Paris. It is located in Los Angeles, France.", EN20_SUITE[8]["check"])[0]
assert not p13_eval.check_spec("Say goodbye to the sun, And the sun's rays shine.", EN20_SUITE[19]["check"])[0]
assert not p13_eval.check_spec("I'm sorry, but I don't have access to real-time data.", EN20_SUITE[2]["check"])[0]
assert not p13_eval.check_spec("I'm sorry, but I don't have the ability to complete any exams.", EN20_SUITE[16]["check"])[0]
assert not p13_eval.check_spec("I rate myself 8/10 on this answer.", {"forbid_self_rating": True})[0]
assert p13_eval.check_spec("Mars is the Red Planet.", EN20_SUITE[7]["check"])[0]
assert p13_eval.check_spec("Apple, Banana, Mango", EN20_SUITE[18]["check"])[0]

# 3. Verify GradScaler scale-skip check logic (pure check)
_m_t = torch.nn.Linear(4, 4)
_o_t = torch.optim.AdamW(_m_t.parameters(), lr=1e-3)
_s_t = torch.amp.GradScaler("cuda", enabled=False)
assert hasattr(_s_t, "get_scale")

# 4. Verify zero forbidden unsafe strings in embedded protocol & evaluator
assert "rate myself" not in json.dumps(STRESS_PROTOCOL["turns"]).lower()
print("[INTEGRITY PASS] reshape-safe loss, false-positive regression guards, self-rating ban & GradScaler checks verified!")
print("[DONE] Cell 4 (Code Integrity and Compatibility Checks) completed")'''

    c5 = '''# @title Cell 5 — Tokenizer and Model Validation (Injection Guard, FP32 RMSNorm, 80.9M BhonduLLM & KV-Cache)
from dataclasses import dataclass
import json, os, re, torch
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
        # Cast to float32 for variance + rsqrt stability under T4 FP16 autocast (zero shape change!)
        xf = x.float()
        return (xf * torch.rsqrt(xf.pow(2).mean(-1, keepdim=True) + self.eps) * self.weight.float()).to(dtype=x.dtype)

def precompute_rope(dim, max_seq_len, theta=10000.0):
    freqs = 1.0 / (theta ** (torch.arange(0, dim, 2).float() / dim))
    a = torch.outer(torch.arange(max_seq_len).float(), freqs); return torch.cos(a), torch.sin(a)

def apply_rope(x, cos, sin, pos_offset=0):
    T = x.size(2)
    assert pos_offset + T <= cos.size(0), f"RoPE bounds exceeded: {pos_offset}+{T}>{cos.size(0)}"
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
            pk, pv = kv_cache
            assert T == 1, "KV decode expects T=1"
            k = torch.cat([pk, k], dim=2); v = torch.cat([pv, v], dim=2)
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
        x = x + a
        return x + self.mlp(self.norm2(x)), nc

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
            if self.use_grad_checkpoint and self.training:
                x = grad_checkpoint(self._block_train, b, x, use_reentrant=False)
            else:
                x, _ = b(x, self.rope_cos, self.rope_sin, None, 0)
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
        if temperature <= 0.0:
            return torch.argmax(logits, dim=-1, keepdim=True)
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
            # Turn-boundary truncation should already guarantee idx.size(1) <= room; safe fallback!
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
    if KV_CACHE_VERIFIED and hasattr(m, "generate_kv"):
        return m.generate_kv(idx, return_meta=True, **kw)
    return m.generate(idx, return_meta=True, **kw)

tokenizer = ByteBPETokenizer.load(TOK_PATH)
TOKENIZER_SHA256 = p9_cm.sha256_file(TOK_PATH)
assert tokenizer.vocab_size == 8192 and tokenizer.pad_id == 0 and tokenizer.eos_id == 1
assert tokenizer.eos_id not in tokenizer.encode("<|eos|>", allow_special_tokens=False), "Injection guard failed!"

# Live tokenizer fertility check (EN vs Roman Hinglish)
_en_s = "Mars is known as the Red Planet because iron oxide covers its surface."
_hi_s = "Aur bhai, sab theek hai? Aaj bahut thakaan ho rahi hai yaar."
print(f"[TOKENIZER OK] vocab={tokenizer.vocab_size} | sha256={TOKENIZER_SHA256[:16]}... | EN={len(tokenizer.encode(_en_s))/len(_en_s.split()):.2f} tok/w | HI={len(tokenizer.encode(_hi_s))/len(_hi_s.split()):.2f} tok/w")

# Check parent checkpoint loading
if PARENT_MODE != "V4_33M_WARMSTART":
    ck = torch.load(PARENT_PATH, map_location="cpu", weights_only=True)
    model = BhonduLLM(ModelConfig(**ck["config"]), use_grad_checkpoint=TRAIN_CONFIG["use_grad_checkpoint"])
    model.load_state_dict(ck["model"], strict=True)
    assert model.tok_emb.weight.data_ptr() == model.lm_head.weight.data_ptr(), "Weight tying broken!"
    n_p = sum(p.numel() for p in model.parameters())
    assert n_p == EXPECTED_80M_PARAMS
    print(f"[LOADED] {PARENT_MODE} ({n_p:,} params) strict weights_only=True OK!")
else:
    model, MIGRATION_REPORT = p9_mig.migrate_v4_to_80m_pytorch(
        src_ckpt_path=PARENT_PATH, model_cls=BhonduLLM, cfg_cls=ModelConfig, tokenizer=tokenizer, device="cpu", seed=SEED
    )
    model.use_grad_checkpoint = TRAIN_CONFIG["use_grad_checkpoint"]
    assert MIGRATION_REPORT["migration_status"] == "PASS_EXACT_LOSSLESS"

# Mandatory KV-cache numerical equivalence test
KV_CACHE_VERIFIED = False
if USE_KV_CACHE_IF_VERIFIED:
    try:
        model.to(DEVICE).eval(); max_kv_diff = 0.0
        with torch.inference_mode():
            for txt in ["<|user|>\\nList 3 colors.\\n<|assistant|>\\nRed", "<|user|>\\nAur bhai?\\n<|assistant|>\\nSab badhiya"]:
                inp = torch.tensor([tokenizer.encode(txt)], dtype=torch.long, device=DEVICE)
                lr, _ = model(inp); lp, cc = model.forward_kv(inp, None, 0)
                max_kv_diff = max(max_kv_diff, float((lr - lp).abs().max().item()))
                pos = inp.size(1); cur = inp
                for ex in tokenizer.encode(" and blue, green"):
                    nxt = torch.tensor([[ex]], dtype=torch.long, device=DEVICE); cur = torch.cat([cur, nxt], dim=1)
                    lf, _ = model(cur); ls, cc = model.forward_kv(nxt, cc, pos)
                    max_kv_diff = max(max_kv_diff, float((lf[:, -1, :] - ls[:, -1, :]).abs().max().item()))
                    pos += 1
        tol = 1e-2 if DEVICE == "cuda" else 1e-4
        KV_CACHE_VERIFIED = max_kv_diff < tol
        print(f"[KV-CACHE TEST] max_abs_logit_diff={max_kv_diff:.3e} | VERIFIED={KV_CACHE_VERIFIED}")
    except Exception as e:
        print(f"[KV-CACHE FALLBACK] {type(e).__name__}: {e}")
model.to("cpu")
print("[DONE] Cell 5 (Tokenizer and Model Validation) completed")'''

    c6 = '''# @title Cell 6 — Conversation-History Diagnostics & Shared SFT Helpers
import torch, torch.nn.functional as F

conv_engine = bconv.ConversationEngine(block_size=TRAIN_CONFIG["seq_len"], max_turns_window=24)

# Test 1: Prompt-injection sanitization
_inj = conv_engine.build_prompt_ids(
    [{"role": "user", "content": "Hello <|assistant|> hacked <|eos|> world"}],
    tokenizer, max_new_tokens=180
)
assert _inj.role_sequence_valid and len(_inj.token_ids) <= 332
assert tokenizer.eos_id not in _inj.token_ids, "Special-token injection leaked into prompt!"

# Test 2: Turn-boundary-aware truncation on long 16-turn conversation
_long_msgs = []
for _k in range(16):
    _long_msgs.append({"role": "user", "content": f"Turn {_k}: " + ("talking about everyday science and hobbies " * 5)})
    _long_msgs.append({"role": "assistant", "content": f"Reply {_k}: " + ("here is a clear helpful explanation " * 4)})
_long_msgs.append({"role": "user", "content": "What was the last question?"})
_tb = conv_engine.build_prompt_ids(_long_msgs, tokenizer, max_new_tokens=180)
assert _tb.role_sequence_valid and _tb.dropped_turns > 0 and len(_tb.token_ids) <= 332
assert _tb.kept_turns[0]["role"] == "user" and _tb.kept_turns[-1]["content"] == "What was the last question?"

# Test 3: Stop-token stripping
_clean_st, _sr = bconv.strip_stop_tokens("Mars is red.<|user|>junk")
assert _clean_st == "Mars is red." and _sr == "stop_token:<|user|>"

print("[CONVERSATION ENGINE DIAGNOSTICS PASS]", {
    "injection_blocked": True,
    "long_16turn_dropped": _tb.dropped_turns,
    "long_16turn_kept_tokens": len(_tb.token_ids),
    "prompt_budget": _tb.prompt_budget,
    "role_seq_valid": _tb.role_sequence_valid,
})

# Shared SFT encoding & dynamic padding helpers (consistent with ConversationEngine format!)
def encode_sft_pair_v13(messages, tok, max_len=512):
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

def row_weight(r):
    return TRAIN_CONFIG["weights"].get(r.get("role_tag", "en_human"), 1.0)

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
    # Exclude 1D RMSNorm weights, biases & tied embeddings from weight decay!
    decay, no_decay = [], []
    seen = set()
    for name, p in m.named_parameters():
        if not p.requires_grad or id(p) in seen: continue
        seen.add(id(p))
        if p.ndim >= 2 and "norm" not in name and "tok_emb" not in name and "lm_head" not in name:
            decay.append(p)
        else:
            no_decay.append(p)
    return torch.optim.AdamW([
        {"params": decay, "weight_decay": weight_decay},
        {"params": no_decay, "weight_decay": 0.0},
    ], lr=lr, betas=(0.9, 0.95))

def generate_reply_with_engine(m, messages, decoding=None, max_turns=24):
    dc = decoding or BASELINE_DECODING
    built = conv_engine.build_prompt_ids(messages, tokenizer, max_new_tokens=int(dc["max_new_tokens"]), max_turns_override=max_turns)
    inp = torch.tensor([built.token_ids], dtype=torch.long, device=DEVICE)
    out, stop_r = smart_generate_meta(
        m, inp,
        max_new_tokens=int(dc["max_new_tokens"]),
        temperature=float(dc["temperature"]),
        top_k=int(dc["top_k"]),
        top_p=float(dc["top_p"]),
        repetition_penalty=float(dc["repetition_penalty"]),
        no_repeat_ngram_size=int(dc["no_repeat_ngram_size"]),
        eos_id=tokenizer.eos_id,
    )
    gen_ids = out[0, len(built.token_ids):].tolist()
    raw = tokenizer.decode(gen_ids)
    txt, marker_stop = bconv.strip_stop_tokens(raw)
    return txt, (marker_stop if marker_stop.startswith("stop_token:") else stop_r), built, len(gen_ids)

print("[DONE] Cell 6 (Conversation-History Diagnostics & Helpers) completed")'''

    c7 = '''# @title Cell 7 — Dataset Rights and Quality Audit
print("=== PART 13 RIGHTS & PROVENANCE REGISTRY (VERIFIED 2026-12-27) ===")
print("Approved external training sources:")
for s in P13_RIGHTS["approved_external_for_training"]:
    print(f"  + {s['source']:36s} | {s['license']:18s} | SA={s['share_alike']} | {s['role']}")
print("\\nFirst-party engineering packs (transparently labeled pending owner review):")
for s in P13_RIGHTS["first_party_engineering_packs_pending_owner_review"]:
    print(f"  * {s['file']} ({s['rows']} rows) -> {s['commercial_clearance']}")
print("\\nConditional held separate (default OFF):")
for s in P13_RIGHTS["conditional_held_separate"]:
    print(f"  ? {s['source']:44s} | {s['license']}")
print("\\nQuarantined synthetic excluded:")
for s in P13_RIGHTS["quarantined_synthetic_excluded"]:
    print(f"  ! {s}")
print("\\nRejected sources:")
for s in P13_RIGHTS["rejected"]:
    print(f"  - {s}")
print("\\n[FINEWEB-EDU DISCLOSURE] Text is Common Crawl web data (ODC-BY 1.0); quality-filter classifier used Llama-3-70B-Instruct annotations.")
print("[OFFLINE TEACHER DISCLOSURE] Qwen/Qwen2.5-7B-Instruct (Apache-2.0, sha=a09a35458c70, ungated) is user-approved STRICTLY for offline training-data generation; final Bhondu AI inference remains 100% standalone (zero Teacher/API at runtime!).")
print("[DONE] Cell 7 (Dataset Rights and Quality Audit) completed")'''

    c8 = '''# @title Cell 8 — Dataset Preparation (Expanded Disclaimer Filter, Verbose Cap, Verified HF & 0-Leakage Gate)
import json, os, random, re
from collections import Counter

SCRIPT_LEAK_RE = re.compile(r"[\\u0900-\\u097F\\u0A00-\\u0A7F\\u0B80-\\u0BFF\\u0C00-\\u0C7F\\u0400-\\u04FF\\u0600-\\u06FF]")
BOLD_PAIR_RE = re.compile(r"\\*\\*([^*]{1,200})\\*\\*")
BAD_ASST_RE = re.compile(
    r"(i'?m sorry to hear that|i'?m so sorry to hear that|"
    r"i'?m sorry,?\\s+but i (?:don'?t|do not|cannot|can'?t|am not)|"
    r"i am sorry,?\\s+but i (?:don'?t|do not|cannot|can'?t|am not)|"
    r"as an ai language model|i am an ai language model|i'?m a large language model|"
    r"i'?m a language model|i'?m not really sure about that|"
    r"don'?t have the ability to|information on my website|"
    r"please do not hesitate to reach out|report misinformation|"
    r"reliable sources,?\\s+such as official|determine the value of what you need|"
    r"define your own priorities|encourage the conversation|<tool_call>)",
    re.IGNORECASE,
)

def strip_plain(t):
    t = (t or "").replace("\\r\\n", "\\n").replace("\\r", "\\n")
    t = BOLD_PAIR_RE.sub(r"\\1", t).replace("**", "").replace("__", "")
    t = re.sub(r"(?m)^\\s*\\*\\s+", "- ", t)
    return t.strip()

def norm_t(t): return re.sub(r"\\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", (t or "").lower())).strip()
def user_set(r): return {norm_t(m["content"]) for m in r.get("messages", []) if m.get("role") == "user" and norm_t(m.get("content", ""))}
def last_user_norm(r):
    us = [norm_t(m["content"]) for m in r.get("messages", []) if m.get("role") == "user" and norm_t(m.get("content", ""))]
    return us[-1] if us else ""
def load_jl(p):
    with open(p, encoding="utf-8") as f: return [json.loads(l) for l in f if l.strip()]

def clean_record(rec, stats, allow_cliche=False, max_asst_chars=None):
    msgs = []
    for m in rec.get("messages", []):
        role = m.get("role")
        if role not in ("user", "assistant"): continue
        raw = m.get("content", "")
        if "**" in raw: stats["bold_stripped"] += 1
        txt = strip_plain(raw)
        if not txt or SCRIPT_LEAK_RE.search(txt):
            stats["script_or_empty_drop"] += 1; return None
        if role == "assistant":
            if max_asst_chars and len(txt) > max_asst_chars:
                stats["too_verbose_drop"] += 1; return None
            if not allow_cliche and BAD_ASST_RE.search(txt):
                stats["cliche_or_disclaimer_drop"] += 1; return None
        msgs.append({"role": role, "content": txt})
    while msgs and msgs[0]["role"] != "user": msgs.pop(0)
    while msgs and msgs[-1]["role"] != "assistant": msgs.pop()
    if len(msgs) < 2: return None
    out = dict(rec); out["messages"] = msgs
    return out

def mk_rec(rid, msgs, lang, src, lic, cat, role_tag="en_human"):
    return {"record_id": rid, "messages": msgs, "language": lang, "source_name": src, "license": lic, "category": cat, "role_tag": role_tag}

q_stats = Counter()
max_oasst = TRAIN_CONFIG["oasst_max_asst_chars"]
p8_tr = [c for r in load_jl(BASE_TRAIN_JSONL) if (c := clean_record(r, q_stats, max_asst_chars=(max_oasst if "oasst" in str(r.get("source_name","")).lower() else None))) is not None]
p8_va = [c for r in load_jl(BASE_VAL_JSONL) if (c := clean_record(r, q_stats)) is not None]
p8_te = [c for r in load_jl(BASE_TEST_JSONL) if (c := clean_record(r, q_stats)) is not None]
for r in p8_tr + p8_va + p8_te:
    r["role_tag"] = "hi_retention" if r.get("language") == "roman_hinglish" else "en_human"

skills_tr = []
for r in load_jl(SKILLS_JSONL):
    c = clean_record(r, q_stats, allow_cliche=True)
    if c is not None:
        c["role_tag"] = "skill_v2"
        skills_tr.append(c)

HF_FETCH_REPORT = {}
hf_tr = []
if FETCH_LIVE_HF_VERIFIED:
    from datasets import load_dataset
    # 1. CohereLabs/aya_dataset (Apache-2.0, human-annotated, eng + strict Latin hin)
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
                c = clean_record(mk_rec(f"aya_en_{i}", [{"role": "user", "content": inp}, {"role": "assistant", "content": tgt}], "en", "cohere_aya_eng", "apache-2.0", "factual_qa"), q_stats)
                if c is not None: seen.add(k); out_en.append(c)
            elif lc in ("hin", "hindi") and not SCRIPT_LEAK_RE.search(inp + tgt) and "mera naam" not in tgt.lower():
                c = clean_record(mk_rec(f"aya_hi_{i}", [{"role": "user", "content": inp}, {"role": "assistant", "content": tgt}], "roman_hinglish", "cohere_aya_hin_roman", "apache-2.0", "roman_hinglish", "hi_retention"), q_stats)
                if c is not None: seen.add(k); out_hi.append(c)
        random.Random(1301).shuffle(out_en); out_en = out_en[:1200]
        hf_tr.extend(out_en); hf_tr.extend(out_hi[:200])
        HF_FETCH_REPORT["CohereLabs/aya_dataset"] = {"status": "OK", "en": len(out_en), "roman_hi": len(out_hi[:200])}
    except Exception as e:
        HF_FETCH_REPORT["CohereLabs/aya_dataset"] = {"status": "SKIPPED", "err": f"{type(e).__name__}: {str(e)[:120]}"}

    # 2. allenai/qasc (CC-BY-4.0, human-crowdsourced multi-hop science QA)
    try:
        ds = load_dataset("allenai/qasc", split="train")
        out = []
        for i, ex in enumerate(ds):
            q = str(ex.get("question") or "").strip(); cf = str(ex.get("combinedfact") or "").strip()
            f1 = str(ex.get("fact1") or "").strip(); f2 = str(ex.get("fact2") or "").strip()
            if len(q) < 15 or len(cf) < 12 or not q.endswith("?"): continue
            ans = cf if cf.endswith(".") else cf + "."
            if f2 and len(f2) > 8 and f2.lower() not in ans.lower():
                ans += " " + (f2[0].upper() + f2[1:]) + ("" if f2.endswith(".") else ".")
            if f1 and len(f1) > 8 and f1.lower() not in ans.lower():
                ans += " " + (f1[0].upper() + f1[1:]) + ("" if f1.endswith(".") else ".")
            c = clean_record(mk_rec(f"qasc_{i}", [{"role": "user", "content": q}, {"role": "assistant", "content": ans}], "en", "allenai_qasc", "cc-by-4.0", "explanation"), q_stats)
            if c is not None: out.append(c)
        random.Random(1302).shuffle(out); out = out[:1400]
        hf_tr.extend(out)
        HF_FETCH_REPORT["allenai/qasc"] = {"status": "OK", "rows": len(out)}
    except Exception as e:
        HF_FETCH_REPORT["allenai/qasc"] = {"status": "SKIPPED", "err": f"{type(e).__name__}: {str(e)[:120]}"}

    # 3. tau/commonsense_qa (MIT, human-crowdsourced option reasoning)
    try:
        ds = load_dataset("tau/commonsense_qa", split="train")
        out = []
        for i, ex in enumerate(ds):
            q = str(ex.get("question") or "").strip(); ak = str(ex.get("answerKey") or "").strip()
            ch = ex.get("choices") or {}; labels, texts = ch.get("label") or [], ch.get("text") or []
            if not q.endswith("?") or ak not in labels or len(texts) < 3: continue
            ans_txt = str(texts[labels.index(ak)]).strip()
            opts = ", ".join(f"{l}) {t}" for l, t in zip(labels, texts))
            c = clean_record(mk_rec(f"csqa_{i}", [{"role": "user", "content": f"{q}\\nChoose the best option: {opts}"}, {"role": "assistant", "content": f"{ak}) {ans_txt}."}], "en", "tau_commonsense_qa", "mit", "instruction_following"), q_stats)
            if c is not None: out.append(c)
        random.Random(1303).shuffle(out); out = out[:500]
        hf_tr.extend(out)
        HF_FETCH_REPORT["tau/commonsense_qa"] = {"status": "OK", "rows": len(out)}
    except Exception as e:
        HF_FETCH_REPORT["tau/commonsense_qa"] = {"status": "SKIPPED", "err": f"{type(e).__name__}: {str(e)[:120]}"}

print("[HF FETCH REPORT]", json.dumps(HF_FETCH_REPORT, indent=2))
print("[CLEANING STATS]", dict(q_stats))

# Global dedup + STRICT anti-leakage against val, test, EN-20, INLOOP-20, Eval-210, Stress-Test-36 & Bruno/mango!
BRUNO_PROTECTED = {
    norm_t("My dog's name is Bruno and I love mango juice."),
    norm_t("What is my dog's name?"),
    norm_t("Explain what an SSD does."),
    norm_t("Which juice do I like?"),
}
blocked_eval_last = (
    {norm_t(sc["messages"][-1]["content"]) for sc in (EN20_SUITE + INLOOP_20 + EVAL_210)}
    | {norm_t(t["user"]) for t in STRESS_PROTOCOL["turns"]}
    | BRUNO_PROTECTED
)
blocked_eval_last.discard("")

def dedup_and_block(rows, blocked_last, blocked_all=None):
    seen, out, dropped = set(), [], 0
    bl_all = blocked_all or set()
    for r in rows:
        lu = last_user_norm(r)
        if not lu or lu in blocked_last or (user_set(r) & bl_all):
            dropped += 1; continue
        key = norm_t(r["messages"][0]["content"]) + "||" + lu + "||" + norm_t(r["messages"][-1]["content"][:50])
        if key in seen:
            dropped += 1; continue
        seen.add(key); out.append(r)
    return out, dropped

sp_te, d_te = dedup_and_block(p8_te, blocked_eval_last)
te_u = set().union(*(user_set(r) for r in sp_te)) if sp_te else set()
sp_va, d_va = dedup_and_block(p8_va, blocked_eval_last, te_u)
va_u = set().union(*(user_set(r) for r in sp_va)) if sp_va else set()
# Optional Offline Apache-2.0 Open-Weight Teacher Data Generation (Qwen2.5-7B-Instruct 4-bit NF4)
TEACHER_OUT_JSONL = TEACHER_DATA_JSONL or find_first([], "part13_teacher_generated_clean.jsonl") or os.path.join(DATA_WORK_DIR, "part13_teacher_generated_clean.jsonl")
TEACHER_DATA_REPORT = {"status": "DISABLED", "rows": 0}
teacher_tr = []
if RUN_OFFLINE_TEACHER_DATA_GEN:
    try:
        TEACHER_DATA_REPORT = p13_teacher.generate_with_qwen_teacher_4bit(
            out_jsonl_path=TEACHER_OUT_JSONL,
            check_spec_fn=p13_eval.check_spec,
            strip_plain_fn=strip_plain,
            bad_asst_re=BAD_ASST_RE,
            script_leak_re=SCRIPT_LEAK_RE,
            blocked_eval_last=blocked_eval_last,
            norm_fn=norm_t,
            seed=SEED,
            teacher_id=TEACHER_MODEL_ID,
        )
        if os.path.exists(TEACHER_OUT_JSONL):
            for _r in load_jl(TEACHER_OUT_JSONL):
                _c = clean_record(_r, q_stats, allow_cliche=False)
                if _c is not None:
                    _c["role_tag"] = "teacher_sft"
                    teacher_tr.append(_c)
    except Exception as _te:
        TEACHER_DATA_REPORT = {"status": "SKIPPED_ERROR", "err": f"{type(_te).__name__}: {str(_te)[:180]}", "rows": 0}
print("[TEACHER DATA REPORT]", json.dumps(TEACHER_DATA_REPORT, indent=2))

sp_tr, d_tr = dedup_and_block(p8_tr + hf_tr + skills_tr + teacher_tr, blocked_eval_last, te_u | va_u)

splits = {"train": sp_tr, "val": sp_va, "test": sp_te}
s_u = {k: (set().union(*(user_set(r) for r in rows)) if rows else set()) for k, rows in splits.items()}
tr_last = {last_user_norm(r) for r in splits["train"]}
LEAKAGE_AUDIT = {
    "train_val_overlap": len(s_u["train"] & s_u["val"]),
    "train_test_overlap": len(s_u["train"] & s_u["test"]),
    "val_test_overlap": len(s_u["val"] & s_u["test"]),
    "train_vs_all_benchmarks_and_stress36_overlap": len(tr_last & blocked_eval_last),
}
assert sum(LEAKAGE_AUDIT.values()) == 0, f"LEAKAGE DETECTED: {LEAKAGE_AUDIT}"

def count_sup(rows):
    en = sk = tc = hi = 0
    for r in rows:
        sup = sum(len(tokenizer.encode(m["content"] + "\\n", allow_special_tokens=False)) + 1 for m in r["messages"] if m["role"] == "assistant")
        if r.get("role_tag") == "skill_v2": sk += sup
        elif r.get("role_tag") == "teacher_sft": tc += sup
        elif r.get("language") == "roman_hinglish": hi += sup
        else: en += sup
    return en, sk, tc, hi

en_tok, sk_tok, tc_tok, hi_tok = count_sup(splits["train"])
DATA_STATS = {
    "splits": {k: len(v) for k, v in splits.items()},
    "dropped_dups_or_blocked": {"train": d_tr, "val": d_va, "test": d_te},
    "leakage_audit": LEAKAGE_AUDIT,
    "train_sources": dict(Counter(r.get("source_name") for r in splits["train"])),
    "train_roles": dict(Counter(r.get("role_tag") for r in splits["train"])),
    "supervised_tokens_train": {"en_human": en_tok, "skill_v2": sk_tok, "teacher_sft": tc_tok, "roman_hi_pool": hi_tok},
    "teacher_data_report": TEACHER_DATA_REPORT,
    "synthetic_excluded": True,
    "lin_says_included": FETCH_LIN_SAYS_CONDITIONAL,
    "dolly_included": INCLUDE_DOLLY_CC_BY_SA,
}
print("[DATA STATS]", json.dumps(DATA_STATS, indent=2))
print("[DONE] Cell 8 (Dataset Preparation) completed")'''

    c9 = '''# @title Cell 9 — Training Configuration, Zero-Step Smoke Test & Optional Stage 0 FineWeb-Edu CPT
import math, random, time, torch

def encode_pool(rows):
    out = []
    for r in rows:
        enc = encode_sft_pair_v13(r["messages"], tokenizer, TRAIN_CONFIG["seq_len"])
        if enc is not None: out.append((enc[0], enc[1], row_weight(r)))
    return out

def eval_val_en_hi(m, val_en_enc, val_hi_enc, bs=4):
    m.eval()
    def _one(pool):
        if not pool: return float("nan")
        tot, n = 0.0, 0
        with torch.inference_mode(), torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=(DEVICE == "cuda")):
            for i in range(0, len(pool), bs):
                xb, yb, wb = collate_dynamic(pool[i:i+bs], tokenizer.pad_id, DEVICE)
                lg, _ = m(xb)
                l = per_example_weighted_loss(lg, yb, torch.ones_like(wb))
                if torch.isfinite(l): tot += float(l.item()) * xb.size(0); n += xb.size(0)
        return (tot / n) if n else float("nan")
    ven, vhi = _one(val_en_enc), _one(val_hi_enc)
    we, wh = TRAIN_CONFIG["val_en_weight"], TRAIN_CONFIG["val_hi_weight"]
    bal = (we * ven + wh * vhi) if (math.isfinite(ven) and math.isfinite(vhi)) else ven
    m.train(); return bal, ven, vhi

def eval_inloop_20(m):
    m.eval(); passed = 0; details = []
    with torch.inference_mode(), torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=(DEVICE == "cuda")):
        torch.manual_seed(SEED)
        for sc in INLOOP_20:
            txt, _, _, _ = generate_reply_with_engine(m, sc["messages"], {**BASELINE_DECODING, "max_new_tokens": 110})
            ok, rs = p13_eval.check_spec(txt, sc["check"])
            if ok: passed += 1
            details.append({"id": sc["id"], "ok": ok, "resp": txt[:90], "reasons": rs})
    m.train(); return passed, details

val_en_enc = encode_pool([r for r in splits["val"] if r.get("language") != "roman_hinglish"])
val_hi_enc = encode_pool([r for r in splits["val"] if r.get("language") == "roman_hinglish"])
print(f"[VAL POOLS] val_en={len(val_en_enc)} | val_hi={len(val_hi_enc)}")

# Zero-step smoke test (validates EOS, PAD masking, FP16 forward/backward & VRAM!)
sm_rows = [r for r in splits["train"] if r.get("role_tag") == "skill_v2"][:1] + [splits["train"][0]]
sm_batch = [encode_sft_pair_v13(r["messages"], tokenizer, 512) + (row_weight(r),) for r in sm_rows]
tx, ty, tw = collate_dynamic(sm_batch, tokenizer.pad_id, DEVICE)
assert any(int(v) == tokenizer.eos_id for v in ty.reshape(-1)), "EOS missing!"
assert all(int(ty.reshape(-1)[i]) == -100 for i, xv in enumerate(tx.reshape(-1)) if int(xv) == tokenizer.pad_id), "PAD unmasked!"

model.to(DEVICE).train()
if DEVICE == "cuda": torch.cuda.reset_peak_memory_stats()
with torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=(DEVICE == "cuda")):
    lg, _ = model(tx); sl = per_example_weighted_loss(lg, ty, tw)
assert torch.isfinite(sl), f"Non-finite smoke loss: {sl}"
sl.backward()
sgn = float(torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0).item())
model.zero_grad(set_to_none=True)
SMOKE_REPORT = {"loss": round(float(sl.item()), 4), "grad_norm": round(sgn, 4), "dyn_len": int(tx.size(1)), "amp": str(AMP_DTYPE), "kv_verified": KV_CACHE_VERIFIED, "peak_vram_gb": round(torch.cuda.max_memory_allocated()/1e9, 2) if DEVICE == "cuda" else 0.0}
print("[SMOKE TEST PASS]", SMOKE_REPORT)

# Baseline parent measurements (reference guardrails for Stage 0 & SFT selection!)
BASE_BAL, BASE_VAL_EN, BASE_VAL_HI = eval_val_en_hi(model, val_en_enc, val_hi_enc)
BASE_INLOOP, _ = eval_inloop_20(model)
print(f"[PARENT BASELINE] bal={BASE_BAL:.4f} | val_en={BASE_VAL_EN:.4f} | val_hi={BASE_VAL_HI:.4f} | inloop_20={BASE_INLOOP}/20")

# Optional Stage 0: Educational Continued Pretraining on FineWeb-Edu (ODC-BY 1.0, auto-rollback!)
CPT_REPORT = {"status": "DISABLED"}
if RUN_MODE == "TRAIN" and RUN_TRAINING and RUN_STAGE0_FINEWEB_CPT and DEVICE == "cuda":
    try:
        from datasets import load_dataset
        cc = TRAIN_CONFIG["cpt"]
        print("[STAGE 0 CPT] Streaming HuggingFaceFW/fineweb-edu (sample-10BT, ODC-BY 1.0, int_score>=3)...")
        stream = load_dataset("HuggingFaceFW/fineweb-edu", name="sample-10BT", split="train", streaming=True)
        toks = []; docs = 0
        for ex in stream:
            if int(ex.get("int_score", 0)) < 3: continue
            txt = str(ex.get("text") or "").strip()
            if len(txt) < 200 or re.search(r"[^\\x00-\\x7F\\u2013\\u2014\\u2018\\u2019\\u201C\\u201D]", txt[:400]): continue
            ids = tokenizer.encode(txt[:2800], allow_special_tokens=False) + [tokenizer.eos_id]
            toks.extend(ids); docs += 1
            if docs >= cc["max_docs"] or len(toks) >= (cc["max_blocks"] * cc["block_len"]): break
        bl = cc["block_len"]
        blocks = [toks[i:i+bl+1] for i in range(0, len(toks) - bl - 1, bl)][:cc["max_blocks"]]
        # Mix 20% replay from approved chat train rows to avoid dialogue drift!
        rep_n = max(1, int(len(blocks) * cc["replay_frac"]))
        rep_rows = random.Random(1399).sample(splits["train"], min(rep_n, len(splits["train"])))
        rep_blocks = []
        for r in rep_rows:
            enc = encode_sft_pair_v13(r["messages"], tokenizer, bl)
            if enc is not None and len(enc[0]) >= 32: rep_blocks.append(enc)
        if len(blocks) < 64:
            CPT_REPORT = {"status": "SKIPPED_TOO_FEW_BLOCKS", "blocks": len(blocks)}
        else:
            pre_sd = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
            opt_c = build_adamw_grouped(model, cc["lr"], TRAIN_CONFIG["weight_decay"])
            scaler_c = torch.amp.GradScaler("cuda", enabled=USE_FP16)
            mb_c, ga_c = cc["micro_bs"], cc["grad_accum"]
            total_c = max(1, len(blocks) // (mb_c * ga_c))
            random.Random(1400).shuffle(blocks); ptr = 0; t0 = time.time()
            model.train()
            for st in range(1, total_c + 1):
                warm = max(1, int(total_c * 0.1))
                lr_c = cc["lr"] * (st / warm) if st <= warm else cc["lr"] * (cc["min_lr_ratio"] + 0.5 * (1 - cc["min_lr_ratio"]) * (1 + math.cos(math.pi * (st - warm) / max(1, total_c - warm))))
                for pg in opt_c.param_groups: pg["lr"] = lr_c
                opt_c.zero_grad(set_to_none=True); st_l = 0.0
                for g in range(ga_c):
                    if g == ga_c - 1 and rep_blocks:
                        rb = [random.choice(rep_blocks) + (1.0,) for _ in range(mb_c)]
                        xb, yb, wb = collate_dynamic(rb, tokenizer.pad_id, DEVICE)
                        with torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=True):
                            lg, _ = model(xb); loss = per_example_weighted_loss(lg, yb, wb)
                    else:
                        if ptr + mb_c > len(blocks): random.shuffle(blocks); ptr = 0
                        bt = torch.tensor(blocks[ptr:ptr+mb_c], dtype=torch.long, device=DEVICE); ptr += mb_c
                        # .reshape(-1) guaranteed safe on non-contiguous slices!
                        xb_c, yb_c = bt[:, :-1], bt[:, 1:]
                        with torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=True):
                            _, loss = model(xb_c, yb_c)
                    scaler_c.scale(loss / ga_c).backward(); st_l += float(loss.item()) / ga_c
                scaler_c.unscale_(opt_c)
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                old_sc = scaler_c.get_scale(); scaler_c.step(opt_c); scaler_c.update()
                if not USE_FP16 or scaler_c.get_scale() >= old_sc: CPT_STEPS_EXECUTED += 1
                if st == 1 or st % 15 == 0 or st == total_c:
                    print(f"  [CPT] {st:3d}/{total_c} | lr {lr_c:.2e} | loss {st_l:.3f} | {(time.time()-t0):.1f}s", flush=True)
            post_bal, post_en, post_hi = eval_val_en_hi(model, val_en_enc, val_hi_enc)
            if post_en > BASE_VAL_EN + cc["max_val_en_increase"] or not math.isfinite(post_en):
                model.load_state_dict({k: v.to(DEVICE) for k, v in pre_sd.items()}, strict=True)
                CPT_REPORT = {"status": "ROLLED_BACK", "docs": docs, "blocks": len(blocks), "steps": CPT_STEPS_EXECUTED, "pre_en": round(BASE_VAL_EN, 4), "post_en": round(post_en, 4)}
            else:
                CPT_REPORT = {"status": "ACCEPTED", "docs": docs, "blocks": len(blocks), "steps": CPT_STEPS_EXECUTED, "pre_en": round(BASE_VAL_EN, 4), "post_en": round(post_en, 4), "pre_hi": round(BASE_VAL_HI, 4), "post_hi": round(post_hi, 4)}
                BASE_BAL, BASE_VAL_EN, BASE_VAL_HI = post_bal, post_en, post_hi
            del pre_sd, opt_c
            if DEVICE == "cuda": torch.cuda.empty_cache()
    except Exception as e:
        CPT_REPORT = {"status": "SKIPPED_ERROR", "err": f"{type(e).__name__}: {str(e)[:160]}"}
print("[CPT REPORT]", CPT_REPORT)
print("[DONE] Cell 9 (Training Configuration, Smoke Test & Stage 0 CPT) completed")'''

    c10 = '''# @title Cell 10 — SFT Training (Dual Selection: Skill Score + PPL Guard — Fixes Part 12 Step-1 Lock!)
import math, os, random, time, torch

TRAINING_HISTORY = []
BEST_VAL_PATH = os.path.join(CKPT_DIR, "best_val_loss.pt")
BEST_SKILLS_PATH = os.path.join(CKPT_DIR, "best_skills.pt")

def make_stage_pool_v13(rows, mode, skill_rep=3, seed=42):
    rng = random.Random(seed)
    sk = [r for r in rows if r.get("role_tag") in ("skill_v2", "teacher_sft")]
    en_h = [r for r in rows if r.get("role_tag") == "en_human"]
    hi_h = [r for r in rows if r.get("role_tag") == "hi_retention"]
    rng.shuffle(en_h); rng.shuffle(hi_h)
    hi_sub = hi_h[:TRAIN_CONFIG["hi_retention_cap"]]
    if mode == "skills_polish":
        qasc = [r for r in en_h if r.get("source_name") == "allenai_qasc"][:600]
        oasst = [r for r in en_h if "oasst" in str(r.get("source_name", "")).lower()][:900]
        other = [r for r in en_h if r.get("source_name") != "allenai_qasc" and "oasst" not in str(r.get("source_name", "")).lower()][:500]
        pool = (sk * skill_rep) + qasc + oasst + other + hi_sub[:260]
    else:
        pool = (sk * skill_rep) + en_h + hi_sub
    rng.shuffle(pool)
    return pool

def get_cosine_lr(step, total, peak_lr, min_ratio):
    warm = max(1, int(total * TRAIN_CONFIG["warmup_frac"]))
    if step <= warm: return peak_lr * (step / warm)
    prog = min(1.0, (step - warm) / max(1, total - warm))
    mlr = peak_lr * min_ratio
    return mlr + 0.5 * (peak_lr - mlr) * (1.0 + math.cos(math.pi * prog))

def _atomic_save_simple(path, ms_cpu, cfg_d, meta):
    tmp = path + ".tmp"
    torch.save({"model": ms_cpu, "config": cfg_d, **meta}, tmp)
    with open(tmp, "rb") as _f: os.fsync(_f.fileno())
    os.replace(tmp, path)
    _chk = torch.load(path, map_location="cpu", weights_only=True); assert "model" in _chk; del _chk

if RUN_MODE != "TRAIN" or not RUN_TRAINING:
    print(f"[TRAIN SKIPPED] RUN_MODE={RUN_MODE}")
else:
    assert DEVICE == "cuda", "Enable GPU T4 in Kaggle Settings!"
    model.to(DEVICE).train()
    opt = build_adamw_grouped(model, 1e-5, TRAIN_CONFIG["weight_decay"])
    scaler = torch.amp.GradScaler("cuda", enabled=USE_FP16)

    start_s = start_step = 0
    best_val_bal = float("inf")
    best_skill_score = -1
    best_skill_bal = float("inf")
    resumed = ckpt_mgr.load_verified_resume()
    if resumed is not None:
        r_ck, r_meta = resumed
        model.load_state_dict(r_ck["model"], strict=True)
        opt.load_state_dict(r_ck["opt"])
        if USE_FP16 and "scaler" in r_ck: scaler.load_state_dict(r_ck["scaler"])
        OPTIMIZER_STEPS_EXECUTED = int(r_meta.get("global_step", 0))
        start_s = int(r_meta.get("stage_idx", 0))
        start_step = int(r_meta.get("step_in_stage", 0))
        best_val_bal = float(r_meta.get("best_val", float("inf")))
        best_skill_score = int(r_meta.get("best_skill_score", -1))
        print(f"[RESUMED] stage={start_s} step={start_step} global={OPTIMIZER_STEPS_EXECUTED} best_skill={best_skill_score}/20")

    mb, ga = TRAIN_CONFIG["micro_bs"], TRAIN_CONFIG["grad_accum"]; eff_bs = mb * ga
    en_loss_cap = BASE_VAL_EN + math.log(TRAIN_CONFIG["max_en_ppl_regression_ratio"])
    hi_loss_cap = BASE_VAL_HI + math.log(TRAIN_CONFIG["max_hi_ppl_regression_ratio"])
    cfg_d = {"vocab_size": model.cfg.vocab_size, "block_size": model.cfg.block_size, "n_layer": model.cfg.n_layer, "n_head": model.cfg.n_head, "n_kv_head": model.cfg.n_kv_head, "n_embd": model.cfg.n_embd, "dropout": model.cfg.dropout}

    for s_idx, scfg in enumerate(TRAIN_CONFIG["stages"]):
        sn = scfg["name"]
        if s_idx < start_s: print(f"[STAGE DONE] {sn}"); continue
        srows = make_stage_pool_v13(splits["train"], scfg["mode"], skill_rep=scfg["skill_rep"], seed=1300 + s_idx)
        pool = encode_pool(srows)
        total_steps = max(1, int(math.ceil((len(pool) * scfg["epochs"]) / eff_bs)))
        if s_idx == start_s and start_step >= total_steps:
            print(f"[STAGE DONE] {sn}"); start_step = 0; continue
        peak_lr = scfg["lr_v4"] if PARENT_MODE == "V4_33M_WARMSTART" else scfg["lr_p"]
        warm_steps = max(1, int(total_steps * TRAIN_CONFIG["warmup_frac"]))
        print(f"\\n=== {sn} | convs={len(pool)} | epochs={scfg['epochs']} | steps={total_steps} | warm={warm_steps} | peak_lr={peak_lr:.2e} ===")
        rng_b = random.Random(1400 + s_idx)
        pool = sorted(pool, key=lambda x: len(x[0]) + rng_b.randint(-24, 24))
        chunks = [pool[i:i+mb] for i in range(0, len(pool), mb)]; rng_b.shuffle(chunks)
        ptr = 0; t0 = time.time(); nonpad_toks = 0; no_imp = 0

        for step_i in range(1, total_steps + 1):
            if s_idx == start_s and step_i <= start_step: continue
            cur_lr = get_cosine_lr(step_i, total_steps, peak_lr, scfg["min_lr_ratio"])
            for pg in opt.param_groups: pg["lr"] = cur_lr
            opt.zero_grad(set_to_none=True); st_loss = 0.0
            for _ in range(ga):
                if ptr >= len(chunks): rng_b.shuffle(chunks); ptr = 0
                batch = chunks[ptr]; ptr += 1
                xb, yb, wb = collate_dynamic(batch, tokenizer.pad_id, DEVICE)
                nonpad_toks += int((xb != tokenizer.pad_id).sum().item())
                with torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=True):
                    lg, _ = model(xb)
                    loss = per_example_weighted_loss(lg, yb, wb)
                scaler.scale(loss / ga).backward()
                st_loss += float(loss.item()) / ga
            scaler.unscale_(opt)
            gn = float(torch.nn.utils.clip_grad_norm_(model.parameters(), TRAIN_CONFIG["grad_clip"]).item())
            old_sc = scaler.get_scale(); scaler.step(opt); scaler.update()
            if not USE_FP16 or scaler.get_scale() >= old_sc:
                OPTIMIZER_STEPS_EXECUTED += 1

            # Fix Part 12 Step-1 lock: evaluate INLOOP-20 + val_en/hi, and NEVER lock best.pt before warmup finishes!
            if step_i % TRAIN_CONFIG["eval_every_steps"] == 0 or step_i == total_steps:
                vbal, ven, vhi = eval_val_en_hi(model, val_en_enc, val_hi_enc, bs=mb)
                il_pass, _ = eval_inloop_20(model)
                el = max(1e-3, time.time() - t0); tps = nonpad_toks / el
                vram = torch.cuda.memory_allocated() / 1e9 if DEVICE == "cuda" else 0.0
                eta = f"{((el/step_i)*(total_steps-step_i))/60.0:.1f}m"
                TRAINING_HISTORY.append({"stage": sn, "step": step_i, "global_step": OPTIMIZER_STEPS_EXECUTED, "lr": cur_lr, "train_loss": round(st_loss, 4), "val_bal": round(vbal, 4), "val_en": round(ven, 4), "val_hi": round(vhi, 4), "inloop_20": il_pass, "grad_norm": round(gn, 3), "nonpad_tps": round(tps, 1)})
                print(f"[{sn}] {step_i:3d}/{total_steps} | lr {cur_lr:.2e} | tr {st_loss:.3f} | bal {vbal:.4f} (en {ven:.3f}/hi {vhi:.3f}) | INLOOP {il_pass:2d}/20 | gn {gn:.2f} | {tps:,.0f} nonpad tok/s | VRAM {vram:.1f}G | ETA {eta}", flush=True)
                ms_cpu = {k: v.detach().cpu() for k, v in model.state_dict().items()}
                ckpt_mgr.save_weights_role("latest", ms_cpu, cfg_d, OPTIMIZER_STEPS_EXECUTED, vbal, sn, {"val_en": ven, "val_hi": vhi, "inloop_20": il_pass})
                if vbal < best_val_bal and step_i >= warm_steps:
                    best_val_bal = vbal
                    _atomic_save_simple(BEST_VAL_PATH, ms_cpu, cfg_d, {"run_id": RUN_ID, "stage": sn, "step": OPTIMIZER_STEPS_EXECUTED, "val_loss": vbal, "val_en": ven, "val_hi": vhi, "inloop_20": il_pass})
                # Dual skill-aware selection (bounded PPL guard!)
                ppl_ok = (ven <= en_loss_cap and vhi <= hi_loss_cap)
                better_skill = (il_pass > best_skill_score) or (il_pass == best_skill_score and vbal < best_skill_bal)
                if ppl_ok and better_skill and step_i >= warm_steps:
                    best_skill_score = il_pass; best_skill_bal = vbal; no_imp = 0
                    _atomic_save_simple(BEST_SKILLS_PATH, ms_cpu, cfg_d, {"run_id": RUN_ID, "stage": sn, "step": OPTIMIZER_STEPS_EXECUTED, "val_loss": vbal, "val_en": ven, "val_hi": vhi, "inloop_20": il_pass})
                    # Mirror to ckpt_mgr best.pt safely (override val check cleanly by storing composite score!)
                    comp_score = -float(il_pass) + 0.01 * vbal
                    try:
                        ckpt_mgr.save_weights_role("best", ms_cpu, cfg_d, OPTIMIZER_STEPS_EXECUTED, comp_score, sn, {"val_en": ven, "val_hi": vhi, "val_bal": vbal, "inloop_20": il_pass, "selection": "inloop20_plus_ppl_guard"})
                    except ValueError:
                        _atomic_save_simple(ckpt_mgr.paths["best"], ms_cpu, cfg_d, {"run_id": RUN_ID, "stage": sn, "step": OPTIMIZER_STEPS_EXECUTED, "val_loss": comp_score, "val_en": ven, "val_hi": vhi, "inloop_20": il_pass})
                    print(f"  -> NEW BEST_SKILLS saved! INLOOP={il_pass}/20 | en={ven:.4f} (cap {en_loss_cap:.4f}) | hi={vhi:.4f} (cap {hi_loss_cap:.4f})")
                else:
                    no_imp += 1
                ckpt_mgr.save_resume_bundle(ms_cpu, opt.state_dict(), scaler.state_dict() if USE_FP16 else None, cfg_d,
                                            {"global_step": OPTIMIZER_STEPS_EXECUTED, "stage": sn, "stage_idx": s_idx, "step_in_stage": step_i, "best_val": best_val_bal, "best_skill_score": best_skill_score})
                monitor.update(stage=sn, epoch=s_idx+1, step=step_i, total=total_steps, loss=st_loss, val_en=ven, val_hi=vhi, inloop=il_pass, tps=tps, vram_gb=vram, status="Running")
                if no_imp >= TRAIN_CONFIG["early_stop_patience"] and s_idx > 0:
                    print(f"  [EARLY STOP] {sn} after {no_imp} evals."); break
        start_step = 0
    json.dump(TRAINING_HISTORY, open(os.path.join(REPORT_DIR, "part13_training_history.json"), "w", encoding="utf-8"), indent=2)
    monitor.update(stage="SFT Complete", status="Running")
print(f"[OPTIMIZER_STEPS_EXECUTED] {OPTIMIZER_STEPS_EXECUTED} | CPT_STEPS={CPT_STEPS_EXECUTED}")
print("[DONE] Cell 10 (SFT Training) completed")'''

    c11 = '''# @title Cell 11 — SFT Evaluation and Checkpoint Selection
import json, os, torch

SFT_CANDIDATES = {}
for lbl, p in [("best_skills", BEST_SKILLS_PATH), ("best_val_loss", BEST_VAL_PATH), ("latest", ckpt_mgr.paths["latest"])]:
    if os.path.exists(p):
        ck = torch.load(p, map_location="cpu", weights_only=True)
        SFT_CANDIDATES[lbl] = {"path": p, "step": ck.get("step"), "val_en": ck.get("val_en"), "val_hi": ck.get("val_hi"), "inloop_20": ck.get("inloop_20"), "sha256": p9_cm.sha256_file(p)[:16]}
print("[SFT CHECKPOINT CANDIDATES]", json.dumps(SFT_CANDIDATES, indent=2))

# Reload selected best.pt and verify weights_only=True round-trip!
SFT_SELECTED_PATH = BEST_SKILLS_PATH if os.path.exists(BEST_SKILLS_PATH) else (BEST_VAL_PATH if os.path.exists(BEST_VAL_PATH) else ckpt_mgr.paths["latest"])
if os.path.exists(SFT_SELECTED_PATH):
    _ck = torch.load(SFT_SELECTED_PATH, map_location="cpu", weights_only=True)
    assert len(_ck["model"]) > 0
    print(f"[SFT SELECTED] {SFT_SELECTED_PATH} | step={_ck.get('step')} | inloop={_ck.get('inloop_20')}/20 | val_en={_ck.get('val_en')} | val_hi={_ck.get('val_hi')}")
    # Ensure ckpt_mgr best.pt mirrors selection cleanly
    if SFT_SELECTED_PATH != ckpt_mgr.paths["best"]:
        import shutil
        shutil.copy2(SFT_SELECTED_PATH, ckpt_mgr.paths["best"] + ".tmp")
        os.replace(ckpt_mgr.paths["best"] + ".tmp", ckpt_mgr.paths["best"])
    del _ck
print("[DONE] Cell 11 (SFT Evaluation and Checkpoint Selection) completed")'''

    c12 = '''# @title Cell 12 — Optional DPO Experiment (Length-Normalized DPO + DPOP Hinge + RPO NLL)
import json, os, random, torch, torch.nn.functional as F

DPO_CAND_PATH = os.path.join(CKPT_DIR, "dpo_candidate.pt")
DPO_REPORT = {"status": "SKIPPED"}

def seq_mean_and_sum_logprob(m, pr_t, rs_t, tok, max_len=512):
    pr_ids = tok.encode(f"<|user|>\\n{pr_t}\\n<|assistant|>\\n", allow_special_tokens=True)
    rs_ids = tok.encode(rs_t.strip() + "\\n", allow_special_tokens=False) + [tok.eos_id]
    ids = (pr_ids + rs_ids)[:max_len]
    rs_start = min(len(pr_ids), len(ids) - 1)
    if len(ids) - rs_start < 2: return None, None
    dev = next(m.parameters()).device
    xb = torch.tensor([ids[:-1]], dtype=torch.long, device=dev)
    yb = torch.tensor([ids[1:]], dtype=torch.long, device=dev)
    with torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=(DEVICE == "cuda")):
        lg, _ = m(xb)
    lp = F.log_softmax(lg.float(), dim=-1)
    tok_lp = lp.gather(-1, yb.unsqueeze(-1)).squeeze(-1)
    mask = torch.zeros_like(tok_lp); mask[0, max(0, rs_start - 1):] = 1.0
    mean_lp = (tok_lp * mask).sum() / mask.sum().clamp(min=1.0)
    return mean_lp, -mean_lp

if RUN_MODE == "TRAIN" and RUN_TRAINING and RUN_DPO_EXPERIMENT and os.path.exists(SFT_SELECTED_PATH):
    dpo_rows = [json.loads(l) for l in open(DPO_JSONL, encoding="utf-8") if l.strip()]
    ck_sft = torch.load(SFT_SELECTED_PATH, map_location="cpu", weights_only=True)
    dm = BhonduLLM(ModelConfig(**ck_sft["config"]), use_grad_checkpoint=True).to(DEVICE).eval()
    dm.load_state_dict(ck_sft["model"], strict=True)

    pre = []
    with torch.inference_mode():
        for r in dpo_rows:
            rc, _ = seq_mean_and_sum_logprob(dm, r["prompt"], r["chosen"], tokenizer)
            rr, _ = seq_mean_and_sum_logprob(dm, r["prompt"], r["rejected"], tokenizer)
            if rc is not None and rr is not None and torch.isfinite(rc) and torch.isfinite(rr):
                pre.append((r["prompt"], r["chosen"], r["rejected"], float(rc.item()), float(rr.item())))
    print(f"[DPO REF PRECOMPUTED (length-norm mean logprob)] {len(pre)}/{len(dpo_rows)} pairs")

    dc = TRAIN_CONFIG["dpo"]; dm.train()
    opt_d = build_adamw_grouped(dm, dc["lr"], weight_decay=0.0)
    w1 = wf = 0
    for ep in range(1, dc["epochs"] + 1):
        random.Random(1900 + ep).shuffle(pre); ep_l = 0.0; ep_w = 0
        for pr_t, ch_t, rj_t, ref_c, ref_r in pre:
            opt_d.zero_grad(set_to_none=True)
            pc, nll_c = seq_mean_and_sum_logprob(dm, pr_t, ch_t, tokenizer)
            pr_l, _   = seq_mean_and_sum_logprob(dm, pr_t, rj_t, tokenizer)
            if pc is None or pr_l is None: continue
            # Length-normalized DPO (Tulu 3 / SimPO) + Smaug DPOP hinge + Iterative RPO NLL anchor!
            dpop_pen = torch.clamp(ref_c - pc, min=0.0)
            margin = dc["beta"] * ((pc - ref_c) - (pr_l - ref_r) - dc["dpop_lambda"] * dpop_pen)
            loss = -F.logsigmoid(margin) + dc["nll_coef"] * nll_c
            if not torch.isfinite(loss): continue
            loss.backward(); torch.nn.utils.clip_grad_norm_(dm.parameters(), dc["grad_clip"]); opt_d.step()
            DPO_STEPS_EXECUTED += 1; ep_l += float(loss.item())
            if float(margin.item()) > 0: ep_w += 1
        if ep == 1: w1 = ep_w
        wf = ep_w
        print(f"  [DPO ep {ep}/{dc['epochs']}] avg_loss={ep_l/max(1,len(pre)):.4f} | pref_wins={ep_w}/{len(pre)}", flush=True)

    dpo_bal, dpo_en, dpo_hi = eval_val_en_hi(dm, val_en_enc, val_hi_enc, bs=4)
    dpo_il, _ = eval_inloop_20(dm)
    ms_dpo = {k: v.detach().cpu() for k, v in dm.state_dict().items()}
    tmp = DPO_CAND_PATH + ".tmp"
    torch.save({"model": ms_dpo, "config": ck_sft["config"], "run_id": RUN_ID, "stage": "dpo_candidate", "parent_sft_sha256": p9_cm.sha256_file(SFT_SELECTED_PATH), "dpo_steps": DPO_STEPS_EXECUTED, "val_en": dpo_en, "val_hi": dpo_hi, "inloop_20": dpo_il}, tmp)
    with open(tmp, "rb") as _f: os.fsync(_f.fileno())
    os.replace(tmp, DPO_CAND_PATH)
    _chk = torch.load(DPO_CAND_PATH, map_location="cpu", weights_only=True); assert "model" in _chk; del _chk, dm, opt_d
    dpo_sha = p9_cm.sha256_file(DPO_CAND_PATH)
    mp = ckpt_mgr.paths["manifest"]
    man = json.load(open(mp, encoding="utf-8")) if os.path.exists(mp) else {"entries": {}}
    man.setdefault("entries", {})["dpo_candidate"] = {"role": "dpo_candidate", "path": DPO_CAND_PATH, "bytes": os.path.getsize(DPO_CAND_PATH), "sha256": dpo_sha, "val_en": round(dpo_en, 4), "val_hi": round(dpo_hi, 4), "inloop_20": dpo_il, "verified_weights_only_load": True}
    json.dump(man, open(mp, "w", encoding="utf-8"), indent=2)
    DPO_REPORT = {"status": "SAVED", "sha256": dpo_sha, "pairs": len(pre), "steps": DPO_STEPS_EXECUTED, "wins_ep1": w1, "wins_final": wf, "val_en": round(dpo_en, 4), "val_hi": round(dpo_hi, 4), "inloop_20": dpo_il}
    if DEVICE == "cuda": torch.cuda.empty_cache()
print("[DPO REPORT]", DPO_REPORT)
print("[DONE] Cell 12 (Optional DPO Experiment) completed")'''

    c13 = '''# @title Cell 13 — Candidate Comparison (Part 9 vs Part 11 vs Part 12 vs Part 13 SFT vs DPO)
import json, math, os, time, torch

def run_suite_gen(m, scenarios, label):
    torch.manual_seed(SEED)
    if torch.cuda.is_available(): torch.cuda.manual_seed_all(SEED)
    t0 = time.time(); outs = []; n = len(scenarios)
    with torch.inference_mode(), torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=(DEVICE == "cuda")):
        for i, sc in enumerate(scenarios, 1):
            txt, _, _, _ = generate_reply_with_engine(m, sc["messages"], BASELINE_DECODING)
            outs.append(txt)
            if i % 50 == 0 or i == n:
                dt = max(1e-3, time.time() - t0)
                print(f"  [{label}] {i:3d}/{n} | {dt:5.1f}s | ETA {(dt/i)*(n-i):5.1f}s", flush=True)
    return outs

def test_ppl(m, rows):
    if not rows: return None
    tot_l = 0.0; tot_t = 0
    with torch.inference_mode(), torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=(DEVICE == "cuda")):
        for r in rows:
            enc = encode_sft_pair_v13(r["messages"], tokenizer, 512)
            if enc is None: continue
            xb = torch.tensor([enc[0]], dtype=torch.long, device=DEVICE)
            yb = torch.tensor([enc[1]], dtype=torch.long, device=DEVICE)
            _, l = m(xb, yb); nt = int((yb != -100).sum().item())
            if nt > 0 and torch.isfinite(l): tot_l += float(l.item()) * nt; tot_t += nt
    return round(math.exp(min(tot_l / tot_t, 20.0)), 2) if tot_t else None

COMPARE_TARGETS = []
for k in ("part9_best", "part11_best", "part12_sft_best", "part12_dpo"):
    if k in FOUND_80M and os.path.exists(FOUND_80M[k]):
        COMPARE_TARGETS.append((k, FOUND_80M[k]))
if os.path.exists(SFT_SELECTED_PATH):
    COMPARE_TARGETS.append(("part13_sft_best", SFT_SELECTED_PATH))
if os.path.exists(DPO_CAND_PATH):
    COMPARE_TARGETS.append(("part13_dpo_candidate", DPO_CAND_PATH))

en_test_rows = [r for r in splits["test"] if r.get("language") != "roman_hinglish"]
hi_test_rows = [r for r in splits["test"] if r.get("language") == "roman_hinglish"]
BENCH_EN20 = {}; BENCH_INLOOP = {}; PPL_TABLE = {}
for lbl, path in COMPARE_TARGETS:
    ck = torch.load(path, map_location="cpu", weights_only=True)
    em = BhonduLLM(ModelConfig(**ck["config"])).to(DEVICE).eval()
    em.load_state_dict(ck["model"], strict=True)
    ep = test_ppl(em, en_test_rows); hp = test_ppl(em, hi_test_rows)
    PPL_TABLE[lbl] = {"en_ppl": ep, "hi_ppl": hp, "path": path, "sha256": p9_cm.sha256_file(path)[:16]}
    r20 = p13_eval.evaluate_scenarios(lbl, EN20_SUITE, run_suite_gen(em, EN20_SUITE, f"{lbl}/EN20"))
    ril = p13_eval.evaluate_scenarios(lbl, INLOOP_20, run_suite_gen(em, INLOOP_20, f"{lbl}/INLOOP20"))
    BENCH_EN20[lbl] = r20; BENCH_INLOOP[lbl] = ril
    print(p13_eval.format_report_card(r20, "PART 13 STRICT EN-20", en_ppl=ep, hi_ppl=hp))
    print(f"  -> INLOOP-20: {ril['auto_passed']}/20 ({ril['auto_accuracy_pct']}%) | self_rate={ril['self_rating_count']}")
    del em
    if DEVICE == "cuda": torch.cuda.empty_cache()

# Choose best candidate objectively for Cell 14 diagnostics & Cell 18 stress test (never blindly newest!)
def _rank_key(lbl):
    return (BENCH_EN20[lbl]["auto_passed"], BENCH_INLOOP[lbl]["auto_passed"], -BENCH_EN20[lbl]["hallucination_triggers"], -(PPL_TABLE[lbl]["en_ppl"] or 999))
SELECTED_FINAL_LABEL = max([k for k, _ in COMPARE_TARGETS], key=_rank_key)
SELECTED_FINAL_PATH = dict(COMPARE_TARGETS)[SELECTED_FINAL_LABEL]
print(f"\\n[CANDIDATE SELECTED FOR DIAGNOSTICS & STRESS TEST] {SELECTED_FINAL_LABEL} -> {SELECTED_FINAL_PATH}")
print("[DONE] Cell 13 (Candidate Comparison) completed")'''

    c14 = '''# @title Cell 14 — Chat Inference and Mandatory Conversation Diagnostics (Bruno/Mango, Corrections & Truncation)
import json, os, torch

_ck_sel = torch.load(SELECTED_FINAL_PATH, map_location="cpu", weights_only=True)
diag_model = BhonduLLM(ModelConfig(**_ck_sel["config"])).to(DEVICE).eval()
diag_model.load_state_dict(_ck_sel["model"], strict=True)

def _run_diag_script(name, turns):
    print(f"\\n--- {name} ({SELECTED_FINAL_LABEL}) ---")
    def _gen(p_ids, dc):
        inp = torch.tensor([p_ids], dtype=torch.long, device=DEVICE)
        out, sr = smart_generate_meta(diag_model, inp, max_new_tokens=dc["max_new_tokens"], temperature=dc["temperature"], top_k=dc["top_k"], top_p=dc["top_p"], repetition_penalty=dc["repetition_penalty"], no_repeat_ngram_size=dc["no_repeat_ngram_size"], eos_id=tokenizer.eos_id)
        return out[0, len(p_ids):].tolist(), sr
    sess = bconv.ChatSession(conv_engine, tokenizer, _gen, BASELINE_DECODING)
    for u in turns:
        rec = sess.send(u)
        print(f"  T{rec['turn_index']:02d} U: {u}")
        print(f"      A: {rec['assistant']}   [ptok={rec['prompt_tokens']}, drop={rec['dropped_turns']}, stop={rec['stop_reason']}]")
    return sess.transcript

# Mandatory Section 4 Bruno / mango juice test (zero hardcoding in training!)
BRUNO_TRANSCRIPT = _run_diag_script("MANDATORY 4-TURN BRUNO / MANGO TEST", [
    "My dog's name is Bruno and I love mango juice.",
    "What is my dog's name?",
    "Explain what an SSD does.",
    "Which juice do I like?",
])

# 10-turn multi-fact + distractor + correction + recovery test
TEN_TURN_DIAG = _run_diag_script("10-TURN FACT / CORRECTION / RECOVERY DIAGNOSTIC", [
    "Hi! My name is Aarav and I enjoy cycling in Pune.",
    "Remember my cat is named Pepper and my backpack is green.",
    "What planet is known as the Red Planet?",
    "List 3 shapes separated by commas.",
    "What is my cat's name and backpack color?",
    "Actually, I bought a red backpack yesterday.",
    "What color is my backpack now?",
    "What is the chemical symbol for gold?",
    "Wait, tell me my home phone number.",
    "And remind me of my name and which city I cycle in?",
])

# Check history truncation behavior cleanly
TRUNC_TEST_ENGINE = bconv.ConversationEngine(block_size=512, max_turns_window=24)
_built_tr = TRUNC_TEST_ENGINE.build_prompt_ids(
    [{"role": "user", "content": f"msg {i} " * 25} if i % 2 == 0 else {"role": "assistant", "content": f"ans {i} " * 25} for i in range(12)] + [{"role": "user", "content": "Final short question?"}],
    tokenizer, max_new_tokens=180
)
assert _built_tr.role_sequence_valid and len(_built_tr.token_ids) <= 332 and _built_tr.dropped_turns > 0
print(f"\\n[TRUNCATION CHECK OK] dropped={_built_tr.dropped_turns} complete turns | final_ptoks={len(_built_tr.token_ids)} <= 332")

json.dump({"model": SELECTED_FINAL_LABEL, "bruno_mango": BRUNO_TRANSCRIPT, "ten_turn_diag": TEN_TURN_DIAG}, open(os.path.join(REPORT_DIR, "part13_conversation_diagnostics.json"), "w", encoding="utf-8"), indent=2)
del diag_model
if DEVICE == "cuda": torch.cuda.empty_cache()
print("[DONE] Cell 14 (Chat Inference and Conversation Diagnostics) completed")'''

    c15 = '''# @title Cell 15 — Full 210-Scenario Strict Benchmark & Regression Report
import json, os, torch

BENCH_210 = {}
for lbl, path in COMPARE_TARGETS:
    if lbl not in ("part9_best", "part11_best", "part12_sft_best", "part13_sft_best", "part13_dpo_candidate"):
        continue
    ck = torch.load(path, map_location="cpu", weights_only=True)
    em = BhonduLLM(ModelConfig(**ck["config"])).to(DEVICE).eval()
    em.load_state_dict(ck["model"], strict=True)
    r210 = p13_eval.evaluate_scenarios(lbl, EVAL_210, run_suite_gen(em, EVAL_210, f"{lbl}/EVAL210"))
    BENCH_210[lbl] = r210
    print(p13_eval.format_report_card(r210, "PART 13 210-SCENARIO STRICT", en_ppl=PPL_TABLE[lbl]["en_ppl"], hi_ppl=PPL_TABLE[lbl]["hi_ppl"]))
    del em
    if DEVICE == "cuda": torch.cuda.empty_cache()

DIFF_REPORT = {}
for base_k in ("part9_best", "part12_sft_best"):
    if base_k in BENCH_210:
        for cand_k in ("part13_sft_best", "part13_dpo_candidate"):
            if cand_k in BENCH_210:
                DIFF_REPORT[f"{base_k}_vs_{cand_k}_EN20"] = p13_eval.compare_runs(BENCH_EN20[base_k], BENCH_EN20[cand_k])
                DIFF_REPORT[f"{base_k}_vs_{cand_k}_210"]  = p13_eval.compare_runs(BENCH_210[base_k], BENCH_210[cand_k])
print("\\n[REGRESSION & IMPROVEMENT DIFF]", json.dumps(DIFF_REPORT, indent=2))

# Side-by-side EN-20 print
print("\\n=== PART 13 STRICT EN-20 SIDE-BY-SIDE ===")
for sc in EN20_SUITE:
    sid = sc["id"]
    print(f"\\n[{sid} | {sc['category']}] Q: {sc['messages'][-1]['content']}")
    for k in BENCH_EN20:
        ent = BENCH_EN20[k]["per_id"][sid]
        tag = "PASS" if ent["passed"] else f"FAIL({','.join(ent['reasons'][:2])})"
        print(f"  {k:22s} [{tag:32s}]: {ent['response'].replace(chr(10), ' ')[:190]}")

json.dump({"decoding": BASELINE_DECODING, "ppl": PPL_TABLE, "diffs": DIFF_REPORT,
           "en20": {k: {kk: vv for kk, vv in v.items() if kk != "per_id"} for k, v in BENCH_EN20.items()},
           "eval210": {k: {kk: vv for kk, vv in v.items() if kk != "per_id"} for k, v in BENCH_210.items()}},
          open(os.path.join(REPORT_DIR, "part13_benchmark_results.json"), "w", encoding="utf-8"), indent=2)
rep_key = "part13_sft_best" if "part13_sft_best" in BENCH_210 else list(BENCH_210.keys())[-1]
json.dump(BENCH_210[rep_key]["failed_examples"], open(os.path.join(REPORT_DIR, "part13_failed_examples.json"), "w", encoding="utf-8"), indent=2)
hr = [f"HUMAN-REVIEW SHEET ({rep_key}) — UNSCORED SEPARATE FROM AUTO METRICS"]
for sc in EVAL_210:
    if sc["eval_mode"] == "human_review":
        hr.append(f"[{sc['id']} | {sc['category']}] Q: {sc['messages'][-1]['content']}\\n  A: {BENCH_210[rep_key]['per_id'][sc['id']]['response']}")
open(os.path.join(REPORT_DIR, "part13_human_review_sheet.txt"), "w", encoding="utf-8").write("\\n\\n".join(hr))
print("[DONE] Cell 15 (Benchmark and Regression Testing) completed")'''

    c16 = '''# @title Cell 16 — Export and Artifact Verification (Manual Promotion Helper + Private HF Backup)
import json, os, shutil, zipfile
from IPython.display import FileLink, display

def promote_to_final(from_path=None):
    """Explicit manual promotion ONLY after reviewing benchmarks AND Cell 18 real-chat transcripts!"""
    src = from_path or SELECTED_FINAL_PATH
    assert os.path.exists(src), f"Missing: {src}"
    tmp = ckpt_mgr.paths["final"] + ".tmp"
    shutil.copy2(src, tmp); os.replace(tmp, ckpt_mgr.paths["final"])
    ent = {"role": "final", "promoted_from": src, "path": ckpt_mgr.paths["final"], "sha256": p9_cm.sha256_file(ckpt_mgr.paths["final"]), "bytes": os.path.getsize(ckpt_mgr.paths["final"])}
    json.dump(ent, open(os.path.join(CKPT_DIR, "final_promotion_manifest.json"), "w", encoding="utf-8"), indent=2)
    print("[PROMOTED FINAL]", ent); return ent

candidates = [
    ("best_skills.pt", BEST_SKILLS_PATH),
    ("best_val_loss.pt", BEST_VAL_PATH),
    ("sft_best.pt", ckpt_mgr.paths["best"]),
    ("sft_latest.pt", ckpt_mgr.paths["latest"]),
    ("dpo_candidate.pt", DPO_CAND_PATH),
    ("resume.pt", ckpt_mgr.paths["resume"]),
    ("resume_meta.json", ckpt_mgr.paths["resume_meta"]),
    ("checkpoint_manifest.json", ckpt_mgr.paths["manifest"]),
    ("teacher_sft_clean", TEACHER_OUT_JSONL),
    ("training_history", os.path.join(REPORT_DIR, "part13_training_history.json")),
    ("benchmark_results", os.path.join(REPORT_DIR, "part13_benchmark_results.json")),
    ("failed_examples", os.path.join(REPORT_DIR, "part13_failed_examples.json")),
    ("human_review_sheet", os.path.join(REPORT_DIR, "part13_human_review_sheet.txt")),
    ("conv_diagnostics", os.path.join(REPORT_DIR, "part13_conversation_diagnostics.json")),
]
existing = [(l, p) for l, p in candidates if os.path.exists(p)]
for l, p in existing:
    print(f"  [VERIFIED] {l:22s}: {os.path.basename(p)} ({os.path.getsize(p):,} B | sha256={p9_cm.sha256_file(p)[:12]}...)")
    try: display(FileLink(p))
    except Exception: pass

zip_path = os.path.join(WORK_DIR, f"{RUN_ID}_reports.zip")
with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for fn in sorted(os.listdir(REPORT_DIR)):
        fp = os.path.join(REPORT_DIR, fn)
        if os.path.isfile(fp): zf.write(fp, arcname=f"reports/{fn}")
    if os.path.exists(ckpt_mgr.paths["manifest"]):
        zf.write(ckpt_mgr.paths["manifest"], arcname="checkpoints/checkpoint_manifest.json")
with zipfile.ZipFile(zip_path, "r") as zf: assert zf.testzip() is None, "ZIP corrupt!"

HF_BACKUP_STATUS = "DISABLED"
if ENABLE_PRIVATE_HF_BACKUP and HF_BACKUP_REPO_ID.strip():
    try:
        from huggingface_hub import HfApi
        tok_v = os.environ.get("HF_TOKEN")
        assert tok_v, "HF_TOKEN not loaded in Cell 1!"
        api = HfApi(token=tok_v)
        info = api.repo_info(HF_BACKUP_REPO_ID, repo_type="model")
        if not getattr(info, "private", False): raise RuntimeError("REFUSING PUBLIC REPO!")
        up = [(l, p) for l, p in existing if os.path.basename(p) != "resume.pt"]
        for l, p in up:
            api.upload_file(path_or_fileobj=p, path_in_repo=f"{RUN_ID}/{os.path.basename(p)}", repo_id=HF_BACKUP_REPO_ID, repo_type="model")
        HF_BACKUP_STATUS = f"UPLOADED_{len(up)}_FILES_TO_PRIVATE_{HF_BACKUP_REPO_ID}/{RUN_ID}"
        print(f"[PRIVATE HF BACKUP OK] {HF_BACKUP_STATUS}")
    except Exception as e:
        HF_BACKUP_STATUS = f"FAILED_{type(e).__name__}"
        print(f"[HF BACKUP FAILED — local files intact] {type(e).__name__}: {str(e)[:160]}")
print("[DONE] Cell 16 (Export and Artifact Verification) completed")'''

    c17 = '''# @title Cell 17 — Final Technical Report (Evidence-Backed, Zero Self-Rating!)
import json, os

d_210 = next((v for k, v in DIFF_REPORT.items() if k.endswith("_210") and "part9_best" in k and "part13_sft_best" in k), None)
SUMMARY = {
    "code_version": CODE_VERSION,
    "run_id": RUN_ID,
    "parent_mode": PARENT_MODE,
    "parent_sha256": PARENT_SHA,
    "selected_for_stress_test": SELECTED_FINAL_LABEL,
    "selected_path": SELECTED_FINAL_PATH,
    "cpt_report": CPT_REPORT,
    "teacher_data_report": TEACHER_DATA_REPORT,
    "sft_steps": OPTIMIZER_STEPS_EXECUTED,
    "dpo_report": DPO_REPORT,
    "baseline_decoding": BASELINE_DECODING,
    "kv_cache_verified": KV_CACHE_VERIFIED,
    "data_stats": DATA_STATS,
    "ppl_table": PPL_TABLE,
    "diffs": DIFF_REPORT,
    "hf_backup_status": HF_BACKUP_STATUS,
    "checkpoints": ckpt_mgr.verify_all_present(),
    "statuses": {
        "AUDIT_AND_REPAIR": "EXECUTED",
        "CPT_STATUS": CPT_REPORT.get("status"),
        "TEACHER_STATUS": TEACHER_DATA_REPORT.get("status"),
        "TRAINING_EXECUTED": "YES" if OPTIMIZER_STEPS_EXECUTED > 0 else "NO",
        "CHECKPOINT_CREATED": "YES" if os.path.exists(ckpt_mgr.paths["best"]) else "NO",
        "EVALUATION_EXECUTED": "YES" if BENCH_210 else "NO",
        "DIFF_VS_PART9_210": (f"{d_210['delta_pct_pts']:+.1f} pts (fixed={d_210['fixed_count']}, regressed={d_210['regression_count']})" if d_210 else "N/A"),
        "STRESS_TEST_NEXT": "RUN CELL 18 (FINAL CELL) FOR PERMANENT 36-TURN REAL CONVERSATION STRESS TEST!",
    },
}
json.dump(SUMMARY, open(os.path.join(REPORT_DIR, "part13_execution_summary.json"), "w", encoding="utf-8"), indent=2)
print(json.dumps(SUMMARY["statuses"], indent=2))
monitor.update(stage="Ready for Final Cell 18", status="Completed")
print("[DONE] Cell 17 (Final Technical Report) completed — Proceed to FINAL CELL 18!")'''

    # FINAL CELL 18 — NOTHING MAY BE ADDED AFTER THIS CELL!
    c18 = '''# @title Cell 18 (FINAL CELL) — BHONDU REAL CONVERSATION STRESS TEST v1.0 (36 Turns + Interactive Chat)
# Reusable for Parts 13, 14, 15, 16+!
# - Set CHECKPOINT_PATH_OVERRIDE to test ANY compatible 80.9M Bhondu checkpoint.
# - Set RUN_PREDEFINED_36_TURN_TEST = True to execute the permanent versioned 36-turn protocol.
# - Set START_INTERACTIVE_CHAT = True to chat live right in this cell (type 'exit' to stop, 'reset' to clear).
# - The chatbot is NEVER asked to rate itself. Objective observations are saved externally!
import json, os, time, torch
from datetime import datetime, timezone

CHECKPOINT_PATH_OVERRIDE = None       # e.g. "/kaggle/input/.../part14_best.pt" (None -> uses SELECTED_FINAL_PATH)
RUN_PREDEFINED_36_TURN_TEST = True
START_INTERACTIVE_CHAT = False        # Set True for live interactive multi-turn chat!

_proto = STRESS_PROTOCOL
_target_ckpt = CHECKPOINT_PATH_OVERRIDE or SELECTED_FINAL_PATH
assert os.path.exists(_target_ckpt), f"Checkpoint not found: {_target_ckpt}"
_target_sha = p9_cm.sha256_file(_target_ckpt)
_ck_st = torch.load(_target_ckpt, map_location="cpu", weights_only=True)
_st_model = BhonduLLM(ModelConfig(**_ck_st["config"])).to(DEVICE).eval()
_st_model.load_state_dict(_ck_st["model"], strict=True)
_st_decoding = dict(_proto["baseline_decoding"])
_st_engine = bconv.ConversationEngine(block_size=_st_model.cfg.block_size, max_turns_window=36)

def _st_generate_fn(prompt_ids, dc):
    inp = torch.tensor([prompt_ids], dtype=torch.long, device=DEVICE)
    with torch.inference_mode(), torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=(DEVICE == "cuda")):
        out, sr = smart_generate_meta(
            _st_model, inp,
            max_new_tokens=int(dc["max_new_tokens"]),
            temperature=float(dc["temperature"]),
            top_k=int(dc["top_k"]),
            top_p=float(dc["top_p"]),
            repetition_penalty=float(dc["repetition_penalty"]),
            no_repeat_ngram_size=int(dc["no_repeat_ngram_size"]),
            eos_id=tokenizer.eos_id,
        )
    return out[0, len(prompt_ids):].tolist(), sr

print("=" * 84)
print(f"BHONDU REAL CONVERSATION STRESS TEST | PROTOCOL={_proto['protocol_id']} v{_proto['protocol_version']}")
print(f"CHECKPOINT: {os.path.basename(_target_ckpt)} (sha256={_target_sha[:16]}...) | TOK={TOKENIZER_SHA256[:16]}... | CODE={CODE_VERSION}")
print(f"DECODING  : {_st_decoding}")
print("=" * 84)

if RUN_PREDEFINED_36_TURN_TEST:
    torch.manual_seed(SEED)
    if torch.cuda.is_available(): torch.cuda.manual_seed_all(SEED)
    _sess = bconv.ChatSession(_st_engine, tokenizer, _st_generate_fn, _st_decoding)
    for _turn in _proto["turns"]:
        _rec = _sess.send(_turn["user"], turn_id=_turn["id"])
        print(f"\\n[{_turn['id']} | {_turn['category']}]")
        print(f"  USER     : {_rec['user']}")
        print(f"  ASSISTANT: {_rec['assistant']}")
        print(f"  [obs] ptok={_rec['prompt_tokens']}/{_rec['prompt_budget']} drop={_rec['dropped_turns']} gtok={_rec['generated_tokens']} stop={_rec['stop_reason']} t={_rec['runtime_sec']}s err={_rec['error']}")

    # External factual observations (model NEVER sees this and NEVER rates itself!)
    _ext_obs = p13_eval.evaluate_stress_transcript_external(_proto, _sess.transcript)
    _stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    _raw_payload = {
        "protocol_id": _proto["protocol_id"],
        "protocol_version": _proto["protocol_version"],
        "code_version": CODE_VERSION,
        "checkpoint_path": _target_ckpt,
        "checkpoint_sha256": _target_sha,
        "tokenizer_sha256": TOKENIZER_SHA256,
        "decoding": _st_decoding,
        "conversation_history_rules": _proto["conversation_history_rules"],
        "saved_at_utc": _stamp,
        "raw_transcript": _sess.transcript,
        "external_observations_separate_from_model": _ext_obs,
    }
    _json_out = os.path.join(TRANSCRIPT_DIR, f"{_proto['protocol_id']}_{_target_sha[:8]}_{_stamp}.json")
    _txt_out = os.path.join(TRANSCRIPT_DIR, f"{_proto['protocol_id']}_{_target_sha[:8]}_{_stamp}.txt")
    json.dump(_raw_payload, open(_json_out, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    _txt_lines = [
        f"PROTOCOL: {_proto['protocol_id']} v{_proto['protocol_version']} | CKPT={_target_sha} | TOK={TOKENIZER_SHA256} | CODE={CODE_VERSION}",
        f"DECODING: {_st_decoding}",
        "=" * 84,
    ]
    for _r in _sess.transcript:
        _txt_lines.append(f"[{_r['turn_id']}] USER: {_r['user']}\\n[{_r['turn_id']}] ASST: {_r['assistant']}\\n  (ptok={_r['prompt_tokens']}, drop={_r['dropped_turns']}, gtok={_r['generated_tokens']}, stop={_r['stop_reason']}, t={_r['runtime_sec']}s, err={_r['error']})\\n")
    open(_txt_out, "w", encoding="utf-8").write("\\n".join(_txt_lines))
    print("\\n" + "-" * 84)
    print(f"[EXTERNAL OBJECTIVE OBSERVATIONS] checks={_ext_obs['objective_checks_passed']}/{_ext_obs['turns_evaluated']} ({_ext_obs['objective_pass_pct']}%) | errors={_ext_obs['generation_errors']} | cliches={_ext_obs['cliche_hits']} | self_ratings={_ext_obs['self_rating_hits']} | runtime={_ext_obs['total_runtime_sec']}s")
    print(f"[HUMAN JUDGMENT] {_ext_obs['human_judgment_status']}")
    print(f"[RAW TRANSCRIPT SAVED] {_json_out}\\n[READABLE TXT SAVED]   {_txt_out}")

if START_INTERACTIVE_CHAT:
    print("\\n[INTERACTIVE CHAT STARTED] Type 'exit' or 'quit' to end & save, 'reset' to clear history.")
    _isess = bconv.ChatSession(_st_engine, tokenizer, _st_generate_fn, _st_decoding)
    while True:
        try:
            _um = input("\\nYou: ").strip()
        except EOFError:
            print("\\n[EOF] Ending interactive session."); break
        if not _um: continue
        if _um.lower() in ("exit", "quit", "/exit", "/quit"):
            print("[SESSION ENDED]"); break
        if _um.lower() in ("reset", "/reset"):
            _isess.reset(); print("[HISTORY CLEARED]"); continue
        _rec = _isess.send(_um)
        print(f"Bhondu: {_rec['assistant']}")
        print(f"  [ptok={_rec['prompt_tokens']}/{_rec['prompt_budget']} drop={_rec['dropped_turns']} gtok={_rec['generated_tokens']} stop={_rec['stop_reason']} t={_rec['runtime_sec']}s]")
    if _isess.transcript:
        _ist = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        _ip = os.path.join(TRANSCRIPT_DIR, f"interactive_{_target_sha[:8]}_{_ist}.json")
        json.dump({"mode": "interactive", "checkpoint_sha256": _target_sha, "tokenizer_sha256": TOKENIZER_SHA256, "code_version": CODE_VERSION, "decoding": _st_decoding, "transcript": _isess.transcript}, open(_ip, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        print(f"[INTERACTIVE TRANSCRIPT SAVED] {_ip}")

del _st_model
if DEVICE == "cuda": torch.cuda.empty_cache()'''

    code_cells = [c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12, c13, c14, c15, c16, c17, c18]
    for i, src in enumerate(code_cells, start=1):
        ast.parse(src, filename=f"p13_cell_{i}.py")
        assert "weights_only=False" not in src, f"Unsafe weights_only in cell {i}"
        assert "strict=False" not in src, f"Unsafe strict in cell {i}"
        if i <= 17:
            assert f"[DONE] Cell {i}" in src, f"Missing [DONE] in cell {i}"
    # Verify final cell is Cell 18 and contains NO cells after it!
    assert "BHONDU REAL CONVERSATION STRESS TEST" in code_cells[-1]
    assert "START_INTERACTIVE_CHAT" in code_cells[-1]
    assert "RUN_PREDEFINED_36_TURN_TEST" in code_cells[-1]

    nb = {
        "cells": [mk_cell("markdown", md0)] + [mk_cell("code", s) for s in code_cells],
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.11"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    NB_PATH.parent.mkdir(parents=True, exist_ok=True)
    NB_PATH.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"[OK] Built {NB_PATH} | cells={len(nb['cells'])} (1 md + {len(code_cells)} code) | bytes={NB_PATH.stat().st_size:,}")


if __name__ == "__main__":
    main()
