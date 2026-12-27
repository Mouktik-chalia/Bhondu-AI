# Part 9 — V4 (33.7M) → 80.9M Weight Migration Report

- **Source checkpoint:** `bhondu_v4_best.pt` (`134,820,925` bytes, SHA-256: `787081ddc51787a66a95ebed17ec954de8279b3364e7fe7b9052ca29dd779e35`)
- **Part 4 dependency:** **REMOVED** (zero hardcoded Part 4 requirement anywhere in Part 9!)
- **Source parameter count (`10L / 512D / 8H-4KV / hid=1408 / vocab=8192`):** **`33,696,256`**
- **Target parameter count (`26L / 512D / 8H-4KV / hid=1408 / vocab=8192`):** **`80,898,560`**
- **Directly copied (`DIRECT_COPY`):** **`33,696,256` (`100.00%` of source | `41.65%` of target)**
- **Newly initialized (`blocks.10..25`):** **`47,202,304`** *(residual output projections `wo`/`w_down` = `0`, RMSNorms = `1`, others deterministic `N(0, 0.02)`)*
- **Transformed:** `0` | **Unmapped source:** `0` | **Rejected:** `0`
- **PyTorch functional-equivalence logit test:** **`NOT TESTED locally`** *(no `torch` on Windows; runs automatically in Cell 4 on Kaggle GPU before any optimizer step!)*

## Expansion Guarantee (`identity_append`)
Because every new block `10..25` computes `x = x + attn(norm1(x))` and `x = x + mlp(norm2(x))` with `attn.wo.weight = 0` and `mlp.w_down.weight = 0`, at step 0 every new block mathematically equals the identity map `x -> x`. Weight tying `tok_emb.weight = lm_head.weight` is explicitly asserted.
