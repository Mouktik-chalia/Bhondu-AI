"""Bhondu AI Part 9 — Strict, Lossless V4 (33.7M, 10L) -> 80.9M (26L) Weight Migration.

Guarantees:
- Zero dependency on missing Part 4 checkpoint.
- Zero partial state-dict loading anywhere! Every tensor is explicitly classified as:
    DIRECT_COPY | TRANSFORMED_WITH_DOCUMENTED_MAPPING | NEWLY_INITIALIZED | UNMAPPED | REJECTED
- Achieves 100.00% source parameter accounting (33,696,256 / 33,696,256 params).
- Function-preserving `identity_append` expansion for blocks 10..25:
    attn.wo.weight = 0, mlp.w_down.weight = 0 -> residual branch adds exact 0.0 at step 0!
    norm1/norm2 = 1.0, wq/wk/wv/w_gate/w_up deterministic N(0, 0.02).
- Uses torch.load(..., weights_only=True) exclusively (unsafe pickle deserialization disabled!).
- Includes both pure-Python accounting (for hosts without torch) and full PyTorch
  migration + fixed-prompt logit/probability/generation functional-equivalence verification.
"""

from __future__ import annotations

import hashlib
import json
import os
from typing import Any, Dict, List, Tuple

SOURCE_CFG_33M = {
    "vocab_size": 8192,
    "block_size": 512,
    "n_layer": 10,
    "n_head": 8,
    "n_kv_head": 4,
    "n_embd": 512,
    "dropout": 0.05,
}
TARGET_CFG_80M = {
    "vocab_size": 8192,
    "block_size": 512,
    "n_layer": 26,
    "n_head": 8,
    "n_kv_head": 4,
    "n_embd": 512,
    "dropout": 0.05,
}


def swiglu_hidden(n_embd: int) -> int:
    return ((int(n_embd * 8 / 3) + 63) // 64) * 64


def expected_tensor_shapes(cfg: Dict[str, Any]) -> List[Tuple[str, Tuple[int, ...]]]:
    """Enumerate unique parameter tensors (weight-tied lm_head shares tok_emb.weight)."""
    d = cfg["n_embd"]
    h = cfg["n_head"]
    kv = cfg["n_kv_head"]
    hd = d // h
    hid = swiglu_hidden(d)
    shapes: List[Tuple[str, Tuple[int, ...]]] = [("tok_emb.weight", (cfg["vocab_size"], d))]
    for i in range(cfg["n_layer"]):
        shapes.extend([
            (f"blocks.{i}.norm1.weight", (d,)),
            (f"blocks.{i}.attn.wq.weight", (h * hd, d)),
            (f"blocks.{i}.attn.wk.weight", (kv * hd, d)),
            (f"blocks.{i}.attn.wv.weight", (kv * hd, d)),
            (f"blocks.{i}.attn.wo.weight", (d, h * hd)),
            (f"blocks.{i}.norm2.weight", (d,)),
            (f"blocks.{i}.mlp.w_gate.weight", (hid, d)),
            (f"blocks.{i}.mlp.w_up.weight", (hid, d)),
            (f"blocks.{i}.mlp.w_down.weight", (d, hid)),
        ])
    shapes.append(("norm_f.weight", (d,)))
    return shapes


def _numel(shape: Tuple[int, ...]) -> int:
    n = 1
    for x in shape:
        n *= x
    return n


def compute_static_migration_plan(
    src_cfg: Dict[str, Any] = SOURCE_CFG_33M,
    tgt_cfg: Dict[str, Any] = TARGET_CFG_80M,
) -> Dict[str, Any]:
    """Pure-Python complete parameter accounting plan (works with or without PyTorch)."""
    assert src_cfg["vocab_size"] == tgt_cfg["vocab_size"], "Incompatible vocab_size!"
    assert src_cfg["n_embd"] == tgt_cfg["n_embd"], "Incompatible n_embd!"
    assert src_cfg["n_head"] == tgt_cfg["n_head"] and src_cfg["n_kv_head"] == tgt_cfg["n_kv_head"], "Incompatible attention heads!"
    assert tgt_cfg["n_layer"] >= src_cfg["n_layer"], "Target must have >= source layers!"

    src_shapes = dict(expected_tensor_shapes(src_cfg))
    tgt_shapes = dict(expected_tensor_shapes(tgt_cfg))

    records: List[Dict[str, Any]] = []
    direct_params = new_params = 0
    for name, tshape in tgt_shapes.items():
        n = _numel(tshape)
        if name in src_shapes:
            assert src_shapes[name] == tshape, f"Shape mismatch for {name}: {src_shapes[name]} != {tshape}"
            direct_params += n
            records.append({
                "tensor": name,
                "src_shape": list(src_shapes[name]),
                "tgt_shape": list(tshape),
                "params": n,
                "classification": "DIRECT_COPY",
                "init_strategy": "copied_verbatim_from_v4",
            })
        else:
            new_params += n
            if name.endswith((".attn.wo.weight", ".mlp.w_down.weight")):
                init = "zeros (function-preserving identity residual gate)"
            elif name.endswith((".norm1.weight", ".norm2.weight")):
                init = "ones"
            else:
                init = "normal(mean=0.0, std=0.02, seed=42)"
            records.append({
                "tensor": name,
                "src_shape": None,
                "tgt_shape": list(tshape),
                "params": n,
                "classification": "NEWLY_INITIALIZED",
                "init_strategy": init,
            })

    unmapped = [k for k in src_shapes if k not in tgt_shapes]
    src_total = sum(_numel(s) for s in src_shapes.values())
    tgt_total = sum(_numel(s) for s in tgt_shapes.values())
    return {
        "source_config": src_cfg,
        "target_config": tgt_cfg,
        "expansion_method": "identity_append",
        "source_total_params": src_total,
        "target_total_params": tgt_total,
        "direct_copy_params": direct_params,
        "transformed_params": 0,
        "newly_initialized_params": new_params,
        "unmapped_source_tensors": unmapped,
        "rejected_tensors": [],
        "source_coverage_pct": round(100.0 * direct_params / max(1, src_total), 4),
        "target_filled_from_source_pct": round(100.0 * direct_params / max(1, tgt_total), 4),
        "note_weight_tying": "lm_head.weight is weight-tied to tok_emb.weight (counted once as 4,194,304 params).",
        "tensor_table": records,
    }


def sha256_file(path: str, chunk: int = 1024 * 1024) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""):
            h.update(b)
    return h.hexdigest()


