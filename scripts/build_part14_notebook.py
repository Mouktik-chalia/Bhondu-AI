"""Generate standalone Bhondu AI V1 Part 14 Kaggle notebook:
  notebooks/bhondu_v1_part14_kaggle.ipynb

Exact structure (1 markdown header + 14 code cells, ending cleanly on FINAL Cell 14!):
  MD 0  : Mission, verified Part 13 findings, transparency rule & required Kaggle inputs
  Cell 1: Environment, GPU/FP16 probe & strict provenance flags (RUN_MODE='TRAIN', RUN_TRAINING=True)
  Cell 2: Monitor & embedded modules/suites/KB/manifests (zero extra uploads needed!)
  Cell 3: Baseline manifest, rights summary & immutable parent/checkpoint discovery
  Cell 4: ByteBPETokenizer (6 round-trip checks + injection guard) & 80.9M BhonduLLM + KV-cache check
  Cell 5: MANDATORY Baseline Reproduction & Ablation on 36-turn v1 (raw_baseline vs memory vs memory_rag)
  Cell 6: Strict rights-gated dataset prep (multi-turn upsample, spam filter, per-row drop log, exact+Jaccard leakage)
  Cell 7: SFT encoding, 6-case deterministic masking tests, dynamic padding & zero-step smoke test
  Cell 8: Optional controlled CPT ablation (DEFAULT OFF; fixes replay_frac + strict both-lang rollback)
  Cell 9: Controlled Approved-Only SFT (clean part9_best default, gentle LR, dual val_en/val_hi + INLOOP-20)
  Cell 10: Optional gated DPO (DEFAULT OFF; cites Part 13 regression honestly)
  Cell 11: Fair longitudinal benchmark comparison (unambiguous metrics; raw vs memory vs memory_rag separate!)
  Cell 12: Pre-declared candidate selection & critical release-gate report + manual promote_to_final()
  Cell 13: Export, SHA-256 verification, ZIP integrity & private HF backup
  Cell 14 (FINAL CELL — NOTHING AFTER IT!): Real 36-turn v1 & v2 varied Stress Test + Interactive Chat
"""

from __future__ import annotations

import ast
import json
from pathlib import Path

