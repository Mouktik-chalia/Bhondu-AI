"""Bhondu AI v3 — 100% From-Scratch ~82M LLM (Gradio Chat App for Hugging Face Spaces)."""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from pathlib import Path

import spaces
import gradio as gr
import torch
import torch.nn as nn
import torch.nn.functional as F

ROOT = Path(__file__).resolve().parent
TOKENIZER_PATH = ROOT / "tokenizer_8k.json"
MODEL_CANDIDATES = [
    ROOT / "bhondu_v4_best.pt",
    ROOT / "bhondu_v3_identity.pt",
    ROOT / "sft_best.pt",
    ROOT / "pretrain_best.pt",
]

SPECIAL_TOKENS = ["<|pad|>", "<|eos|>", "<|user|>", "<|assistant|>"]
PRETOKENIZE_RE = re.compile(r" ?[A-Za-z]+| ?[0-9]+| ?[^\sA-Za-z0-9]+|\n+|\s+")
SPECIAL_SPLIT_RE = re.compile("(" + "|".join(re.escape(t) for t in SPECIAL_TOKENS) + ")")


# ---------------------------------------------------------------------------
# Custom Byte-Level BPE Tokenizer (100% pure Python, zero pretrained deps)
# ---------------------------------------------------------------------------
class ByteBPETokenizer:
    def __init__(self, merges=None):
        self.special_to_id = {tok: i for i, tok in enumerate(SPECIAL_TOKENS)}
        self.id_to_special = {i: tok for i, tok in enumerate(SPECIAL_TOKENS)}
        self.byte_offset = len(SPECIAL_TOKENS)
        self.merges = merges or []
        self.merge_map = {(a, b): nid for a, b, nid in self.merges}
        self.token_bytes = {self.byte_offset + b: bytes([b]) for b in range(256)}
        for a, b, nid in self.merges:
            self.token_bytes[nid] = self.token_bytes[a] + self.token_bytes[b]

    @property
    def eos_id(self) -> int:
        return self.special_to_id["<|eos|>"]

    def encode(self, text: str, allow_special_tokens: bool = True) -> list[int]:
        ids, cache, mm, off = [], {}, self.merge_map, self.byte_offset
        segments = SPECIAL_SPLIT_RE.split(text) if allow_special_tokens else [text]
        for seg in segments:
            if not seg:
                continue
            if allow_special_tokens:
                sp = self.special_to_id.get(seg)
                if sp is not None:
                    ids.append(sp)
                    continue
            for piece in PRETOKENIZE_RE.findall(seg):
                if piece in cache:
                    ids.extend(cache[piece])
                    continue
                seq = [off + b for b in piece.encode("utf-8")]
                while len(seq) >= 2:
                    best_rank, best_pair = None, None
                    for i in range(len(seq) - 1):
                        p = (seq[i], seq[i + 1])
                        r = mm.get(p)
                        if r is not None and (best_rank is None or r < best_rank):
                            best_rank, best_pair = r, p
                    if best_pair is None:
                        break
                    a, b = best_pair
                    ns, i = [], 0
                    while i < len(seq):
                        if i + 1 < len(seq) and seq[i] == a and seq[i + 1] == b:
                            ns.append(best_rank)
                            i += 2
                        else:
                            ns.append(seq[i])
                            i += 1
                    seq = ns
                cache[piece] = seq
                ids.extend(seq)
        return ids

    def decode(self, ids: list[int]) -> str:
        parts, buf = [], bytearray()
        for tid in ids:
            if tid in self.id_to_special:
                if buf:
                    parts.append(buf.decode("utf-8", errors="replace"))
                    buf.clear()
                parts.append(self.id_to_special[tid])
            elif tid in self.token_bytes:
                buf.extend(self.token_bytes[tid])
        if buf:
            parts.append(buf.decode("utf-8", errors="replace"))
        return "".join(parts)

    @classmethod
    def load(cls, path: Path) -> "ByteBPETokenizer":
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        return cls(merges=[(int(a), int(b), int(n)) for a, b, n in d["merges"]])