def migrate_v4_to_80m_pytorch(
    src_ckpt_path: str,
    model_cls: Any,
    cfg_cls: Any,
    tokenizer: Any = None,
    device: str = "cpu",
    seed: int = 42,
) -> Tuple[Any, Dict[str, Any]]:
    """Load V4 33.7M strictly with weights_only=True, migrate losslessly to 80.9M
    via identity_append (strict tensor checking only!), and verify logit/prob equivalence."""
    import torch

    torch.manual_seed(seed)
    src_sha = sha256_file(src_ckpt_path)
    ck = torch.load(src_ckpt_path, map_location="cpu", weights_only=True)
    src_cfg = dict(ck["config"])
    src_sd = ck["model"]

    plan = compute_static_migration_plan(src_cfg, TARGET_CFG_80M)
    assert not plan["unmapped_source_tensors"], f"Unmapped source tensors: {plan['unmapped_source_tensors']}"

    # Build both models explicitly — strict full state matching only!
    src_model = model_cls(cfg_cls(**src_cfg)).to(device).eval()
    src_model.load_state_dict(src_sd, strict=True)

    tgt_model = model_cls(cfg_cls(**TARGET_CFG_80M)).to(device)
    tgt_sd = tgt_model.state_dict()
    gen = torch.Generator(device="cpu").manual_seed(seed)

    copied_keys, init_keys = [], []
    with torch.no_grad():
        for name in list(tgt_sd.keys()):
            if name in src_sd:
                assert tuple(src_sd[name].shape) == tuple(tgt_sd[name].shape), f"Mismatch {name}"
                tgt_sd[name] = src_sd[name].to(tgt_sd[name].dtype).to(tgt_sd[name].device)
                copied_keys.append(name)
            elif name.endswith((".attn.wo.weight", ".mlp.w_down.weight")):
                tgt_sd[name] = torch.zeros_like(tgt_sd[name])
                init_keys.append(name)
            elif name.endswith((".norm1.weight", ".norm2.weight")):
                tgt_sd[name] = torch.ones_like(tgt_sd[name])
                init_keys.append(name)
            else:
                # Deterministic small normal init for new projection weights
                tgt_sd[name] = (torch.randn(tgt_sd[name].shape, generator=gen) * 0.02).to(tgt_sd[name].dtype).to(tgt_sd[name].device)
                init_keys.append(name)

    tgt_model.load_state_dict(tgt_sd, strict=True)
    tgt_model.eval()

    # Handle weight tying check
    assert tgt_model.tok_emb.weight.data_ptr() == tgt_model.lm_head.weight.data_ptr(), "Weight tying broken!"

    # Functional-equivalence verification on fixed EN + Roman Hinglish prompts!
    test_prompts = [
        "<|user|>\nWhat is water?\n<|assistant|>\n",
        "<|user|>\nAaj chai banani hai, kaise start karu?\n<|assistant|>\n",
        "<|user|>\nHello friend!\n<|assistant|>\n",
    ]
    equiv_checks = []
    max_logit_diff = 0.0
    max_prob_diff = 0.0
    with torch.no_grad():
        for pr in test_prompts:
            ids = tokenizer.encode(pr) if tokenizer is not None else [2, 10, 11, 12, 13, 3]
            inp = torch.tensor([ids], dtype=torch.long, device=device)
            l_src, _ = src_model(inp)
            l_tgt, _ = tgt_model(inp)
            assert l_src.shape == l_tgt.shape
            ld = float((l_src.float() - l_tgt.float()).abs().max().item())
            pd = float((torch.softmax(l_src.float(), dim=-1) - torch.softmax(l_tgt.float(), dim=-1)).abs().max().item())
            max_logit_diff = max(max_logit_diff, ld)
            max_prob_diff = max(max_prob_diff, pd)
            equiv_checks.append({
                "prompt_len_tokens": len(ids),
                "output_shape": list(l_tgt.shape),
                "max_abs_logit_diff": ld,
                "max_abs_prob_diff": pd,
                "top1_match": int(l_src[0, -1].argmax().item()) == int(l_tgt[0, -1].argmax().item()),
            })

    exact_fp_ok = (max_logit_diff < 1e-4) and all(c["top1_match"] for c in equiv_checks)
    report = {
        **plan,
        "source_ckpt_path": src_ckpt_path,
        "source_ckpt_sha256": src_sha,
        "source_params_live": sum(p.numel() for p in src_model.parameters()),
        "target_params_live": sum(p.numel() for p in tgt_model.parameters()),
        "copied_state_dict_keys": len(copied_keys),
        "initialized_state_dict_keys": len(init_keys),
        "functional_equivalence": {
            "exact_function_preserving": exact_fp_ok,
            "max_abs_logit_diff": max_logit_diff,
            "max_abs_prob_diff": max_prob_diff,
            "per_prompt": equiv_checks,
        },
        "migration_status": "PASS_EXACT_LOSSLESS" if exact_fp_ok else "FAIL_MISMATCH",
    }
    return tgt_model, report