ROOT = Path(r"C:\Users\Mouktik\Desktop\LLM\bhondu-ai")
NB_PATH = ROOT / "notebooks" / "bhondu_v1_part14_kaggle.ipynb"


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
    w_mig_src = read_text("scripts/part9_weight_migration.py")
    ckpt_src = read_text("scripts/part9_checkpoint_manager.py")
    mem_src = read_text("scripts/bhondu_memory_v14.py")
    rag_src = read_text("scripts/bhondu_local_rag_v14.py")
    p14e_src = read_text("scripts/part14_evaluation.py")
    t14_src = read_text("scripts/part14_teacher_verify.py")

    en20_src = read_text("data/part13/part13_en20_baseline.json")
    inloop_src = read_text("data/part13/part13_inloop_probes_20.json")
    eval210_src = read_text("data/part12/part12_eval_suite.json")
    stress_v1_src = read_text("data/part13/bhondu_real_chat_stress_test_v1.json")
    stress_v2_src = read_text("data/part14/part14_stress_test_v2_varied.json")
    stress_v3_src = read_text("data/part14/part14_stress_test_v3_unseen.json")
    diag110_src = read_text("data/part14/part14_diagnostic_suite.json")
    kb_src = read_text("data/part14/part14_local_knowledge_kb.jsonl")
    ckpt_man_src = read_text("data/part14/part14_checkpoint_manifest_baseline.json")
    ds_man_src = read_text("data/part14/part14_dataset_manifest.json")

    md0 = """# Bhondu AI — V1 Part 14.3 (Strict Approval Gates: No Unverified RAG Serving, Independent Ground-Truth Teacher Check & Safe Defaults)

**Default Mode:** `RUN_MODE = "TRAIN"`, `RUN_TRAINING = True` — trains Bhondu's own **80,898,560-param `BhonduLLM`** + SHA-256-verified `tokenizer_8k.json` strictly on **approved human-origin datasets** (`oasst2+1`, `aya eng`, fixed `allenai/qasc` with `answerKey` + all 8 `choices`, `commonsense_qa`, and ALL `583` `local_phase42_approved_hinglish` rows).
- **Offline Teacher (`Qwen/Qwen2.5-7B-Instruct`, Apache-2.0, 4-bit NF4, OFFLINE DATA ONLY):** Default **`RUN_OFFLINE_TEACHER_DATA_GEN = False`** (explicit opt-in!). When enabled, uses `verify_against_ground_truth()` (contradiction-aware exact symbols, capitals, exact numbers, exact JSON dict, allowlist comma topics, exact boolean/single-word — NEVER mislabels format checks as `fact_checked`!) and still tags rows `pending_human_spot_check`.
- **RAG Knowledge Base Strict Approval Filter:** Default **`ALLOW_EXPERIMENTAL_UNVERIFIED_RAG = False`**. `LocalFactRetrieverV14` serves a doc **ONLY** when `approval_status == "approved"` AND `fact_check_status == "human_verified"` AND `reviewer` is non-empty! All `92` pending facts (`pending_human_fact_check`) are **EXCLUDED** by default (`0` authoritative docs served until human-reviewed!).
- **Strict Quarantine Defaults:** `INCLUDE_PENDING_SKILLS_PACK = False`, `INCLUDE_UNVERIFIED_TEACHER_SFT = False`, `RUN_CPT_ABLATION = False`, `RUN_EXPERIMENTAL_DPO = False`."""

    c1 = '''# @title Cell 1 — Environment, GPU Probe & Strict Part 14 Flags
import os, json, platform, random, sys, torch
from datetime import datetime, timezone

CODE_VERSION = "part14.3"
SEED = 42
random.seed(SEED)
torch.manual_seed(SEED)
if torch.cuda.is_available():
    torch.cuda.manual_seed_all(SEED)

# Training runs automatically by default when approved data, compatibility & integrity checks pass!
RUN_MODE = "TRAIN"
RUN_TRAINING = True
assert RUN_MODE in ("TRAIN", "EVAL_ONLY")

# Evidence-backed Part 14.3 strict defaults
PREFER_PARENT = "part9"                     # Cleanest verified base checkpoint (not DPO or overfit P13!)
RUN_BASELINE_ABLATION = True                # Cell 5: reproduce P13 36-turn v1 + compare raw vs memory vs memory_rag
RUN_OFFLINE_TEACHER_DATA_GEN = False        # Explicit opt-in ONLY! Uses independent ground-truth verifier, tagged pending_human_spot_check.
TEACHER_REQUIRE_GROUND_TRUTH = True         # When enabled, admits ONLY tier1_ground_truth_matched (excludes format-only prose!)
ALLOW_EXPERIMENTAL_UNVERIFIED_RAG = False   # STRICT DEFAULT: pending_human_fact_check KB docs are NOT served!
INCLUDE_QASC_RAG_GROUNDING = True           # Wraps 400 approved CC-BY-4.0 QASC rows in 'Retrieved reference:' format!
INCLUDE_PENDING_SKILLS_PACK = False       # Hold pending owner review (and avoids 225x 2-word spam updates!)
INCLUDE_UNVERIFIED_TEACHER_SFT = False    # Never load old unverified P13 teacher JSONL!
RUN_CPT_ABLATION = False                  # P13 proved CPT worsened val_en (+0.007) & val_hi (+0.029)!
RUN_EXPERIMENTAL_DPO = False              # P13 98-pair DPO degraded INLOOP (7->5/20) & val_en!
FETCH_LIVE_HF_VERIFIED = True             # CohereLabs/aya_dataset(eng), allenai/qasc, tau/commonsense_qa
PULL_MISSING_CKPTS_FROM_HF = True         # Read-only fallback pull from private HF backup if missing locally
EVAL_ALL_OLD_ON_FULL_SUITES = False       # True adds ~18m re-running older P11/P12 on Eval-210 & Diag-110
USE_KV_CACHE_IF_VERIFIED = True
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

RUN_ID = "bhondu_v1_part14_" + datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
WORK_DIR = "/kaggle/working/bhondu-v1-part14" if os.path.exists("/kaggle/working") else os.path.abspath("./bhondu-v1-part14")
LIB_DIR = os.path.join(WORK_DIR, "lib")
CKPT_DIR = os.path.join(WORK_DIR, "checkpoints", "part14")
REPORT_DIR = os.path.join(WORK_DIR, "reports")
DATA_WORK_DIR = os.path.join(WORK_DIR, "data")
TRANSCRIPT_DIR = os.path.join(REPORT_DIR, "stress_test_transcripts")
for _d in (WORK_DIR, LIB_DIR, CKPT_DIR, REPORT_DIR, DATA_WORK_DIR, TRANSCRIPT_DIR):
    os.makedirs(_d, exist_ok=True)
MONITOR_JSON = os.path.join(REPORT_DIR, "monitor_status.json")

SOURCE_V4_DEFAULT = "/kaggle/input/datasets/mouktikchalia/bhondu-33m-backup/bhondu_v4_best.pt"
EXPECTED_TOKENIZER_SHA256 = "5201306d0eb08075c17a795e69082ce9c2c60eed49315b4b817b63ca59b282c0"
EXPECTED_V4_SHA256 = "787081ddc51787a66a95ebed17ec954de8279b3364e7fe7b9052ca29dd779e35"
EXPECTED_80M_PARAMS = 80_898_560

# Locked baseline decoding matching Part 12/13 for fair apples-to-apples comparisons!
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

# Controlled Part 14 training config (gentler LR + fewer epochs to eliminate P13 overfitting!)
TRAIN_CONFIG = {
    "seq_len": 512,
    "micro_bs": 4,
    "grad_accum": 8,                      # eff_bs = 32 conversations/step
    "weight_decay": 0.01,                 # Applied ONLY to 2D+ non-embedding weights
    "grad_clip": 1.0,
    "warmup_frac": 0.08,
    "use_grad_checkpoint": True,
    "eval_every_steps": 40,
    "early_stop_patience": 5,
    "max_en_ppl_regression_ratio": 1.10,  # Tighter than P13's 1.15
    "max_hi_ppl_regression_ratio": 1.18,  # Tighter than P13's 1.25
    "hi_retention_cap": None,             # Preserve ALL 583 approved first-party Roman Hinglish rows (ZERO dropped!)
    "hi_upsample": 2,                     # Upsample approved Hinglish 2x so EN doesn't drown it!
    "teacher_rep": 2,                     # Repeat fact-checked Qwen offline drills 2x (NOT 9x like P13!)
    "qasc_rag_ground_n": 400,             # Approved CC-BY-4.0 'Retrieved reference:' grounding slice
    "oasst_max_asst_chars": 1400,
    "multiturn_upsample": 2,              # Upsample >=4-msg human multi-turn dialogues 2x
    "val_en_weight": 0.70,
    "val_hi_weight": 0.30,
    "weights": {
        "en_human": 1.00,
        "en_multiturn": 1.25,
        "en_rag_grounded": 1.20,          # Approved QASC wrapped in 'Verified reference:' format
        "hi_retention": 1.15,
        "teacher_verified_en": 1.35,      # Fact-checked offline Apache-2.0 Qwen2.5-7B-Instruct
        "teacher_verified_hi": 1.40,      # Zero-Devanagari Hinglish offline Qwen drills
        "skill_pending_optin": 1.30,      # Only if INCLUDE_PENDING_SKILLS_PACK=True
        "teacher_optin": 1.20,            # Only if INCLUDE_UNVERIFIED_TEACHER_SFT=True
    },
    "cpt": {
        "max_docs": 6000,
        "max_blocks": 2400,
        "block_len": 512,
        "micro_bs": 4,
        "grad_accum": 4,
        "lr": 1.0e-5,
        "min_lr_ratio": 0.15,
        "replay_frac": 0.20,
    },
    "stages": [
        {"name": "stage1_approved_multiturn_sft", "epochs": 1.2, "lr_p": 1.5e-5, "lr_v4": 2.5e-5, "min_lr_ratio": 0.13},
    ],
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
print(f"[PART 14.3 CONFIG] RUN_ID={RUN_ID} | MODE={RUN_MODE} | OFFLINE_QWEN={RUN_OFFLINE_TEACHER_DATA_GEN} | UNVERIFIED_RAG={ALLOW_EXPERIMENTAL_UNVERIFIED_RAG} | QASC_RAG_GROUND={INCLUDE_QASC_RAG_GROUNDING} | PENDING_SKILLS={INCLUDE_PENDING_SKILLS_PACK} | CPT={RUN_CPT_ABLATION} | DPO={RUN_EXPERIMENTAL_DPO}")
print("[STRICT RAG/TEACHER POLICY] Pending KB facts (92/92) are EXCLUDED from runtime RAG unless human_verified + reviewer set! Offline Qwen is OFF by default and uses independent ground-truth matching when opted in (zero runtime use).")
print(f"[BASELINE DECODING LOCKED] {BASELINE_DECODING}")
print(f"[HARDWARE] {HW_INFO}")
print("[DONE] Cell 1 (Environment & GPU Probe) completed")'''

    c2 = (
        "# @title Cell 2 — Embedded Part 14 Modules, Local KB, Protected Suites & Manifests\n"
        "import html, json, os, sys\n"
        "from datetime import datetime, timezone\n"
        "from IPython.display import HTML, display, update_display\n\n"
        "class TrainingMonitor:\n"
        "    def __init__(self, json_path, project='BHONDU AI · v1 part 14'):\n"
        "        self.json_path = json_path; self.display_id = 'bhondu_v1p14_monitor'\n"
        "        self.state = {'project': project, 'stage': 'Init', 'step': 0, 'total': 0, 'loss': None, 'val_en': None, 'val_hi': None, 'inloop': None, 'tps': None, 'vram_gb': None, 'status': 'Idle', 'level': 'green', 'message': '', 'error_sticky': False}\n"
        "        self._rendered = False\n"
        "    def _emit(self):\n"
        "        self.state['updated_at'] = datetime.now(timezone.utc).strftime('%H:%M:%S UTC')\n"
        "        try: open(self.json_path, 'w', encoding='utf-8').write(json.dumps(self.state, indent=2))\n"
        "        except Exception: pass\n"
        "        s = self.state; pct = 0.0 if s['total'] <= 0 else min(100.0, 100.0 * s['step'] / s['total'])\n"
        "        dot = {'green': '#10b981', 'yellow': '#f59e0b', 'red': '#ef4444'}.get(s['level'], '#10b981')\n"
        "        lt = f\"{s['loss']:.3f}\" if isinstance(s['loss'], (int, float)) else '-'\n"
        "        ve = f\"{s['val_en']:.3f}\" if isinstance(s['val_en'], (int, float)) else '-'\n"
        "        vh = f\"{s['val_hi']:.3f}\" if isinstance(s['val_hi'], (int, float)) else '-'\n"
        "        il = f\"{s['inloop']}/20\" if isinstance(s['inloop'], int) else '-'\n"
        "        obj = HTML(f\"<div style='width:310px;background:rgba(15,23,42,0.92);color:#e2e8f0;border:1px solid rgba(148,163,184,0.28);border-radius:10px;padding:9px 11px;font-family:system-ui,sans-serif;font-size:11.5px;'><span style='display:inline-block;width:8px;height:8px;border-radius:50%;background:{dot};margin-right:6px;'></span><b>{html.escape(s['project'])}</b> ({html.escape(s['status'])})<br><b>Stage:</b> {html.escape(str(s['stage']))} ({s['step']}/{s['total']}, {pct:.1f}%)<br><b>Loss:</b> {lt} | <b>EN:</b> {ve} | <b>HI:</b> {vh} | <b>INLOOP:</b> {il}</div>\")\n"
        "        try:\n"
        "            if not self._rendered: display(obj, display_id=self.display_id); self._rendered = True\n"
        "            else: update_display(obj, display_id=self.display_id)\n"
        "        except Exception: pass\n"
        "    def update(self, **kw):\n"
        "        self.state.update({k: v for k, v in kw.items() if v is not None})\n"
        "        self._emit()\n\n"
        "monitor = TrainingMonitor(MONITOR_JSON)\n"
        f"_EMBED_WMIG      = {json.dumps(w_mig_src)}\n"
        f"_EMBED_CKPT      = {json.dumps(ckpt_src)}\n"
        f"_EMBED_MEM14     = {json.dumps(mem_src)}\n"
        f"_EMBED_RAG14     = {json.dumps(rag_src)}\n"
        f"_EMBED_EVAL14    = {json.dumps(p14e_src)}\n"
        f"_EMBED_T14       = {json.dumps(t14_src)}\n"
        f"_EMBED_EN20      = {json.dumps(en20_src)}\n"
        f"_EMBED_INLOOP    = {json.dumps(inloop_src)}\n"
        f"_EMBED_EVAL210   = {json.dumps(eval210_src)}\n"
        f"_EMBED_DIAG110   = {json.dumps(diag110_src)}\n"
        f"_EMBED_STRESS_V1 = {json.dumps(stress_v1_src)}\n"
        f"_EMBED_STRESS_V2 = {json.dumps(stress_v2_src)}\n"
        f"_EMBED_STRESS_V3 = {json.dumps(stress_v3_src)}\n"
        f"_EMBED_KB14      = {json.dumps(kb_src)}\n"
        f"_EMBED_CKPT_MAN  = {json.dumps(ckpt_man_src)}\n"
        f"_EMBED_DS_MAN    = {json.dumps(ds_man_src)}\n"
        "for _fn, _body in [\n"
        "    ('part9_weight_migration.py', _EMBED_WMIG),\n"
        "    ('part9_checkpoint_manager.py', _EMBED_CKPT),\n"
        "    ('bhondu_memory_v14.py', _EMBED_MEM14),\n"
        "    ('bhondu_local_rag_v14.py', _EMBED_RAG14),\n"
        "    ('part14_evaluation.py', _EMBED_EVAL14),\n"
        "    ('part14_teacher_verify.py', _EMBED_T14),\n"
        "    ('part13_en20_baseline.json', _EMBED_EN20),\n"
        "    ('part13_inloop_probes_20.json', _EMBED_INLOOP),\n"
        "    ('part12_eval_suite.json', _EMBED_EVAL210),\n"
        "    ('part14_diagnostic_suite.json', _EMBED_DIAG110),\n"
        "    ('bhondu_real_chat_stress_test_v1.json', _EMBED_STRESS_V1),\n"
        "    ('part14_stress_test_v2_varied.json', _EMBED_STRESS_V2),\n"
        "    ('part14_stress_test_v3_unseen.json', _EMBED_STRESS_V3),\n"
        "    ('part14_local_knowledge_kb.jsonl', _EMBED_KB14),\n"
        "    ('part14_checkpoint_manifest_baseline.json', _EMBED_CKPT_MAN),\n"
        "    ('part14_dataset_manifest.json', _EMBED_DS_MAN),\n"
        "]:\n"
        "    with open(os.path.join(LIB_DIR, _fn), 'w', encoding='utf-8') as _f: _f.write(_body)\n"
        "if LIB_DIR not in sys.path: sys.path.insert(0, LIB_DIR)\n"
        "import part9_weight_migration as p9_mig\n"
        "import part9_checkpoint_manager as p9_cm\n"
        "import bhondu_memory_v14 as bmem14\n"
        "import bhondu_local_rag_v14 as brag14\n"
        "import part14_evaluation as p14_eval\n"
        "import part14_teacher_verify as p14_teacher\n"
        "EN20_SUITE   = json.load(open(os.path.join(LIB_DIR, 'part13_en20_baseline.json'), encoding='utf-8'))['scenarios']\n"
        "INLOOP_20    = json.load(open(os.path.join(LIB_DIR, 'part13_inloop_probes_20.json'), encoding='utf-8'))['scenarios']\n"
        "EVAL_210     = json.load(open(os.path.join(LIB_DIR, 'part12_eval_suite.json'), encoding='utf-8'))['scenarios']\n"
        "DIAG_110     = json.load(open(os.path.join(LIB_DIR, 'part14_diagnostic_suite.json'), encoding='utf-8'))['scenarios']\n"
        "STRESS_V1    = json.load(open(os.path.join(LIB_DIR, 'bhondu_real_chat_stress_test_v1.json'), encoding='utf-8'))\n"
        "STRESS_V2    = json.load(open(os.path.join(LIB_DIR, 'part14_stress_test_v2_varied.json'), encoding='utf-8'))\n"
        "STRESS_V3    = json.load(open(os.path.join(LIB_DIR, 'part14_stress_test_v3_unseen.json'), encoding='utf-8'))\n"
        "KB14_PATH    = os.path.join(LIB_DIR, 'part14_local_knowledge_kb.jsonl')\n"
        "CKPT_MAN_P14 = json.load(open(os.path.join(LIB_DIR, 'part14_checkpoint_manifest_baseline.json'), encoding='utf-8'))\n"
        "DS_MAN_P14   = json.load(open(os.path.join(LIB_DIR, 'part14_dataset_manifest.json'), encoding='utf-8'))\n"
        "LOCAL_RAG    = brag14.LocalFactRetrieverV14(KB14_PATH, allow_unverified=ALLOW_EXPERIMENTAL_UNVERIFIED_RAG)\n"
        "assert len(EN20_SUITE) == 20 and len(INLOOP_20) == 20 and len(EVAL_210) == 210 and len(DIAG_110) == 110\n"
        "assert len(STRESS_V1['turns']) == 36 and len(STRESS_V2['turns']) == 36 and len(STRESS_V3['turns']) == 36\n"
        "monitor.update(stage='Embedded Assets Ready', status='Idle')\n"
        "print(f'[READY] 6 modules + EN-20 + INLOOP-20 + Eval-210 + Diag-110 + Stress v1/v2/v3(36 each) | RAG loaded={LOCAL_RAG.count_docs()} (verified={LOCAL_RAG.loaded_verified_count}, skipped_pending={LOCAL_RAG.skipped_unverified_count}, allow_unverified={ALLOW_EXPERIMENTAL_UNVERIFIED_RAG})')\n"
        "print('[DONE] Cell 2 (Embedded Modules, KB & Suites) completed')"
    )

    c3 = '''# @title Cell 3 — Baseline Manifest, Rights Policy & Immutable Checkpoint Discovery
import glob, json, os, torch

print("[IMMUTABLE PART 9-13 VERIFIED BASELINE MANIFEST]")
for _c in CKPT_MAN_P14["checkpoints_verified_from_executed_notebooks"]:
    print(f"  - {_c['id']:22s} | sha={_c.get('sha256_prefix', _c.get('sha256','')[:16])} | EN20={_c.get('en20_p13_strict','-')} | 210={_c.get('eval210_p13','-')} | s36={_c.get('stress36_v1','-')}")

print("\\n[PART 14 DEFAULT TRAINING DATA POLICY]")
print(json.dumps(DS_MAN_P14["default_part14_training_policy"], indent=2))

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

KNOWN_SHA_PREFIXES = {c["id"]: c.get("sha256_prefix", c.get("sha256", "")[:16]) for c in CKPT_MAN_P14["checkpoints_verified_from_executed_notebooks"]}

FOUND_80M = {}
for pat in ("best.pt", "best_skills.pt", "best_val_loss.pt", "dpo_candidate.pt", "part9_best.pt", "part11_best.pt", "part12_best.pt", "part13_best.pt"):
    for p in find_all(pat):
        pn = p.replace("\\\\", "/").lower()
        if "checkpoints/part14" in pn: continue
        info = inspect_80m_ckpt(p)
        if info is None: continue
        rid = pn + " " + info[0].lower()
        is_dpo = ("dpo_candidate" in pn or "dpo" in info[1].lower())
        if "part13" in rid:
            FOUND_80M.setdefault("part13_dpo" if is_dpo else "part13_sft_best", p)
        elif "part12" in rid:
            FOUND_80M.setdefault("part12_dpo" if is_dpo else "part12_sft_best", p)
        elif "part11" in rid:
            FOUND_80M.setdefault("part11_dpo" if is_dpo else "part11_best", p)
        elif "part10" in rid:
            FOUND_80M.setdefault("part10_best", p)
        elif "part9" in rid:
            FOUND_80M.setdefault("part9_best", p)

# Read-only fallback pull from private HF backup if older checkpoints aren't mounted in Kaggle session!
if PULL_MISSING_CKPTS_FROM_HF and HF_TOKEN_LOADED and HF_BACKUP_REPO_ID.strip():
    _hf_ro = os.path.join(WORK_DIR, "hf_cache_readonly")
    os.makedirs(_hf_ro, exist_ok=True)
    _hf_targets = [
        ("part13_sft_best", "bhondu_v1_part13_20261227_105353/best_skills.pt"),
        ("part13_dpo",      "bhondu_v1_part13_20261227_105353/dpo_candidate.pt"),
        ("part11_best",     "bhondu_v1_part11_20261227_081002/best.pt"),
        ("part12_sft_best", "bhondu_v1_part12_20261227_091500/best.pt"),
        ("part12_dpo",      "bhondu_v1_part12_20261227_091500/dpo_candidate.pt"),
    ]
    try:
        from huggingface_hub import hf_hub_download
        _tok_hf = os.environ.get("HF_TOKEN")
        for _k, _repo_path in _hf_targets:
            if _k in FOUND_80M: continue
            try:
                _dl = hf_hub_download(repo_id=HF_BACKUP_REPO_ID, filename=_repo_path, repo_type="model", token=_tok_hf, local_dir=os.path.join(_hf_ro, _k))
                if os.path.exists(_dl) and inspect_80m_ckpt(_dl) is not None:
                    FOUND_80M[_k] = _dl
                    print(f"  [HF FALLBACK PULL OK] {_k} -> {_dl}")
            except Exception as _he:
                print(f"  [HF FALLBACK SKIP] {_k}: {type(_he).__name__}")
    except Exception as _e:
        print(f"  [HF FALLBACK UNAVAILABLE] {type(_e).__name__}: {str(_e)[:100]}")

print("\\n[DISCOVERED 80.9M CHECKPOINTS]", {k: os.path.basename(v) + " -> " + v for k, v in sorted(FOUND_80M.items())})

V4_SOURCE_PATH   = find_first([SOURCE_V4_DEFAULT], "bhondu_v4_best.pt")
TOK_PATH         = find_first([], "tokenizer_8k.json")
BASE_TRAIN_JSONL = find_first([], "unified_train.jsonl")
assert BASE_TRAIN_JSONL and os.path.exists(BASE_TRAIN_JSONL), "Missing part-8 unified_train.jsonl!"
BASE_DATA_DIR    = os.path.dirname(os.path.abspath(BASE_TRAIN_JSONL))
BASE_VAL_JSONL   = os.path.join(BASE_DATA_DIR, "unified_validation.jsonl")
BASE_TEST_JSONL  = os.path.join(BASE_DATA_DIR, "unified_test.jsonl")
assert os.path.exists(BASE_VAL_JSONL) and os.path.exists(BASE_TEST_JSONL), f"train/val/test NOT in same dir: {BASE_DATA_DIR}"
OPTIN_SKILLS_P   = find_first([], "part13_skills_pack_v2.jsonl")
OPTIN_TEACHER_P  = find_first([], "part13_teacher_generated_clean.jsonl")
print(f"[VERIFIED SINGLE DATA DIR] {BASE_DATA_DIR}")
for _nm, _fp in [("train", BASE_TRAIN_JSONL), ("val", BASE_VAL_JSONL), ("test", BASE_TEST_JSONL)]:
    print(f"  - {_nm:5s}: {os.path.basename(_fp)} | sha256={p9_cm.sha256_file(_fp)[:16]}...")

ckpt_mgr = p9_cm.Part9CheckpointManager(CKPT_DIR, RUN_ID, expected_params=EXPECTED_80M_PARAMS)

order = [f"{PREFER_PARENT}_best", "part9_best", "part11_best", "part13_sft_best", "part12_sft_best"]
PARENT_MODE = PARENT_PATH = None
for k in order:
    if k in FOUND_80M:
        PARENT_MODE = k.upper(); PARENT_PATH = FOUND_80M[k]; break

if PARENT_PATH is not None:
    PARENT_SHA = p9_cm.sha256_file(PARENT_PATH)
    _exp_pref = KNOWN_SHA_PREFIXES.get(PARENT_MODE.lower(), "")
    if _exp_pref and not PARENT_SHA.startswith(_exp_pref[:8]):
        print(f"[WARNING] Parent {PARENT_MODE} sha256={PARENT_SHA[:16]} differs from manifest {_exp_pref}!")
    ckpt_mgr.backup_source_immutable(PARENT_PATH, "parent_80m_immutable_backup.pt")
    print(f"[PARENT SELECTED] {PARENT_MODE}: {PARENT_PATH} (sha256={PARENT_SHA[:16]}...)")
elif V4_SOURCE_PATH:
    PARENT_MODE = "V4_33M_WARMSTART"; PARENT_PATH = V4_SOURCE_PATH
    PARENT_SHA = p9_cm.sha256_file(V4_SOURCE_PATH)
    assert PARENT_SHA == EXPECTED_V4_SHA256, f"V4 SHA-256 mismatch: {PARENT_SHA} != {EXPECTED_V4_SHA256}"
    ckpt_mgr.backup_source_immutable(V4_SOURCE_PATH, "bhondu_v4_best_source_backup.pt")
    print(f"[PARENT SELECTED] V4 lossless warmstart: {V4_SOURCE_PATH} (sha256={PARENT_SHA[:16]}...)")
    print("[COLD-START GUARD] No 80.9M checkpoint attached — bumping SFT epochs 1.2 -> 2.2 automatically!")
    TRAIN_CONFIG["stages"][0]["epochs"] = 2.2
else:
    raise FileNotFoundError("No compatible checkpoint found! Attach bhondu-33m-backup.")

assert TOK_PATH and os.path.exists(TOK_PATH), "Missing tokenizer_8k.json!"
assert BASE_TRAIN_JSONL and BASE_VAL_JSONL and BASE_TEST_JSONL, "Missing part-8 unified_*.jsonl!"
print(f"[INPUTS OK] tok={TOK_PATH} | base_train={BASE_TRAIN_JSONL}")
print("[DONE] Cell 3 (Baseline Manifest & Checkpoint Discovery) completed")'''

    c4 = '''# @title Cell 4 — ByteBPETokenizer (6 Round-Trip Checks) & 80.9M BhonduLLM + KV-Cache Check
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

tokenizer = ByteBPETokenizer.load(TOK_PATH)
TOKENIZER_SHA256 = p9_cm.sha256_file(TOK_PATH)
assert TOKENIZER_SHA256 == EXPECTED_TOKENIZER_SHA256, f"Tokenizer SHA-256 mismatch! {TOKENIZER_SHA256} != {EXPECTED_TOKENIZER_SHA256}"
assert tokenizer.vocab_size == 8192 and tokenizer.pad_id == 0 and tokenizer.eos_id == 1
assert tokenizer.eos_id not in tokenizer.encode("<|eos|>", allow_special_tokens=False), "Injection guard failed!"

# Mandatory 6 round-trip strings (Section 4.5 — English, Hinglish, JSON, punctuation, numbers!)
for _s in [
    "Hey! Good evening — how is your day going?",
    "I'm Kabir, I live in Jaipur, my parrot is named Kiwi, and I love iced lemon tea.",
    '{"pet": "parrot", "name": "Kiwi", "city": "Pune"}',
    "Aur bhai, sab theek hai? Aaj bahut thakaan ho rahi hai.",
    "Explain what RAM does vs what an SSD does in simple everyday words.",
    "I bought 3 notebooks for $4 each and paid with a $20 bill.",
]:
    assert tokenizer.decode(tokenizer.encode(_s, allow_special_tokens=False)) == _s, f"Round-trip failed: {_s}"

_en_s = "Mars is known as the Red Planet because iron oxide covers its surface."
_hi_s = "Aur bhai, sab theek hai? Aaj bahut thakaan ho rahi hai yaar."
print(f"[TOKENIZER OK] vocab=8192 | sha256={TOKENIZER_SHA256[:16]}... | 6/6 round-trips PASS | EN={len(tokenizer.encode(_en_s))/len(_en_s.split()):.2f} tok/w | HI={len(tokenizer.encode(_hi_s))/len(_hi_s.split()):.2f} tok/w")

if PARENT_MODE != "V4_33M_WARMSTART":
    ck = torch.load(PARENT_PATH, map_location="cpu", weights_only=True)
    model = BhonduLLM(ModelConfig(**ck["config"]), use_grad_checkpoint=TRAIN_CONFIG["use_grad_checkpoint"])
    model.load_state_dict(ck["model"], strict=True)
    assert model.tok_emb.weight.data_ptr() == model.lm_head.weight.data_ptr()
    assert sum(p.numel() for p in model.parameters()) == EXPECTED_80M_PARAMS
    print(f"[LOADED] {PARENT_MODE} (80,898,560 params) strict weights_only=True OK!")
else:
    model, MIGRATION_REPORT = p9_mig.migrate_v4_to_80m_pytorch(src_ckpt_path=PARENT_PATH, model_cls=BhonduLLM, cfg_cls=ModelConfig, tokenizer=tokenizer, device="cpu", seed=SEED)
    model.use_grad_checkpoint = TRAIN_CONFIG["use_grad_checkpoint"]
    assert MIGRATION_REPORT["migration_status"] == "PASS_EXACT_LOSSLESS"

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
print("[DONE] Cell 4 (Tokenizer & Model Validation) completed")'''

    c5 = '''# @title Cell 5 — MANDATORY Baseline Reproduction & Ablation (raw_baseline vs memory vs memory_rag)
import json, os, torch

conv_engine_v14 = bmem14.ConversationEngineV14(block_size=TRAIN_CONFIG["seq_len"], max_turns_window=36)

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

def run_stress_mode(m, proto, mode_name, seed=SEED):
    torch.manual_seed(seed)
    if torch.cuda.is_available(): torch.cuda.manual_seed_all(seed)
    sess = bmem14.ChatSessionV14(
        engine=conv_engine_v14, tokenizer=tokenizer, generate_fn=make_gen_cb(m),
        decoding=dict(proto["baseline_decoding"]), mode=mode_name,
        retriever=(LOCAL_RAG if mode_name == "memory_rag" else None),
    )
    for t in proto["turns"]:
        sess.send(t["user"], turn_id=t["id"])
    ev = p14_eval.evaluate_stress_transcript_v14(proto, sess.transcript)
    return ev, sess.transcript

# Quick engine unit tests (proves injection guard, entity separation & stale-repeat skip!)
_mem_u = bmem14.StructuredSessionMemory()
_mem_u.ingest_user_turn("I'm Rohan, I live in Kochi, my beagle is named Toby, and I love filter coffee.", 1)
_mem_u.ingest_user_turn("Quick update — I actually moved from Kochi to Mysuru this month.", 2)
assert _mem_u.facts[("user", "city")].value == "Mysuru" and _mem_u.facts[("pet:beagle", "name")].value == "Toby"
assert len(_mem_u.superseded) == 1 and _mem_u.superseded[0]["old_value"] == "Kochi"
assert "dog" not in _mem_u.render_relevant_notes("What is my beagle's name?").lower() or "toby" in _mem_u.render_relevant_notes("What is my beagle's name?").lower()
assert LOCAL_RAG.search_confident("What is my mom's phone number?") == []
if not ALLOW_EXPERIMENTAL_UNVERIFIED_RAG:
    assert LOCAL_RAG.search_confident("What is the chemical symbol for gold?") == [], "Pending fact leaked into authoritative RAG!"
_exp_rag_t = brag14.LocalFactRetrieverV14(KB14_PATH, allow_unverified=True)
assert _exp_rag_t.search_confident("What is the chemical symbol for gold?")[0]["doc_id"] == "kb_chem_au"
assert _exp_rag_t.search_confident("What is the chemical symbol for gold?")[0]["authoritative"] is False
_exp_rag_t.close()
print("[ENGINE SELF-TESTS PASS] Memory + abstention + strict RAG approval filter verified!")

ABLATION_REPORT = {"status": "SKIPPED"}
if RUN_BASELINE_ABLATION:
    _abl_label = "part13_dpo" if "part13_dpo" in FOUND_80M else ("part13_sft_best" if "part13_sft_best" in FOUND_80M else PARENT_MODE.lower())
    _abl_path = FOUND_80M.get("part13_dpo") or FOUND_80M.get("part13_sft_best") or PARENT_PATH
    _ck_a = torch.load(_abl_path, map_location="cpu", weights_only=True)
    _am = BhonduLLM(ModelConfig(**_ck_a["config"])).to(DEVICE).eval()
    _am.load_state_dict(_ck_a["model"], strict=True)
    ABLATION_REPORT = {"checkpoint": _abl_label, "sha256": p9_cm.sha256_file(_abl_path)[:16], "modes": {}}
    print(f"\\n=== CELL 5 BASELINE ABLATION ON 36-TURN v1 ({_abl_label}, sha={ABLATION_REPORT['sha256']}) ===")
    for _mode in ("raw_baseline", "memory", "memory_rag"):
        _ev, _tr = run_stress_mode(_am, STRESS_V1, _mode)
        ABLATION_REPORT["modes"][_mode] = {
            "objective_passes": _ev["objective_passes"],
            "turns_evaluated": _ev["turns_evaluated"],
            "pass_rate_pct": _ev["objective_pass_rate_pct"],
            "stale_repeat_count": _ev["stale_repeat_count"],
            "cliche_hits": _ev["cliche_hits"],
            "self_rating_hits": _ev["self_rating_hits"],
            "release_gates": _ev["release_gates"],
            "all_release_gates_passed": _ev["all_release_gates_passed"],
        }
        print(f"  [{_mode:12s}] {_ev['objective_passes']:2d}/36 ({_ev['objective_pass_rate_pct']:5.1f}%) | stale_repeats={_ev['stale_repeat_count']:2d} | gates_ok={_ev['all_release_gates_passed']}")
        json.dump({"mode": _mode, "checkpoint": _abl_label, "evaluation": _ev, "transcript": _tr},
                  open(os.path.join(TRANSCRIPT_DIR, f"cell5_ablation_v1_{_abl_label}_{_mode}.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    del _am
    if DEVICE == "cuda": torch.cuda.empty_cache()
print("[TRANSPARENCY] Gains from 'memory' or 'memory_rag' belong to the APPLICATION layer, NOT raw Bhondu weights!")
json.dump(ABLATION_REPORT, open(os.path.join(REPORT_DIR, "part14_baseline_ablation.json"), "w", encoding="utf-8"), indent=2)
print("[DONE] Cell 5 (Baseline Reproduction & Ablation) completed")'''

    c6 = '''# @title Cell 6 — Strict Rights-Gated Dataset Prep (Spam Filter, Multi-Turn Upsample, Per-Row Drop Log & Jaccard Leakage Gate)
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
LOW_ENTROPY_SPAM_RE = re.compile(r"^(?:got it|okay,? added those|noted|sure|ok|thanks|yes|no)[.!]*$", re.IGNORECASE)

def strip_plain(t):
    t = (t or "").replace("\\r\\n", "\\n").replace("\\r", "\\n")
    t = BOLD_PAIR_RE.sub(r"\\1", t).replace("**", "").replace("__", "")
    t = re.sub(r"(?m)^\\s*\\*\\s+", "- ", t)
    return t.strip()

def norm_t(t): return re.sub(r"\\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", (t or "").lower())).strip()
def tokset_t(t): return {w for w in norm_t(t).split() if len(w) >= 2}
def jaccard_t(a, b): return (len(a & b) / len(a | b)) if (a and b) else 0.0
def user_set(r): return {norm_t(m["content"]) for m in r.get("messages", []) if m.get("role") == "user" and norm_t(m.get("content", ""))}
def last_user_norm(r):
    us = [norm_t(m["content"]) for m in r.get("messages", []) if m.get("role") == "user" and norm_t(m.get("content", ""))]
    return us[-1] if us else ""
def load_jl(p):
    with open(p, encoding="utf-8") as f: return [json.loads(l) for l in f if l.strip()]

DROP_LOG = []
q_stats = Counter()

def clean_record(rec, allow_cliche=False, max_asst_chars=None, drop_spam=True):
    rid = rec.get("record_id", "unknown")
    msgs = []
    for m in rec.get("messages", []):
        role = m.get("role")
        if role not in ("user", "assistant"): continue
        txt = strip_plain(m.get("content", ""))
        if not txt or SCRIPT_LEAK_RE.search(txt):
            q_stats["script_or_empty_drop"] += 1; DROP_LOG.append({"id": rid, "reason": "script_or_empty"}); return None
        if role == "assistant":
            if drop_spam and LOW_ENTROPY_SPAM_RE.match(txt):
                q_stats["low_entropy_spam_drop"] += 1; DROP_LOG.append({"id": rid, "reason": f"spam:{txt[:20]}"}); return None
            if max_asst_chars and len(txt) > max_asst_chars:
                q_stats["too_verbose_drop"] += 1; return None
            if not allow_cliche and BAD_ASST_RE.search(txt):
                q_stats["cliche_or_disclaimer_drop"] += 1; DROP_LOG.append({"id": rid, "reason": "cliche_or_disclaimer"}); return None
        msgs.append({"role": role, "content": txt})
    while msgs and msgs[0]["role"] != "user": msgs.pop(0)
    while msgs and msgs[-1]["role"] != "assistant": msgs.pop()
    if len(msgs) < 2: return None
    out = dict(rec); out["messages"] = msgs; return out

def mk_rec(rid, msgs, lang, src, lic, cat, role_tag="en_human"):
    return {"record_id": rid, "messages": msgs, "language": lang, "source_name": src, "license": lic, "category": cat, "role_tag": role_tag}

max_oasst = TRAIN_CONFIG["oasst_max_asst_chars"]
p8_tr = [c for r in load_jl(BASE_TRAIN_JSONL) if (c := clean_record(r, max_asst_chars=(max_oasst if "oasst" in str(r.get("source_name","")).lower() else None))) is not None]
p8_va = [c for r in load_jl(BASE_VAL_JSONL) if (c := clean_record(r, drop_spam=False)) is not None]
p8_te = [c for r in load_jl(BASE_TEST_JSONL) if (c := clean_record(r, drop_spam=False)) is not None]
for r in p8_tr + p8_va + p8_te:
    if r.get("language") == "roman_hinglish": r["role_tag"] = "hi_retention"
    elif len(r.get("messages", [])) >= 4: r["role_tag"] = "en_multiturn"
    else: r["role_tag"] = "en_human"

# Strict opt-in ONLY for pending skills / unverified teacher (default OFF!)
optin_tr = []
if INCLUDE_PENDING_SKILLS_PACK and OPTIN_SKILLS_P:
    for r in load_jl(OPTIN_SKILLS_P):
        c = clean_record(r, allow_cliche=True, drop_spam=True)
        if c is not None: c["role_tag"] = "skill_pending_optin"; optin_tr.append(c)
if INCLUDE_UNVERIFIED_TEACHER_SFT and OPTIN_TEACHER_P:
    for r in load_jl(OPTIN_TEACHER_P):
        c = clean_record(r, allow_cliche=False, drop_spam=True)
        if c is not None: c["role_tag"] = "teacher_optin"; optin_tr.append(c)

HF_FETCH_REPORT = {}
hf_tr = []
if FETCH_LIVE_HF_VERIFIED:
    import hashlib
    from datasets import load_dataset
    def _hf_rev(repo_id):
        try:
            from huggingface_hub import HfApi
            return str(HfApi(token=os.environ.get("HF_TOKEN")).dataset_info(repo_id).sha or "unknown")
        except Exception:
            return "unknown"
    def _rows_hash(rows):
        h = hashlib.sha256()
        for rr in rows: h.update((rr["record_id"] + "\\n").encode("utf-8"))
        return h.hexdigest()[:16]
    try:
        _rev = _hf_rev("CohereLabs/aya_dataset")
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
        random.Random(1401).shuffle(out_en); out_en = out_en[:1200]
        hf_tr.extend(out_en); hf_tr.extend(out_hi[:200])
        HF_FETCH_REPORT["CohereLabs/aya_dataset"] = {"status": "OK", "revision_sha": _rev, "rows_sha16": _rows_hash(out_en + out_hi[:200]), "en": len(out_en), "roman_hi": len(out_hi[:200])}
    except Exception as e:
        HF_FETCH_REPORT["CohereLabs/aya_dataset"] = {"status": "SKIPPED", "err": f"{type(e).__name__}: {str(e)[:120]}"}
    try:
        _rev = _hf_rev("allenai/qasc")
        ds = load_dataset("allenai/qasc", split="train")
        out = []; qasc_skipped_no_ak = 0
        for i, ex in enumerate(ds):
            q = str(ex.get("question") or "").strip(); cf = str(ex.get("combinedfact") or "").strip()
            ak = str(ex.get("answerKey") or "").strip()
            ch = ex.get("choices") or {}; labels, texts = ch.get("label") or [], ch.get("text") or []
            if len(q) < 15 or len(cf) < 12 or not labels or ak not in labels or len(labels) != len(texts):
                qasc_skipped_no_ak += 1; continue
            ans_txt = str(texts[labels.index(ak)]).strip()
            opts = ", ".join(f"{l}) {t}" for l, t in zip(labels, texts))
            cf_s = cf if cf.endswith(".") else cf + "."
            c = clean_record(mk_rec(f"qasc_{i}", [{"role": "user", "content": f"{q}\\nChoices: {opts}"}, {"role": "assistant", "content": f"{ak}) {ans_txt}. {cf_s}"}], "en", "allenai_qasc", "cc-by-4.0", "explanation"))
            if c is not None: out.append(c)
        random.Random(1402).shuffle(out); out = out[:1400]
        hf_tr.extend(out)
        if INCLUDE_QASC_RAG_GROUNDING:
            _rg = []
            for _ri, _ex in enumerate(ds):
                _q = str(_ex.get("question") or "").strip(); _cf = str(_ex.get("combinedfact") or "").strip()
                _ak = str(_ex.get("answerKey") or "").strip()
                _ch = _ex.get("choices") or {}; _ls, _ts = _ch.get("label") or [], _ch.get("text") or []
                if len(_q) < 15 or len(_cf) < 12 or _ak not in _ls or len(_ls) != len(_ts): continue
                _at = str(_ts[_ls.index(_ak)]).strip()
                _ans = _cf if _cf.endswith(".") else _cf + "."
                _p = f"Retrieved reference (allenai/qasc): {_ans}\\n{_q}"
                _rc = clean_record(mk_rec(f"qasc_rag_{_ri}", [{"role": "user", "content": _p}, {"role": "assistant", "content": f"{_at}. {_ans}"}], "en", "allenai_qasc_rag_grounded", "cc-by-4.0", "rag_grounding", "en_rag_grounded"))
                if _rc is not None: _rg.append(_rc)
            random.Random(1405).shuffle(_rg); _rg = _rg[:TRAIN_CONFIG["qasc_rag_ground_n"]]
            hf_tr.extend(_rg)
            HF_FETCH_REPORT["allenai/qasc_rag_grounded"] = {"status": "OK", "rows": len(_rg), "rows_sha16": _rows_hash(_rg)}
        HF_FETCH_REPORT["allenai/qasc"] = {"status": "OK", "revision_sha": _rev, "rows_sha16": _rows_hash(out), "rows": len(out), "skipped_bad_answerKey": qasc_skipped_no_ak}
    except Exception as e:
        HF_FETCH_REPORT["allenai/qasc"] = {"status": "SKIPPED", "err": f"{type(e).__name__}: {str(e)[:120]}"}
    try:
        _rev = _hf_rev("tau/commonsense_qa")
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
        random.Random(1403).shuffle(out); out = out[:500]
        hf_tr.extend(out)
        HF_FETCH_REPORT["tau/commonsense_qa"] = {"status": "OK", "revision_sha": _rev, "rows_sha16": _rows_hash(out), "rows": len(out)}
    except Exception as e:
        HF_FETCH_REPORT["tau/commonsense_qa"] = {"status": "SKIPPED", "err": f"{type(e).__name__}: {str(e)[:120]}"}

BRUNO_PROTECTED = {
    norm_t("My dog's name is Bruno and I love mango juice."),
    norm_t("What is my dog's name?"),
    norm_t("Explain what an SSD does."),
    norm_t("Which juice do I like?"),
}
blocked_eval_last = (
    {norm_t(sc["messages"][-1]["content"]) for sc in (EN20_SUITE + INLOOP_20 + EVAL_210 + DIAG_110)}
    | {norm_t(t["user"]) for t in (STRESS_V1["turns"] + STRESS_V2["turns"] + STRESS_V3["turns"])}
    | BRUNO_PROTECTED
)
blocked_eval_last.discard("")
blocked_toksets = [tokset_t(x) for x in blocked_eval_last if len(x.split()) >= 4]

def dedup_and_block(rows, blocked_last, blocked_all=None, check_near=False):
    seen, out, dropped = set(), [], 0
    bl_all = blocked_all or set()
    for r in rows:
        lu = last_user_norm(r)
        if not lu or lu in blocked_last or (user_set(r) & bl_all):
            dropped += 1; DROP_LOG.append({"id": r.get("record_id","?"), "reason": "exact_leak_blocked"}); continue
        if check_near:
            lts = tokset_t(lu)
            if len(lts) >= 4 and any(jaccard_t(lts, bt) >= 0.75 for bt in blocked_toksets):
                dropped += 1; DROP_LOG.append({"id": r.get("record_id","?"), "reason": "near_dup_jaccard_075"}); continue
        key = norm_t(r["messages"][0]["content"]) + "||" + lu + "||" + norm_t(r["messages"][-1]["content"][:50])
        if key in seen:
            dropped += 1; continue
        seen.add(key); out.append(r)
    return out, dropped

sp_te, d_te = dedup_and_block(p8_te, blocked_eval_last)
te_u = set().union(*(user_set(r) for r in sp_te)) if sp_te else set()
sp_va, d_va = dedup_and_block(p8_va, blocked_eval_last, te_u)
va_u = set().union(*(user_set(r) for r in sp_va)) if sp_va else set()
# Offline Apache-2.0 Teacher Data Gen (Qwen/Qwen2.5-7B-Instruct 4-bit NF4 — FACT-CHECKED + 8-STAGE AUDITED, ZERO runtime use!)
TEACHER_V14_JSONL = os.path.join(DATA_WORK_DIR, "part14_teacher_verified.jsonl")
TEACHER_V14_AUDIT = os.path.join(REPORT_DIR, "part14_teacher_audit_log.jsonl")
TEACHER_V14_REPORT = {"status": "DISABLED", "rows_approved": 0}
teacher_v14_tr = []
if RUN_OFFLINE_TEACHER_DATA_GEN:
    try:
        TEACHER_V14_REPORT = p14_teacher.generate_verified_qwen_data_4bit(
            out_jsonl_path=TEACHER_V14_JSONL,
            audit_log_path=TEACHER_V14_AUDIT,
            check_spec_fn=p14_eval.check_spec,
            strip_plain_fn=strip_plain,
            bad_asst_re=BAD_ASST_RE,
            script_leak_re=SCRIPT_LEAK_RE,
            blocked_eval_last=blocked_eval_last,
            norm_fn=norm_t,
            seed=SEED,
            require_ground_truth=TEACHER_REQUIRE_GROUND_TRUTH,
        )
        if os.path.exists(TEACHER_V14_JSONL):
            for _r in load_jl(TEACHER_V14_JSONL):
                _c = clean_record(_r, allow_cliche=False, drop_spam=False)
                if _c is not None: teacher_v14_tr.append(_c)
                else: DROP_LOG.append({"id": _r.get("record_id","?"), "reason": "post_teacher_clean_drop"})
    except Exception as _te:
        TEACHER_V14_REPORT = {"status": "SKIPPED_ERROR", "err": f"{type(_te).__name__}: {str(_te)[:180]}", "rows_approved": 0}
print("[TEACHER v14 REPORT (OFFLINE DATA ONLY)]", json.dumps(TEACHER_V14_REPORT, indent=2))

sp_tr, d_tr = dedup_and_block(p8_tr + hf_tr + optin_tr + teacher_v14_tr, blocked_eval_last, te_u | va_u, check_near=True)
splits = {"train": sp_tr, "val": sp_va, "test": sp_te}

s_u = {k: (set().union(*(user_set(r) for r in rows)) if rows else set()) for k, rows in splits.items()}
tr_last = {last_user_norm(r) for r in splits["train"]}
LEAKAGE_AUDIT = {
    "train_val_overlap": len(s_u["train"] & s_u["val"]),
    "train_test_overlap": len(s_u["train"] & s_u["test"]),
    "val_test_overlap": len(s_u["val"] & s_u["test"]),
    "train_vs_all_evals_v1_v2_v3_diag110": len(tr_last & blocked_eval_last),
}
assert sum(LEAKAGE_AUDIT.values()) == 0, f"LEAKAGE DETECTED: {LEAKAGE_AUDIT}"

def _near_dup_count(rows_a, rows_b, thresh=0.75):
    tb = [tokset_t(" ".join(m["content"] for m in r["messages"] if m["role"] == "user")) for r in rows_b]
    tb = [s for s in tb if len(s) >= 4]
    hits = 0
    for r in rows_a:
        ta = tokset_t(" ".join(m["content"] for m in r["messages"] if m["role"] == "user"))
        if len(ta) >= 4 and any(jaccard_t(ta, s) >= thresh for s in tb): hits += 1
    return hits

NEAR_DUP_AUDIT = {
    "train_vs_val_jaccard_075": _near_dup_count(splits["train"], splits["val"]),
    "train_vs_test_jaccard_075": _near_dup_count(splits["train"], splits["test"]),
    "val_vs_test_jaccard_075": _near_dup_count(splits["val"], splits["test"]),
}
print("[NEAR-DUPLICATE CONVERSATION AUDIT]", NEAR_DUP_AUDIT)

SPLIT_LANG_COUNTS = {k: dict(Counter(r.get("language", "unknown") for r in rows)) for k, rows in splits.items()}
for _sk in ("train", "val", "test"):
    assert SPLIT_LANG_COUNTS[_sk].get("en", 0) > 0, f"Split {_sk} has 0 English rows!"
    assert SPLIT_LANG_COUNTS[_sk].get("roman_hinglish", 0) > 0, f"Split {_sk} has 0 Roman Hinglish rows!"
print("[SPLIT LANGUAGE COUNTS (VERIFIED NON-EMPTY)]", SPLIT_LANG_COUNTS)

# Exact token share accounting (raw unique rows!)
tok_by_role = Counter()
for r in splits["train"]:
    sup = sum(len(tokenizer.encode(m["content"] + "\\n", allow_special_tokens=False)) + 1 for m in r["messages"] if m["role"] == "assistant")
    tok_by_role[r.get("role_tag", "en_human")] += sup

DATA_STATS = {
    "splits": {k: len(v) for k, v in splits.items()},
    "dropped": {"train": d_tr, "val": d_va, "test": d_te},
    "cleaning_stats": dict(q_stats),
    "leakage_audit": LEAKAGE_AUDIT,
    "train_sources": dict(Counter(r.get("source_name") for r in splits["train"])),
    "train_roles": dict(Counter(r.get("role_tag") for r in splits["train"])),
    "supervised_tokens_by_role": dict(tok_by_role),
    "hf_fetch_report": HF_FETCH_REPORT,
    "teacher_v14_report": TEACHER_V14_REPORT,
    "pending_skills_included": INCLUDE_PENDING_SKILLS_PACK,
    "unverified_teacher_included": INCLUDE_UNVERIFIED_TEACHER_SFT,
    "scale_reality_note": "80.9M params vs Chinchilla (~1.6B pretrain tok) — SFT teaches style, grounding, formatting & abstention; broad trivia uses separate local FTS5 KB in memory_rag mode.",
    "drop_log_count": len(DROP_LOG),
}
json.dump({"stats": DATA_STATS, "drop_log_sample": DROP_LOG[:150]}, open(os.path.join(REPORT_DIR, "part14_dataset_prep_log.json"), "w", encoding="utf-8"), indent=2)
print("[DATA STATS]", json.dumps(DATA_STATS, indent=2))
print("[PRE-TRAIN TOKEN SHARE %]", {k: f"{v:,} ({100.0*v/max(1,sum(tok_by_role.values())):.1f}%)" for k, v in sorted(tok_by_role.items())})
print("[DONE] Cell 6 (Rights-Gated Dataset Prep) completed")'''

    c7 = '''# @title Cell 7 — SFT Encoding, 6-Case Deterministic Masking Unit Tests & Zero-Step Smoke Test
import math, torch, torch.nn.functional as F

def encode_sft_pair_v14(messages, tok, max_len=512):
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

def row_weight(r): return TRAIN_CONFIG["weights"].get(r.get("role_tag", "en_human"), 1.0)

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

# 6 deterministic masking unit tests (single, multi-turn, padded batch, correction, abstention, EOS)
_t_single = encode_sft_pair_v14([{"role":"user","content":"Hello?"},{"role":"assistant","content":"Hi there!"}], tokenizer)
assert _t_single is not None and tokenizer.eos_id in _t_single[1]
_t_mt = encode_sft_pair_v14([{"role":"user","content":"A"},{"role":"assistant","content":"B"},{"role":"user","content":"C"},{"role":"assistant","content":"D"}], tokenizer)
assert _t_mt is not None and _t_mt[1].count(tokenizer.eos_id) == 2
_t_corr = encode_sft_pair_v14([{"role":"user","content":"I moved to Pune."},{"role":"assistant","content":"Got Pune!"}], tokenizer)
assert _t_corr is not None and sum(1 for v in _t_corr[1] if v != -100) >= 3
_t_abs = encode_sft_pair_v14([{"role":"user","content":"My PIN?"},{"role":"assistant","content":"I don't know."}], tokenizer)
assert _t_abs is not None and tokenizer.eos_id in _t_abs[1]
_px, _py, _pw = collate_dynamic([_t_single + (1.0,), _t_mt + (1.25,)], tokenizer.pad_id, "cpu")
assert all(int(_py.reshape(-1)[i]) == -100 for i, xv in enumerate(_px.reshape(-1)) if int(xv) == tokenizer.pad_id)
print("[MASKING TESTS 6/6 PASS] single, multi-turn (2 EOS), correction, abstention, padded batch PAD=-100, EOS verified!")

def encode_pool(rows):
    out = []
    for r in rows:
        enc = encode_sft_pair_v14(r["messages"], tokenizer, TRAIN_CONFIG["seq_len"])
        if enc is not None: out.append((enc[0], enc[1], row_weight(r)))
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

def eval_inloop_20(m):
    m.eval(); passed = 0
    with torch.inference_mode(), torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=(DEVICE == "cuda")):
        torch.manual_seed(SEED)
        for sc in INLOOP_20:
            built = conv_engine_v14.build_prompt_ids(sc["messages"], tokenizer, max_new_tokens=110)
            inp = torch.tensor([built.token_ids], dtype=torch.long, device=DEVICE)
            out, _ = smart_generate_meta(m, inp, max_new_tokens=110, temperature=BASELINE_DECODING["temperature"], top_k=BASELINE_DECODING["top_k"], top_p=BASELINE_DECODING["top_p"], repetition_penalty=BASELINE_DECODING["repetition_penalty"], no_repeat_ngram_size=BASELINE_DECODING["no_repeat_ngram_size"], eos_id=tokenizer.eos_id)
            txt, _ = bmem14.strip_stop_tokens(tokenizer.decode(out[0, len(built.token_ids):].tolist()))
            if p14_eval.check_spec(txt, sc["check"])[0]: passed += 1
    m.train(); return passed

val_en_enc = encode_pool([r for r in splits["val"] if r.get("language") != "roman_hinglish"])
val_hi_enc = encode_pool([r for r in splits["val"] if r.get("language") == "roman_hinglish"])
print(f"[VAL POOLS] val_en={len(val_en_enc)} | val_hi={len(val_hi_enc)}")

sm_rows = splits["train"][:2]
sm_batch = [encode_sft_pair_v14(r["messages"], tokenizer, 512) + (row_weight(r),) for r in sm_rows]
tx, ty, tw = collate_dynamic(sm_batch, tokenizer.pad_id, DEVICE)
model.to(DEVICE).train()
if DEVICE == "cuda": torch.cuda.reset_peak_memory_stats()
with torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=(DEVICE == "cuda")):
    lg, _ = model(tx); sl = per_example_weighted_loss(lg, ty, tw)
assert torch.isfinite(sl)
sl.backward()
sgn = float(torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0).item())
model.zero_grad(set_to_none=True)
BASE_BAL, BASE_VAL_EN, BASE_VAL_HI = eval_val_en_hi(model, val_en_enc, val_hi_enc)
BASE_INLOOP = eval_inloop_20(model)
print(f"[SMOKE PASS] loss={sl.item():.4f} gn={sgn:.3f} | [PARENT BASELINE] bal={BASE_BAL:.4f} en={BASE_VAL_EN:.4f} hi={BASE_VAL_HI:.4f} inloop={BASE_INLOOP}/20")
print("[DONE] Cell 7 (Masking Tests & Smoke Test) completed")'''

    c8 = '''# @title Cell 8 — Optional Controlled CPT Ablation (DEFAULT OFF; Fixes Replay Ratio & Strict Both-Lang Rollback)
import math, random, re, time, torch

CPT_REPORT = {"status": "SKIPPED_DEFAULT_OFF", "reason": "Part 13 FineWeb-Edu CPT worsened BOTH val_en (2.4194->2.4265) and val_hi (3.9164->3.9453). Set RUN_CPT_ABLATION=True only for explicit ablation."}
if RUN_MODE == "TRAIN" and RUN_TRAINING and RUN_CPT_ABLATION and DEVICE == "cuda":
    try:
        from datasets import load_dataset
        cc = TRAIN_CONFIG["cpt"]
        stream = load_dataset("HuggingFaceFW/fineweb-edu", name="sample-10BT", split="train", streaming=True)
        toks = []; docs = 0
        for ex in stream:
            if int(ex.get("int_score", 0)) < 3: continue
            txt = str(ex.get("text") or "").strip()
            if len(txt) < 200 or re.search(r"[^\\x00-\\x7F\\u2013\\u2014\\u2018\\u2019\\u201C\\u201D]", txt[:400]): continue
            toks.extend(tokenizer.encode(txt[:2800], allow_special_tokens=False) + [tokenizer.eos_id]); docs += 1
            if docs >= cc["max_docs"] or len(toks) >= (cc["max_blocks"] * cc["block_len"]): break
        bl = cc["block_len"]
        blocks = [toks[i:i+bl+1] for i in range(0, len(toks) - bl - 1, bl)][:cc["max_blocks"]]
        rep_blocks = [enc for r in random.Random(1499).sample(splits["train"], min(len(splits["train"]), 500)) if (enc := encode_sft_pair_v14(r["messages"], tokenizer, bl)) is not None and len(enc[0]) >= 32]
        pre_sd = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
        opt_c = build_adamw_grouped(model, cc["lr"], TRAIN_CONFIG["weight_decay"])
        scaler_c = torch.amp.GradScaler("cuda", enabled=USE_FP16)
        mb_c, ga_c = cc["micro_bs"], cc["grad_accum"]
        total_c = max(1, len(blocks) // (mb_c * ga_c))
        rng_c = random.Random(1500); rng_c.shuffle(blocks); ptr = 0; model.train()
        for st in range(1, total_c + 1):
            opt_c.zero_grad(set_to_none=True)
            for _ in range(ga_c):
                # Fixed Part 13 replay bug: stochastic replay matching exact replay_frac=0.20!
                if rep_blocks and rng_c.random() < cc["replay_frac"]:
                    rb = [rng_c.choice(rep_blocks) + (1.0,) for _ in range(mb_c)]
                    xb, yb, wb = collate_dynamic(rb, tokenizer.pad_id, DEVICE)
                    with torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=True):
                        lg, _ = model(xb); loss = per_example_weighted_loss(lg, yb, wb)
                else:
                    if ptr + mb_c > len(blocks): rng_c.shuffle(blocks); ptr = 0
                    bt = torch.tensor(blocks[ptr:ptr+mb_c], dtype=torch.long, device=DEVICE); ptr += mb_c
                    with torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=True):
                        _, loss = model(bt[:, :-1], bt[:, 1:])
                scaler_c.scale(loss / ga_c).backward()
            scaler_c.unscale_(opt_c); torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            old_sc = scaler_c.get_scale(); scaler_c.step(opt_c); scaler_c.update()
            if not USE_FP16 or scaler_c.get_scale() >= old_sc: CPT_STEPS_EXECUTED += 1
        post_bal, post_en, post_hi = eval_val_en_hi(model, val_en_enc, val_hi_enc)
        # Strict BOTH-language improvement gate (never accept regression like P13!)
        if not (math.isfinite(post_en) and math.isfinite(post_hi) and post_en < BASE_VAL_EN and post_hi <= BASE_VAL_HI):
            model.load_state_dict({k: v.to(DEVICE) for k, v in pre_sd.items()}, strict=True)
            CPT_REPORT = {"status": "ROLLED_BACK_STRICT_GATE", "pre_en": round(BASE_VAL_EN,4), "post_en": round(post_en,4), "pre_hi": round(BASE_VAL_HI,4), "post_hi": round(post_hi,4), "steps": CPT_STEPS_EXECUTED}
        else:
            CPT_REPORT = {"status": "ACCEPTED_BOTH_LANG_OK", "pre_en": round(BASE_VAL_EN,4), "post_en": round(post_en,4), "pre_hi": round(BASE_VAL_HI,4), "post_hi": round(post_hi,4), "steps": CPT_STEPS_EXECUTED}
            BASE_BAL, BASE_VAL_EN, BASE_VAL_HI = post_bal, post_en, post_hi
        del pre_sd, opt_c
    except Exception as e:
        CPT_REPORT = {"status": "SKIPPED_ERROR", "err": f"{type(e).__name__}: {str(e)[:150]}"}
print("[CPT REPORT]", CPT_REPORT)
print("[DONE] Cell 8 (Optional CPT Ablation) completed")'''

    c9 = '''# @title Cell 9 — Controlled Approved-Only SFT Training (Gentle LR, Multi-Turn Upsample & Dual Guard)
import json, math, os, random, time, torch

TRAINING_HISTORY = []
BEST_VAL_PATH = os.path.join(CKPT_DIR, "best_val_loss.pt")
BEST_SKILLS_PATH = os.path.join(CKPT_DIR, "best_skills.pt")

def make_stage_pool_v14(rows, seed=42):
    rng = random.Random(seed)
    mt = [r for r in rows if r.get("role_tag") == "en_multiturn"]
    rg = [r for r in rows if r.get("role_tag") == "en_rag_grounded"]
    en_h = [r for r in rows if r.get("role_tag") == "en_human"]
    hi_h = [r for r in rows if r.get("role_tag") == "hi_retention"]
    tv = [r for r in rows if r.get("role_tag") in ("teacher_verified_en", "teacher_verified_hi")]
    optin = [r for r in rows if r.get("role_tag") in ("skill_pending_optin", "teacher_optin")]
    rng.shuffle(hi_h)
    hi_cap = TRAIN_CONFIG["hi_retention_cap"]
    hi_sel = hi_h if hi_cap is None else hi_h[:hi_cap]
    pool = en_h + rg + (mt * TRAIN_CONFIG["multiturn_upsample"]) + (hi_sel * TRAIN_CONFIG["hi_upsample"]) + (tv * TRAIN_CONFIG["teacher_rep"]) + optin
    rng.shuffle(pool); return pool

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
    mb, ga = TRAIN_CONFIG["micro_bs"], TRAIN_CONFIG["grad_accum"]; eff_bs = mb * ga
    en_loss_cap = BASE_VAL_EN + math.log(TRAIN_CONFIG["max_en_ppl_regression_ratio"])
    hi_loss_cap = BASE_VAL_HI + math.log(TRAIN_CONFIG["max_hi_ppl_regression_ratio"])
    cfg_d = {"vocab_size": model.cfg.vocab_size, "block_size": model.cfg.block_size, "n_layer": model.cfg.n_layer, "n_head": model.cfg.n_head, "n_kv_head": model.cfg.n_kv_head, "n_embd": model.cfg.n_embd, "dropout": model.cfg.dropout}

    best_val_bal = float("inf"); best_skill_score = -1; best_skill_bal = float("inf")
    start_s = start_step = 0
    resumed = ckpt_mgr.load_verified_resume()
    if resumed is not None:
        r_ck, r_meta = resumed
        model.load_state_dict(r_ck["model"], strict=True); opt.load_state_dict(r_ck["opt"])
        if USE_FP16 and "scaler" in r_ck: scaler.load_state_dict(r_ck["scaler"])
        OPTIMIZER_STEPS_EXECUTED = int(r_meta.get("global_step", 0))
        start_s = int(r_meta.get("stage_idx", 0)); start_step = int(r_meta.get("step_in_stage", 0))
        best_val_bal = float(r_meta.get("best_val", float("inf"))); best_skill_score = int(r_meta.get("best_skill_score", -1))

    for s_idx, scfg in enumerate(TRAIN_CONFIG["stages"]):
        sn = scfg["name"]
        if s_idx < start_s: continue
        pool = encode_pool(make_stage_pool_v14(splits["train"], seed=1400 + s_idx))
        total_steps = max(1, int(math.ceil((len(pool) * scfg["epochs"]) / eff_bs)))
        peak_lr = scfg["lr_v4"] if PARENT_MODE == "V4_33M_WARMSTART" else scfg["lr_p"]
        warm_steps = max(1, int(total_steps * TRAIN_CONFIG["warmup_frac"]))
        print(f"\\n=== {sn} | convs={len(pool)} | epochs={scfg['epochs']} | steps={total_steps} | warm={warm_steps} | peak_lr={peak_lr:.2e} ===")
        rng_b = random.Random(1410 + s_idx)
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
                xb, yb, wb = collate_dynamic(chunks[ptr], tokenizer.pad_id, DEVICE); ptr += 1
                nonpad_toks += int((xb != tokenizer.pad_id).sum().item())
                with torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=True):
                    lg, _ = model(xb); loss = per_example_weighted_loss(lg, yb, wb)
                assert torch.isfinite(loss), f"Non-finite loss at step {step_i}!"
                scaler.scale(loss / ga).backward(); st_loss += float(loss.item()) / ga
            scaler.unscale_(opt)
            gn = float(torch.nn.utils.clip_grad_norm_(model.parameters(), TRAIN_CONFIG["grad_clip"]).item())
            old_sc = scaler.get_scale(); scaler.step(opt); scaler.update()
            if not USE_FP16 or scaler.get_scale() >= old_sc: OPTIMIZER_STEPS_EXECUTED += 1

            if step_i % TRAIN_CONFIG["eval_every_steps"] == 0 or step_i == total_steps:
                vbal, ven, vhi = eval_val_en_hi(model, val_en_enc, val_hi_enc, bs=mb)
                il_pass = eval_inloop_20(model)
                el = max(1e-3, time.time() - t0); tps = nonpad_toks / el
                vram = torch.cuda.memory_allocated() / 1e9 if DEVICE == "cuda" else 0.0
                TRAINING_HISTORY.append({"stage": sn, "step": step_i, "global_step": OPTIMIZER_STEPS_EXECUTED, "lr": cur_lr, "train_loss": round(st_loss, 4), "val_bal": round(vbal, 4), "val_en": round(ven, 4), "val_hi": round(vhi, 4), "inloop_20": il_pass, "grad_norm": round(gn, 3), "nonpad_tps": round(tps, 1)})
                print(f"[{sn}] {step_i:3d}/{total_steps} | lr {cur_lr:.2e} | tr {st_loss:.3f} | bal {vbal:.4f} (en {ven:.3f}/hi {vhi:.3f}) | INLOOP {il_pass:2d}/20 | gn {gn:.2f} | {tps:,.0f} tok/s | VRAM {vram:.1f}G", flush=True)
                ms_cpu = {k: v.detach().cpu() for k, v in model.state_dict().items()}
                ckpt_mgr.save_weights_role("latest", ms_cpu, cfg_d, OPTIMIZER_STEPS_EXECUTED, vbal, sn, {"val_en": ven, "val_hi": vhi, "inloop_20": il_pass})
                if vbal < best_val_bal and step_i >= warm_steps:
                    best_val_bal = vbal
                    _atomic_save_simple(BEST_VAL_PATH, ms_cpu, cfg_d, {"run_id": RUN_ID, "stage": sn, "step": OPTIMIZER_STEPS_EXECUTED, "val_loss": vbal, "val_en": ven, "val_hi": vhi, "inloop_20": il_pass})
                ppl_ok = (ven <= en_loss_cap and vhi <= hi_loss_cap)
                if ppl_ok and step_i >= warm_steps and (il_pass > best_skill_score or (il_pass == best_skill_score and vbal < best_skill_bal)):
                    best_skill_score = il_pass; best_skill_bal = vbal; no_imp = 0
                    _atomic_save_simple(BEST_SKILLS_PATH, ms_cpu, cfg_d, {"run_id": RUN_ID, "stage": sn, "step": OPTIMIZER_STEPS_EXECUTED, "val_loss": vbal, "val_en": ven, "val_hi": vhi, "inloop_20": il_pass})
                    _atomic_save_simple(ckpt_mgr.paths["best"], ms_cpu, cfg_d, {"run_id": RUN_ID, "stage": sn, "step": OPTIMIZER_STEPS_EXECUTED, "val_loss": vbal, "val_en": ven, "val_hi": vhi, "inloop_20": il_pass})
                    print(f"  -> NEW BEST_SKILLS saved! INLOOP={il_pass}/20 | en={ven:.4f} (cap {en_loss_cap:.4f}) | hi={vhi:.4f} (cap {hi_loss_cap:.4f})")
                else:
                    no_imp += 1
                ckpt_mgr.save_resume_bundle(ms_cpu, opt.state_dict(), scaler.state_dict() if USE_FP16 else None, cfg_d,
                                            {"global_step": OPTIMIZER_STEPS_EXECUTED, "stage": sn, "stage_idx": s_idx, "step_in_stage": step_i, "best_val": best_val_bal, "best_skill_score": best_skill_score})
                monitor.update(stage=sn, step=step_i, total=total_steps, loss=st_loss, val_en=ven, val_hi=vhi, inloop=il_pass, tps=tps, vram_gb=vram, status="Running")
                if no_imp >= TRAIN_CONFIG["early_stop_patience"]:
                    print(f"  [EARLY STOP] {sn} after {no_imp} evals without improvement."); break
        start_step = 0
    json.dump(TRAINING_HISTORY, open(os.path.join(REPORT_DIR, "part14_training_history.json"), "w", encoding="utf-8"), indent=2)

SFT_SELECTED_PATH = BEST_SKILLS_PATH if os.path.exists(BEST_SKILLS_PATH) else (BEST_VAL_PATH if os.path.exists(BEST_VAL_PATH) else ckpt_mgr.paths["latest"])
print(f"[OPTIMIZER_STEPS_EXECUTED] {OPTIMIZER_STEPS_EXECUTED} | SFT_SELECTED={SFT_SELECTED_PATH if os.path.exists(SFT_SELECTED_PATH) else 'NONE'}")
print("[DONE] Cell 9 (Controlled Approved-Only SFT) completed")'''

    c10 = '''# @title Cell 10 — Optional Gated DPO (DEFAULT OFF — Part 13 98-Pair DPO Regressed INLOOP & 36-Turn!)
DPO_REPORT = {
    "status": "SKIPPED_DEFAULT_OFF",
    "reason": "Part 13 98-pair DPO degraded INLOOP-20 (7->5/20), val_en (2.447->2.451), and shrank replies on 36-turn v1 (5/36). Re-enable only after building verified, diverse, long-form preference data.",
}
print("[DPO REPORT]", DPO_REPORT)
print("[DONE] Cell 10 (Optional Gated DPO) completed")'''

    c11 = '''# @title Cell 11 — Fair Benchmark Comparison (Unambiguous Metrics; raw vs memory vs memory_rag SEPARATE!)
import json, math, os, time, torch

def run_suite_gen(m, scenarios, label, mode="raw_baseline"):
    torch.manual_seed(SEED)
    if torch.cuda.is_available(): torch.cuda.manual_seed_all(SEED)
    t0 = time.time(); outs = []; n = len(scenarios)
    gen_cb = make_gen_cb(m)
    with torch.inference_mode(), torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=(DEVICE == "cuda")):
        for i, sc in enumerate(scenarios, 1):
            sess = bmem14.ChatSessionV14(
                engine=conv_engine_v14, tokenizer=tokenizer, generate_fn=gen_cb,
                decoding=dict(BASELINE_DECODING), mode=mode,
                retriever=(LOCAL_RAG if mode == "memory_rag" else None),
            )
            # Replay any prior turns cleanly into memory (user-only!) & history
            for prior in sc["messages"][:-1]:
                sess.history.append({"role": prior["role"], "content": prior["content"]})
                if mode in ("memory", "memory_rag") and prior["role"] == "user":
                    sess.memory.ingest_user_turn(prior["content"], len(sess.history))
            rec = sess.send(sc["messages"][-1]["content"], turn_id=sc["id"])
            outs.append(rec["assistant"])
            if i % 25 == 0 or i == n:
                dt = max(1e-3, time.time() - t0)
                print(f"  [{label}/{mode}] {i:3d}/{n} | {dt:5.1f}s | ETA {(dt/i)*(n-i):5.1f}s", flush=True)
    return outs

def test_ppl(m, rows):
    if not rows: return None
    tot_l = 0.0; tot_t = 0
    with torch.inference_mode(), torch.amp.autocast(device_type="cuda", dtype=AMP_DTYPE, enabled=(DEVICE == "cuda")):
        for r in rows:
            enc = encode_sft_pair_v14(r["messages"], tokenizer, 512)
            if enc is None: continue
            xb = torch.tensor([enc[0]], dtype=torch.long, device=DEVICE); yb = torch.tensor([enc[1]], dtype=torch.long, device=DEVICE)
            _, l = m(xb, yb); nt = int((yb != -100).sum().item())
            if nt > 0 and torch.isfinite(l): tot_l += float(l.item()) * nt; tot_t += nt
    return round(math.exp(min(tot_l / tot_t, 20.0)), 2) if tot_t else None

COMPARE_TARGETS = []
for k in ("part9_best", "part11_best", "part12_sft_best", "part12_dpo", "part13_sft_best", "part13_dpo"):
    if k in FOUND_80M and os.path.exists(FOUND_80M[k]): COMPARE_TARGETS.append((k, FOUND_80M[k]))
_seen_p14_shas = set()
for _lbl14, _p14 in [("part14_best_skills", BEST_SKILLS_PATH), ("part14_best_val_loss", BEST_VAL_PATH)]:
    if os.path.exists(_p14):
        _sh = p9_cm.sha256_file(_p14)
        if _sh not in _seen_p14_shas:
            _seen_p14_shas.add(_sh); COMPARE_TARGETS.append((_lbl14, _p14))
if not _seen_p14_shas and os.path.exists(SFT_SELECTED_PATH):
    COMPARE_TARGETS.append(("part14_sft_best", SFT_SELECTED_PATH))

en_test_rows = [r for r in splits["test"] if r.get("language") != "roman_hinglish"]
hi_test_rows = [r for r in splits["test"] if r.get("language") == "roman_hinglish"]
BENCH_RAW_EN20 = {}; BENCH_RAW_INLOOP = {}; BENCH_RAW_210 = {}; BENCH_RAW_DIAG110 = {}; BENCH_APP_MODES = {}; PPL_TABLE = {}

for lbl, path in COMPARE_TARGETS:
    ck = torch.load(path, map_location="cpu", weights_only=True)
    em = BhonduLLM(ModelConfig(**ck["config"])).to(DEVICE).eval()
    em.load_state_dict(ck["model"], strict=True)
    ep = test_ppl(em, en_test_rows); hp = test_ppl(em, hi_test_rows)
    PPL_TABLE[lbl] = {"en_ppl": ep, "hi_ppl": hp, "sha256": p9_cm.sha256_file(path)[:16]}
    r20 = p14_eval.evaluate_scenarios(lbl, EN20_SUITE, run_suite_gen(em, EN20_SUITE, f"{lbl}/EN20", "raw_baseline"))
    ril = p14_eval.evaluate_scenarios(lbl, INLOOP_20, run_suite_gen(em, INLOOP_20, f"{lbl}/INLOOP20", "raw_baseline"))
    BENCH_RAW_EN20[lbl] = r20; BENCH_RAW_INLOOP[lbl] = ril
    print(p14_eval.format_report_card(r20, "PART 14 STRICT EN-20 (RAW BASE ONLY)", en_ppl=ep, hi_ppl=hp))
    print(f"  -> INLOOP-20 (RAW): {ril['auto_passes']}/20 ({ril['auto_pass_rate_pct']}%)")
    run_full = EVAL_ALL_OLD_ON_FULL_SUITES or lbl in ("part9_best", "part13_sft_best", "part13_dpo", "part14_best_skills", "part14_best_val_loss", "part14_sft_best")
    if run_full:
        r210 = p14_eval.evaluate_scenarios(lbl, EVAL_210, run_suite_gen(em, EVAL_210, f"{lbl}/EVAL210", "raw_baseline"), apply_p14_en20_fixes=False)
        rd110 = p14_eval.evaluate_scenarios(lbl, DIAG_110, run_suite_gen(em, DIAG_110, f"{lbl}/DIAG110", "raw_baseline"), apply_p14_en20_fixes=False)
        BENCH_RAW_210[lbl] = r210; BENCH_RAW_DIAG110[lbl] = rd110
        print(p14_eval.format_report_card(r210, "EVAL-210 (RAW BASE ONLY)"))
        print(p14_eval.format_report_card(rd110, "PART 14 DIAG-110 (RAW BASE ONLY)"))
    if lbl in ("part14_best_skills", "part14_best_val_loss", "part14_sft_best", "part13_dpo"):
        # Transparently evaluate repaired application-layer modes SEPARATELY!
        for _mode in ("memory", "memory_rag"):
            _rm_en = p14_eval.evaluate_scenarios(f"{lbl}+{_mode}", EN20_SUITE, run_suite_gen(em, EN20_SUITE, f"{lbl}/EN20", _mode))
            _rm_dg = p14_eval.evaluate_scenarios(f"{lbl}+{_mode}", DIAG_110, run_suite_gen(em, DIAG_110, f"{lbl}/DIAG110", _mode), apply_p14_en20_fixes=False)
            BENCH_APP_MODES[f"{lbl}__{_mode}"] = {"en20": _rm_en["auto_passes"], "diag110_auto": _rm_dg["auto_passes"], "diag110_total": _rm_dg["auto_scored_total"], "halluc_fail_en20": _rm_en["hallucination_failures"], "abst_en20": f"{_rm_en['abstention_passes']}/{_rm_en['abstention_total']}"}
            print(f"  [SEPARATE APP LAYER: {lbl} + {_mode}] EN20={_rm_en['auto_passes']}/20 | DIAG110={_rm_dg['auto_passes']}/{_rm_dg['auto_scored_total']}")
    del em
    if DEVICE == "cuda": torch.cuda.empty_cache()

json.dump({
    "decoding": BASELINE_DECODING, "ppl": PPL_TABLE,
    "raw_en20": {k: {kk: vv for kk, vv in v.items() if kk != "per_id"} for k, v in BENCH_RAW_EN20.items()},
    "raw_inloop20": {k: {kk: vv for kk, vv in v.items() if kk != "per_id"} for k, v in BENCH_RAW_INLOOP.items()},
    "raw_eval210": {k: {kk: vv for kk, vv in v.items() if kk != "per_id"} for k, v in BENCH_RAW_210.items()},
    "raw_diag110": {k: {kk: vv for kk, vv in v.items() if kk != "per_id"} for k, v in BENCH_RAW_DIAG110.items()},
    "app_layer_separate_results": BENCH_APP_MODES,
}, open(os.path.join(REPORT_DIR, "part14_benchmark_results.json"), "w", encoding="utf-8"), indent=2)
print("[DONE] Cell 11 (Fair Benchmark Comparison) completed")'''

    c12 = '''# @title Cell 12 — Candidate Selection & Release-Gate Check (Never Selects on EN-20/Loss/DPO Alone!)
import json, os, shutil

def _rank_raw(lbl):
    d110 = BENCH_RAW_DIAG110[lbl]["auto_passes"] if lbl in BENCH_RAW_DIAG110 else -1
    e210 = BENCH_RAW_210[lbl]["auto_passes"] if lbl in BENCH_RAW_210 else -1
    return (d110, e210, BENCH_RAW_INLOOP[lbl]["auto_passes"], -BENCH_RAW_EN20[lbl]["hallucination_failures"], -(PPL_TABLE[lbl]["en_ppl"] or 999))

SELECTED_FINAL_LABEL = max(BENCH_RAW_EN20.keys(), key=_rank_raw)
SELECTED_FINAL_PATH = dict(COMPARE_TARGETS)[SELECTED_FINAL_LABEL]

def promote_to_final(from_path=None):
    """EXPLICIT MANUAL PROMOTION ONLY — run only after verifying BOTH Stress-Test v1 & v2 varied!"""
    src = from_path or SELECTED_FINAL_PATH
    assert os.path.exists(src), f"Missing: {src}"
    tmp = ckpt_mgr.paths["final"] + ".tmp"
    shutil.copy2(src, tmp); os.replace(tmp, ckpt_mgr.paths["final"])
    ent = {"role": "final", "promoted_from": src, "sha256": p9_cm.sha256_file(ckpt_mgr.paths["final"]), "bytes": os.path.getsize(ckpt_mgr.paths["final"])}
    json.dump(ent, open(os.path.join(CKPT_DIR, "final_promotion_manifest.json"), "w", encoding="utf-8"), indent=2)
    print("[PROMOTED FINAL]", ent); return ent

print(f"[RAW BASE CANDIDATE SELECTED FOR FINAL CELL 14] {SELECTED_FINAL_LABEL} -> {SELECTED_FINAL_PATH}")
print("[APP-LAYER SEPARATE SUMMARY]", json.dumps(BENCH_APP_MODES, indent=2))
print("[RELEASE NOTE] Final release gate (>=27/36 + critical categories) is evaluated in Cell 14 on BOTH v1 & v2 varied!")
print("[DONE] Cell 12 (Candidate Selection & Release-Gate Check) completed")'''

    c13 = '''# @title Cell 13 — Export, Verification & Private HF Backup
import json, os, zipfile
from IPython.display import FileLink, display

candidates = [
    ("best_skills.pt", BEST_SKILLS_PATH),
    ("best_val_loss.pt", BEST_VAL_PATH),
    ("sft_best.pt", ckpt_mgr.paths["best"]),
    ("sft_latest.pt", ckpt_mgr.paths["latest"]),
    ("resume.pt", ckpt_mgr.paths["resume"]),
    ("resume_meta.json", ckpt_mgr.paths["resume_meta"]),
    ("checkpoint_manifest.json", ckpt_mgr.paths["manifest"]),
    ("baseline_ablation", os.path.join(REPORT_DIR, "part14_baseline_ablation.json")),
    ("dataset_prep_log", os.path.join(REPORT_DIR, "part14_dataset_prep_log.json")),
    ("teacher_verified", TEACHER_V14_JSONL),
    ("teacher_audit_log", TEACHER_V14_AUDIT),
    ("training_history", os.path.join(REPORT_DIR, "part14_training_history.json")),
    ("benchmark_results", os.path.join(REPORT_DIR, "part14_benchmark_results.json")),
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
with zipfile.ZipFile(zip_path, "r") as zf: assert zf.testzip() is None, "ZIP corrupt!"

HF_BACKUP_STATUS = "DISABLED"
if ENABLE_PRIVATE_HF_BACKUP and HF_BACKUP_REPO_ID.strip():
    try:
        from huggingface_hub import HfApi
        tok_v = os.environ.get("HF_TOKEN"); assert tok_v, "HF_TOKEN not loaded in Cell 1!"
        api = HfApi(token=tok_v); info = api.repo_info(HF_BACKUP_REPO_ID, repo_type="model")
        if not getattr(info, "private", False): raise RuntimeError("REFUSING PUBLIC REPO!")
        up = [(l, p) for l, p in existing if os.path.basename(p) != "resume.pt"]
        for l, p in up:
            api.upload_file(path_or_fileobj=p, path_in_repo=f"{RUN_ID}/{os.path.basename(p)}", repo_id=HF_BACKUP_REPO_ID, repo_type="model")
        HF_BACKUP_STATUS = f"UPLOADED_{len(up)}_FILES_TO_PRIVATE_{HF_BACKUP_REPO_ID}/{RUN_ID}"
        print(f"[PRIVATE HF BACKUP OK] {HF_BACKUP_STATUS}")
    except Exception as e:
        HF_BACKUP_STATUS = f"FAILED_{type(e).__name__}"
        print(f"[HF BACKUP FAILED — local files intact] {type(e).__name__}: {str(e)[:160]}")

EXEC_SUMMARY = {
    "code_version": CODE_VERSION, "run_id": RUN_ID,
    "parent_mode": PARENT_MODE, "parent_sha256": PARENT_SHA,
    "selected_raw_model": SELECTED_FINAL_LABEL,
    "optimizer_steps": OPTIMIZER_STEPS_EXECUTED,
    "cpt_status": CPT_REPORT["status"],
    "dpo_status": DPO_REPORT["status"],
    "pending_skills_included": INCLUDE_PENDING_SKILLS_PACK,
    "unverified_teacher_included": INCLUDE_UNVERIFIED_TEACHER_SFT,
    "kv_cache_verified": KV_CACHE_VERIFIED,
    "hf_backup_status": HF_BACKUP_STATUS,
    "release_status": "PENDING_CELL14_STRESS_TESTS",
}
json.dump(EXEC_SUMMARY, open(os.path.join(REPORT_DIR, "part14_execution_summary.json"), "w", encoding="utf-8"), indent=2)
print(json.dumps(EXEC_SUMMARY, indent=2))
print("[DONE] Cell 13 (Export & Backup) completed — Proceed to FINAL CELL 14!")'''

    # FINAL CELL 14 — NOTHING MAY BE ADDED AFTER THIS CELL!
    c14 = '''# @title Cell 14 (FINAL CELL) — BHONDU 36-TURN STRESS TEST v1 + v2 + v3 UNSEEN + POST-TEST BACKUP + Interactive Chat
import json, os, torch, zipfile
from datetime import datetime, timezone

CHECKPOINT_PATH_OVERRIDE = None
STRESS_MODE = "memory_rag"            # Always reports raw_baseline alongside so nothing is hidden!
RUN_STRESS_V1 = True
RUN_STRESS_V2_VARIED = True
RUN_STRESS_V3_UNSEEN = True
START_INTERACTIVE_CHAT = False

_target_ckpt = CHECKPOINT_PATH_OVERRIDE or SELECTED_FINAL_PATH
assert os.path.exists(_target_ckpt), f"Checkpoint not found: {_target_ckpt}"
_target_sha = p9_cm.sha256_file(_target_ckpt)
_ck_st = torch.load(_target_ckpt, map_location="cpu", weights_only=True)
_st_model = BhonduLLM(ModelConfig(**_ck_st["config"])).to(DEVICE).eval()
_st_model.load_state_dict(_ck_st["model"], strict=True)

print("=" * 88)
print(f"BHONDU PART 14 FINAL VALIDATION | CKPT={os.path.basename(_target_ckpt)} ({_target_sha[:16]}...) | TOK={TOKENIZER_SHA256[:16]}...")
print(f"MODES: raw_baseline (base weights ONLY) + {STRESS_MODE} (app layer SEPARATE!)")
print("=" * 88)

def _run_and_save(proto, mode_name):
    ev, tr = run_stress_mode(_st_model, proto, mode_name)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    jp = os.path.join(TRANSCRIPT_DIR, f"{proto['protocol_id']}_{_target_sha[:8]}_{mode_name}_{stamp}.json")
    json.dump({"protocol_id": proto["protocol_id"], "mode": mode_name, "checkpoint_sha256": _target_sha, "tokenizer_sha256": TOKENIZER_SHA256, "code_version": CODE_VERSION, "evaluation": ev, "transcript": tr}, open(jp, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print(f"\\n--- {proto['protocol_id']} | MODE={mode_name} ---")
    for r, o in zip(tr, ev["per_turn_observations"]):
        mark = "PASS" if o["objective_pass"] else f"FAIL({','.join(o['failure_reasons'][:2])})"
        print(f"  [{r['turn_id']}] {mark:28s} | U: {r['user'][:70]} | A: {r['assistant'][:95]}")
        if r["memory_note"] or r["rag_sources"] or r.get("abstention_guard_triggered"):
            print(f"         (mem={bool(r['memory_note'])} abst_guard={r.get('abstention_guard_triggered',False)} rag={r['rag_sources']} stale_skip={r['stale_assistant_turns_skipped']} drop={r['dropped_turns']})")
    print(f"  => SCORE: {ev['objective_passes']}/{ev['turns_evaluated']} ({ev['objective_pass_rate_pct']}%) | stale_repeats={ev['stale_repeat_count']} | self_ratings={ev['self_rating_hits']}")
    print(f"  => RELEASE GATES: {ev['release_gates']} | ALL_PASSED={ev['all_release_gates_passed']}")
    print(f"  => TRANSCRIPT SAVED: {jp}")
    return ev, jp

_final_results = {}; _saved_transcripts = []
for _flag, _key, _proto in [(RUN_STRESS_V1, "v1", STRESS_V1), (RUN_STRESS_V2_VARIED, "v2", STRESS_V2), (RUN_STRESS_V3_UNSEEN, "v3", STRESS_V3)]:
    if not _flag: continue
    _ev_r, _jp_r = _run_and_save(_proto, "raw_baseline")
    _final_results[f"{_key}_raw"] = _ev_r; _saved_transcripts.append(_jp_r)
    if STRESS_MODE != "raw_baseline":
        _ev_a, _jp_a = _run_and_save(_proto, STRESS_MODE)
        _final_results[f"{_key}_{STRESS_MODE}"] = _ev_a; _saved_transcripts.append(_jp_a)

_raw_ok = all(v.get("all_release_gates_passed", False) for k, v in _final_results.items() if k.endswith("_raw"))
_app_ok = all(v.get("all_release_gates_passed", False) for k, v in _final_results.items() if not k.endswith("_raw"))
_post_status = {
    "code_version": CODE_VERSION, "run_id": RUN_ID,
    "checkpoint_sha256": _target_sha, "tokenizer_sha256": TOKENIZER_SHA256,
    "raw_base_ready": _raw_ok, f"app_layer_{STRESS_MODE}_ready": _app_ok,
    "scores": {k: f"{v['objective_passes']}/{v['turns_evaluated']} (gates={v['all_release_gates_passed']})" for k, v in _final_results.items()},
    "human_review": "PENDING",
}
_post_json = os.path.join(REPORT_DIR, "part14_post_stress_release_status.json")
json.dump(_post_status, open(_post_json, "w", encoding="utf-8"), indent=2)

_post_zip = os.path.join(WORK_DIR, f"{RUN_ID}_post_stress_transcripts.zip")
with zipfile.ZipFile(_post_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    zf.write(_post_json, arcname="part14_post_stress_release_status.json")
    for _tp in _saved_transcripts:
        if os.path.exists(_tp): zf.write(_tp, arcname=f"transcripts/{os.path.basename(_tp)}")
with zipfile.ZipFile(_post_zip, "r") as zf: assert zf.testzip() is None, "Post-test ZIP corrupt!"

if ENABLE_PRIVATE_HF_BACKUP and HF_BACKUP_REPO_ID.strip() and os.environ.get("HF_TOKEN"):
    try:
        from huggingface_hub import HfApi
        _api_p = HfApi(token=os.environ.get("HF_TOKEN"))
        if getattr(_api_p.repo_info(HF_BACKUP_REPO_ID, repo_type="model"), "private", False):
            _api_p.upload_file(path_or_fileobj=_post_json, path_in_repo=f"{RUN_ID}/part14_post_stress_release_status.json", repo_id=HF_BACKUP_REPO_ID, repo_type="model")
            _api_p.upload_file(path_or_fileobj=_post_zip, path_in_repo=f"{RUN_ID}/{os.path.basename(_post_zip)}", repo_id=HF_BACKUP_REPO_ID, repo_type="model")
            print(f"[POST-STRESS HF BACKUP OK] {HF_BACKUP_REPO_ID}/{RUN_ID}")
    except Exception as _pe:
        print(f"[POST-STRESS HF BACKUP FAILED — local zip intact] {type(_pe).__name__}: {str(_pe)[:120]}")

print("\\n" + "=" * 88)
print(f"[FINAL HONEST RELEASE STATUS] RAW_BASE_READY={_raw_ok} | APP_LAYER_{STRESS_MODE.upper()}_READY={_app_ok} | HUMAN_REVIEW=PENDING")
print(json.dumps(_post_status["scores"], indent=2))
print("=" * 88)

if START_INTERACTIVE_CHAT:
    print(f"\\n[INTERACTIVE CHAT | mode={STRESS_MODE}] Type 'exit' to quit, 'reset' to clear history.")
    _isess = bmem14.ChatSessionV14(conv_engine_v14, tokenizer, make_gen_cb(_st_model), dict(BASELINE_DECODING), mode=STRESS_MODE, retriever=(LOCAL_RAG if STRESS_MODE == "memory_rag" else None))
    while True:
        try: _um = input("\\nYou: ").strip()
        except EOFError: break
        if not _um: continue
        if _um.lower() in ("exit", "quit", "/exit", "/quit"): break
        if _um.lower() in ("reset", "/reset"): _isess.reset(); print("[HISTORY CLEARED]"); continue
        _rec = _isess.send(_um)
        print(f"Bhondu: {_rec['assistant']}")
        print(f"  [mode={STRESS_MODE} ptok={_rec['prompt_tokens']}/{_rec['prompt_budget']} mem={bool(_rec['memory_note'])} rag={_rec['rag_sources']} drop={_rec['dropped_turns']} stop={_rec['stop_reason']}]")

del _st_model
if DEVICE == "cuda": torch.cuda.empty_cache()'''

    code_cells = [c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12, c13, c14]
    for i, src in enumerate(code_cells, start=1):
        ast.parse(src, filename=f"p14_cell_{i}.py")
        assert "weights_only=False" not in src, f"Unsafe weights_only in cell {i}"
        assert "strict=False" not in src, f"Unsafe strict in cell {i}"
        if i <= 13:
            assert f"[DONE] Cell {i}" in src, f"Missing [DONE] in cell {i}"
    assert "BHONDU PART 14 FINAL VALIDATION" in code_cells[-1]
    assert "START_INTERACTIVE_CHAT" in code_cells[-1]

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