# ---------------------------------------------------------------------------
# BhonduLLM v3 Architecture (GQA + RMSNorm + RoPE + SwiGLU — 100% PyTorch)
# ---------------------------------------------------------------------------
@dataclass
class ModelConfig:
    vocab_size: int = 8192
    block_size: int = 512
    n_layer: int = 12
    n_head: int = 12
    n_kv_head: int = 4
    n_embd: int = 768
    dropout: float = 0.05


class RMSNorm(nn.Module):
    def __init__(self, dim: int, eps: float = 1e-6):
        super().__init__()
        self.eps = eps
        self.weight = nn.Parameter(torch.ones(dim))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # Compute variance/rsqrt in float32 to avoid FP16 overflow/underflow under autocast.
        x_f = x.float()
        normed = x_f * torch.rsqrt(x_f.pow(2).mean(-1, keepdim=True) + self.eps)
        return (normed * self.weight.float()).to(dtype=x.dtype)


def precompute_rope(dim: int, max_seq_len: int, theta: float = 10000.0):
    freqs = 1.0 / (theta ** (torch.arange(0, dim, 2).float() / dim))
    t = torch.arange(max_seq_len).float()
    angles = torch.outer(t, freqs)
    return torch.cos(angles), torch.sin(angles)


def apply_rope(x: torch.Tensor, cos: torch.Tensor, sin: torch.Tensor) -> torch.Tensor:
    T = x.size(2)
    c = cos[:T].unsqueeze(0).unsqueeze(0).to(x.dtype)
    s = sin[:T].unsqueeze(0).unsqueeze(0).to(x.dtype)
    x1, x2 = x[..., ::2], x[..., 1::2]
    return torch.stack([x1 * c - x2 * s, x1 * s + x2 * c], dim=-1).flatten(-2)


class GroupedQueryAttention(nn.Module):
    def __init__(self, cfg: ModelConfig):
        super().__init__()
        self.n_head = cfg.n_head
        self.n_kv_head = cfg.n_kv_head
        self.n_rep = cfg.n_head // cfg.n_kv_head
        self.head_dim = cfg.n_embd // cfg.n_head
        self.wq = nn.Linear(cfg.n_embd, cfg.n_head * self.head_dim, bias=False)
        self.wk = nn.Linear(cfg.n_embd, cfg.n_kv_head * self.head_dim, bias=False)
        self.wv = nn.Linear(cfg.n_embd, cfg.n_kv_head * self.head_dim, bias=False)
        self.wo = nn.Linear(cfg.n_embd, cfg.n_embd, bias=False)
        self.drop = cfg.dropout

    def forward(self, x: torch.Tensor, cos: torch.Tensor, sin: torch.Tensor) -> torch.Tensor:
        B, T, C = x.shape
        q = apply_rope(self.wq(x).view(B, T, self.n_head, self.head_dim).transpose(1, 2), cos, sin)
        k = apply_rope(self.wk(x).view(B, T, self.n_kv_head, self.head_dim).transpose(1, 2), cos, sin)
        v = self.wv(x).view(B, T, self.n_kv_head, self.head_dim).transpose(1, 2)
        if self.n_rep > 1:
            k = k.repeat_interleave(self.n_rep, dim=1)
            v = v.repeat_interleave(self.n_rep, dim=1)
        y = F.scaled_dot_product_attention(q, k, v, dropout_p=self.drop if self.training else 0.0, is_causal=True)
        return self.wo(y.transpose(1, 2).contiguous().view(B, T, C))


class SwiGLU(nn.Module):
    def __init__(self, cfg: ModelConfig):
        super().__init__()
        hidden = ((int(cfg.n_embd * 8 / 3) + 63) // 64) * 64
        self.w_gate = nn.Linear(cfg.n_embd, hidden, bias=False)
        self.w_up = nn.Linear(cfg.n_embd, hidden, bias=False)
        self.w_down = nn.Linear(hidden, cfg.n_embd, bias=False)
        self.drop = nn.Dropout(cfg.dropout)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.drop(self.w_down(F.silu(self.w_gate(x)) * self.w_up(x)))


class TransformerBlock(nn.Module):
    def __init__(self, cfg: ModelConfig):
        super().__init__()
        self.norm1 = RMSNorm(cfg.n_embd)
        self.attn = GroupedQueryAttention(cfg)
        self.norm2 = RMSNorm(cfg.n_embd)
        self.mlp = SwiGLU(cfg)

    def forward(self, x: torch.Tensor, cos: torch.Tensor, sin: torch.Tensor) -> torch.Tensor:
        x = x + self.attn(self.norm1(x), cos, sin)
        return x + self.mlp(self.norm2(x))


class BhonduLLM(nn.Module):
    def __init__(self, cfg: ModelConfig):
        super().__init__()
        self.cfg = cfg
        self.tok_emb = nn.Embedding(cfg.vocab_size, cfg.n_embd)
        self.blocks = nn.ModuleList([TransformerBlock(cfg) for _ in range(cfg.n_layer)])
        self.norm_f = RMSNorm(cfg.n_embd)
        self.lm_head = nn.Linear(cfg.n_embd, cfg.vocab_size, bias=False)
        self.tok_emb.weight = self.lm_head.weight
        cos, sin = precompute_rope(cfg.n_embd // cfg.n_head, cfg.block_size)
        self.register_buffer("rope_cos", cos, persistent=False)
        self.register_buffer("rope_sin", sin, persistent=False)

    def forward(self, idx: torch.Tensor) -> torch.Tensor:
        x = self.tok_emb(idx)
        for b in self.blocks:
            x = b(x, self.rope_cos, self.rope_sin)
        return self.lm_head(self.norm_f(x))

    @torch.no_grad()
    def generate(
        self,
        idx: torch.Tensor,
        max_new_tokens: int = 140,
        temperature: float = 0.35,
        top_k: int = 20,
        repetition_penalty: float = 1.06,
        eos_id: int | None = None,
    ) -> torch.Tensor:
        self.eval()
        generated: set[int] = set()
        for _ in range(max_new_tokens):
            cond = idx[:, -self.cfg.block_size :]
            logits = self(cond)[:, -1, :]
            # Penalize ONLY generated tokens so user prompt words are never suppressed
            if repetition_penalty != 1.0 and generated:
                for tid in generated:
                    logits[0, tid] = (
                        logits[0, tid] * repetition_penalty
                        if logits[0, tid] < 0
                        else logits[0, tid] / repetition_penalty
                    )
            logits = logits / max(temperature, 1e-5)
            v, _ = torch.topk(logits, min(top_k, logits.size(-1)))
            logits[logits < v[:, [-1]]] = -float("inf")
            nxt = torch.multinomial(F.softmax(logits, dim=-1), 1)
            tid = int(nxt.item())
            idx = torch.cat([idx, nxt], dim=1)
            if eos_id is not None and tid == eos_id:
                break
            generated.add(tid)
        return idx


# ---------------------------------------------------------------------------
# Load model & tokenizer on CPU at startup (required for Hugging Face ZeroGPU)
# ---------------------------------------------------------------------------
model_path = next((p for p in MODEL_CANDIDATES if p.exists()), None)
if model_path is None:
    raise FileNotFoundError(
        "Upload bhondu_v3_identity.pt (or sft_best.pt) into this Space root folder!"
    )
if not TOKENIZER_PATH.exists():
    raise FileNotFoundError("Upload tokenizer_8k.json into this Space root folder!")

tokenizer = ByteBPETokenizer.load(TOKENIZER_PATH)
ckpt = torch.load(model_path, map_location="cpu", weights_only=True)
cfg = ModelConfig(**ckpt["config"])
model = BhonduLLM(cfg).cpu()
model.load_state_dict(ckpt["model"])
model.eval()
n_params = sum(p.numel() for p in model.parameters())
print(f"Loaded {model_path.name} on cpu ({n_params:,} parameters)")


@spaces.GPU(duration=60)
def respond(
    message: str,
    history: list[dict[str, str]] | None,
    max_new_tokens: int,
    temperature: float,
    top_k: int,
    repetition_penalty: float,
):
    history = list(history or [])
    clean_message = (message or "").strip()
    if not clean_message:
        return "", history

    moved_to_gpu = False
    try:
        if not torch.cuda.is_available():
            raise RuntimeError("No GPU was allocated for inference.")
        device = torch.device("cuda")
        model.to(device)
        moved_to_gpu = True
        model.eval()

        # Build turn-boundary-aware multi-turn prompt (preserves history within block_size!)
        eff_max_new = int(max_new_tokens)
        prompt_budget = max(32, cfg.block_size - eff_max_new)
        turns: list[tuple[str, str]] = []
        for hm in history[-16:]:
            role = hm.get("role")
            content = str(hm.get("content") or "").strip()
            if role in ("user", "assistant") and content:
                turns.append((role, content))
        turns.append(("user", clean_message))

        def _encode_turn(role: str, content: str) -> list[int]:
            hdr = tokenizer.encode(f"<|{role}|>\n", allow_special_tokens=True)
            body = tokenizer.encode(content + "\n", allow_special_tokens=False)
            return hdr + body

        assistant_hdr = tokenizer.encode("<|assistant|>\n", allow_special_tokens=True)
        encoded_turns = [(r, _encode_turn(r, c)) for r, c in turns]
        # Drop oldest complete turns first (preferring user+assistant pairs) so current user turn stays intact!
        while len(encoded_turns) > 1 and (sum(len(t) for _, t in encoded_turns) + len(assistant_hdr)) > prompt_budget:
            encoded_turns.pop(0)
            while len(encoded_turns) > 1 and encoded_turns[0][0] != "user":
                encoded_turns.pop(0)
        p_ids = [tid for _, t in encoded_turns for tid in t] + assistant_hdr
        if len(p_ids) > prompt_budget:
            # Last-resort preserve <|user|>\n prefix + tail of current message + <|assistant|>\n
            u_hdr = tokenizer.encode("<|user|>\n", allow_special_tokens=True)
            u_body = tokenizer.encode(clean_message + "\n", allow_special_tokens=False)
            keep = max(1, prompt_budget - len(u_hdr) - len(assistant_hdr))
            p_ids = u_hdr + u_body[-keep:] + assistant_hdr

        idx = torch.tensor([p_ids], dtype=torch.long, device=device)
        out = model.generate(
            idx,
            max_new_tokens=eff_max_new,
            temperature=float(temperature),
            top_k=int(top_k),
            repetition_penalty=float(repetition_penalty),
            eos_id=tokenizer.eos_id,
        )
        text = tokenizer.decode(out[0][len(p_ids) :].tolist())
        for stop in ("<|eos|>", "<|user|>", "<|assistant|>", "<|pad|>"):
            if stop in text:
                text = text.split(stop, 1)[0]
        reply_text = str(text.strip() or "...")
    except Exception as exc:
        reply_text = f"Inference error: {type(exc).__name__}: {exc}"
    finally:
        if moved_to_gpu:
            model.to("cpu")
            if torch.cuda.is_available():
                torch.cuda.empty_cache()

    history.append({"role": "user", "content": clean_message})
    history.append({"role": "assistant", "content": reply_text})
    return "", history


CUSTOM_CSS = """
:root, .gradio-container {
    background: #0b0f19 !important;
    color: #e5e7eb !important;
    font-family: 'Inter', system-ui, -apple-system, sans-serif !important;
}
.gradio-container {
    max-width: 860px !important;
    margin: 0 auto !important;
    padding: 20px 16px 32px !important;
}
#bhondu-hero {
    background: linear-gradient(135deg, #111827 0%, #1e1b4b 55%, #0f172a 100%);
    border: 1px solid rgba(129, 140, 248, 0.25);
    border-radius: 18px;
    padding: 20px 24px;
    margin-bottom: 14px;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.35);
}
#bhondu-hero h1 {
    margin: 0 0 6px 0 !important;
    font-size: 1.75rem !important;
    font-weight: 700 !important;
    color: #f8fafc !important;
    letter-spacing: -0.02em;
}
#bhondu-hero p {
    margin: 0 0 12px 0 !important;
    font-size: 0.95rem !important;
    color: #cbd5e1 !important;
}
.bhondu-badges {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
}
.bhondu-badge {
    display: inline-block;
    padding: 4px 10px;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 600;
    background: rgba(99, 102, 241, 0.18);
    border: 1px solid rgba(129, 140, 248, 0.35);
    color: #c7d2fe !important;
}
.bhondu-badge.green {
    background: rgba(16, 185, 129, 0.16);
    border-color: rgba(52, 211, 153, 0.35);
    color: #a7f3d0 !important;
}
#bhondu-chat {
    border: 1px solid rgba(148, 163, 184, 0.18) !important;
    border-radius: 16px !important;
    background: #111827 !important;
    overflow: hidden;
}
#bhondu-input textarea {
    background: #111827 !important;
    color: #f8fafc !important;
    border: 1px solid rgba(148, 163, 184, 0.25) !important;
    border-radius: 12px !important;
    font-size: 0.95rem !important;
}
#bhondu-send {
    background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 600 !important;
    min-height: 44px !important;
}
#bhondu-clear {
    background: #1f2937 !important;
    color: #e5e7eb !important;
    border: 1px solid rgba(148, 163, 184, 0.25) !important;
    border-radius: 12px !important;
    min-height: 44px !important;
}
#bhondu-footer {
    text-align: center;
    margin-top: 12px;
    font-size: 0.78rem;
    color: #94a3b8 !important;
}
footer { display: none !important; }
"""

theme = gr.themes.Soft(
    primary_hue="indigo",
    neutral_hue="slate",
).set(
    body_background_fill="#0b0f19",
    block_background_fill="#111827",
    body_text_color="#f1f5f9",
)

with gr.Blocks(title="Bhondu AI v3", theme=theme, css=CUSTOM_CSS) as demo:
    gr.HTML(
        f"""
        <div id="bhondu-hero">
            <h1>🤖 Bhondu AI v3</h1>
            <p>Custom language model built &amp; trained completely from scratch by <strong>Mouktik</strong>.</p>
            <div class="bhondu-badges">
                <span class="bhondu-badge">~{n_params/1e6:.0f}M Parameters</span>
                <span class="bhondu-badge">GQA · RoPE · SwiGLU · RMSNorm</span>
                <span class="bhondu-badge green">0% Pretrained · 0% 3rd-Party APIs</span>
                <span class="bhondu-badge">ZeroGPU</span>
            </div>
        </div>
        """
    )

    chatbot = gr.Chatbot(
        type="messages",
        height=440,
        elem_id="bhondu-chat",
        show_label=False,
        placeholder=(
            "<div style='text-align:center;color:#94a3b8;padding:40px 16px;'>"
            "<div style='font-size:1.5rem;margin-bottom:8px;'>💬</div>"
            "<div style='font-size:1rem;color:#e2e8f0;font-weight:600;'>Ask Bhondu AI anything</div>"
            "<div style='font-size:0.85rem;margin-top:4px;'>Try clicking one of the starter prompts below.</div>"
            "</div>"
        ),
    )

    with gr.Row():
        msg = gr.Textbox(
            placeholder="Message Bhondu AI...",
            show_label=False,
            container=False,
            scale=6,
            elem_id="bhondu-input",
        )
        send_btn = gr.Button("Send ➤", variant="primary", scale=1, elem_id="bhondu-send")
        clear_btn = gr.Button("Clear", scale=1, elem_id="bhondu-clear")

    gr.Examples(
        examples=[
            ["Hi!"],
            ["What is your name?"],
            ["Who made you?"],
            ["What is water?"],
            ["Tell me a short story about a cat."],
        ],
        inputs=msg,
        label="Try asking",
    )

    with gr.Accordion("⚙️ Generation settings", open=False):
        with gr.Row():
            max_new_tokens = gr.Slider(32, 300, value=140, step=8, label="Max new tokens")
            temperature = gr.Slider(0.1, 1.2, value=0.35, step=0.05, label="Temperature")
            top_k = gr.Slider(1, 50, value=20, step=1, label="Top-K")
            repetition_penalty = gr.Slider(1.0, 1.3, value=1.06, step=0.02, label="Repetition penalty")

    gr.HTML(
        "<div id='bhondu-footer'>Bhondu AI · Trained from random weights in PyTorch · Custom 8K Byte-BPE Tokenizer</div>"
    )

    msg.submit(
        respond,
        inputs=[msg, chatbot, max_new_tokens, temperature, top_k, repetition_penalty],
        outputs=[msg, chatbot],
        api_name="chat",
    )
    send_btn.click(
        respond,
        inputs=[msg, chatbot, max_new_tokens, temperature, top_k, repetition_penalty],
        outputs=[msg, chatbot],
        api_name=False,
    )
    clear_btn.click(lambda: ("", []), outputs=[msg, chatbot], api_name=False)

if __name__ == "__main__":
    demo.queue().launch(ssr_mode=False)
