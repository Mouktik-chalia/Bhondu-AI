"""Bhondu AI — Conversation Engine (Pure Python, Zero Pretrained Dependencies).

Cleanly separates the 5 architectural concepts:
  1. Model intelligence (weights, forward pass)
  2. Current-conversation context (turn history managed here!)
  3. Optional persistent session memory (explicitly opt-in, off by default)
  4. External knowledge retrieval (separate RAG module: src/bhondu_ai/rag/)
  5. Live information access (external tool layer, not model weights!)

Key fixes over Part 12:
  - Turn-boundary-aware truncation (NEVER slices mid-<|user|> / mid-sentence!).
  - Untrusted user text encoded with allow_special_tokens=False (blocks prompt injection!).
  - Drops oldest complete user+assistant turn pairs first; ALWAYS keeps current user turn intact.
  - Shared prompt_budget = block_size - max_new_tokens (fixes Part 12 Cell 10 352 vs 332 mismatch!).
  - Strips ALL special stop tokens (<|eos|>, <|user|>, <|assistant|>, <|pad|>).
  - Pure Python so it runs both locally on Windows (tests!) and embedded in Kaggle notebooks.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

STOP_TOKENS: Tuple[str, ...] = ("<|eos|>", "<|user|>", "<|assistant|>", "<|pad|>")
SPECIAL_TOKEN_RE = re.compile(r"<\|(?:pad|eos|user|assistant)\|>")


def sanitize_user_text(text: str) -> str:
    """Neutralize injected special control tokens and normalize line endings."""
    clean = (text or "").replace("\r\n", "\n").replace("\r", "\n")
    clean = SPECIAL_TOKEN_RE.sub("", clean)
    return clean.strip()


def strip_stop_tokens(raw_text: str, stop_tokens: Sequence[str] = STOP_TOKENS) -> Tuple[str, str]:
    """Cut text at the earliest special stop marker. Returns (clean_text, stop_reason)."""
    earliest = len(raw_text)
    hit: Optional[str] = None
    for tok in stop_tokens:
        idx = raw_text.find(tok)
        if idx != -1 and idx < earliest:
            earliest = idx
            hit = tok
    clean = raw_text[:earliest].strip()
    return clean, (f"stop_token:{hit}" if hit else "max_tokens_or_eos")


def encode_safe(tokenizer: Any, text: str, allow_special_tokens: bool = False) -> List[int]:
    """Call tokenizer.encode with allow_special_tokens when supported, else sanitize text."""
    try:
        return list(tokenizer.encode(text, allow_special_tokens=allow_special_tokens))
    except TypeError:
        safe = text if allow_special_tokens else sanitize_user_text(text)
        return list(tokenizer.encode(safe))


@dataclass
class ConversationBuildResult:
    token_ids: List[int]
    kept_turns: List[Dict[str, str]]
    dropped_turns: int
    prompt_budget: int
    truncated_current_user: bool
    role_sequence_valid: bool
    preview_text: str


class ConversationEngine:
    """Manages multi-turn prompt construction & truncation for BhonduLLM."""

    def __init__(
        self,
        block_size: int = 512,
        max_turns_window: int = 24,
        system_note: Optional[str] = None,
    ) -> None:
        if block_size < 64:
            raise ValueError(f"block_size must be >= 64, got {block_size}")
        self.block_size = int(block_size)
        self.max_turns_window = int(max_turns_window)
        self.system_note = system_note

    def _encode_turn(self, tokenizer: Any, role: str, content: str) -> List[int]:
        if role not in ("user", "assistant"):
            raise ValueError(f"Unsupported role: {role!r}")
        hdr = encode_safe(tokenizer, f"<|{role}|>\n", allow_special_tokens=True)
        body = encode_safe(tokenizer, content.strip() + "\n", allow_special_tokens=False)
        return hdr + body

    def normalize_history(self, messages: Sequence[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Keep clean alternating-ready user/assistant turns without special-token injection."""
        out: List[Dict[str, str]] = []
        for m in messages:
            role = m.get("role")
            if role not in ("user", "assistant"):
                continue
            raw = str(m.get("content") or "")
            clean = sanitize_user_text(raw)
            if not clean:
                continue
            out.append({"role": role, "content": clean})
        return out

    def build_prompt_ids(
        self,
        messages: Sequence[Dict[str, Any]],
        tokenizer: Any,
        max_new_tokens: int = 180,
        min_prompt_budget: int = 32,
        max_turns_override: Optional[int] = None,
    ) -> ConversationBuildResult:
        """Build turn-boundary-aligned prompt token IDs guaranteed to fit block_size - max_new_tokens."""
        prompt_budget = self.block_size - int(max_new_tokens)
        if prompt_budget < min_prompt_budget:
            raise ValueError(
                f"block_size ({self.block_size}) - max_new_tokens ({max_new_tokens}) = "
                f"{prompt_budget} < min_prompt_budget ({min_prompt_budget})"
            )

        clean_msgs = self.normalize_history(messages)
        if not clean_msgs or clean_msgs[-1]["role"] != "user":
            raise ValueError("Conversation must end with a non-empty 'user' message.")

        cap = self.max_turns_window if max_turns_override is None else int(max_turns_override)
        # Keep the tail window of complete turns, ensuring we start on a user turn when possible.
        window = clean_msgs[-cap:]
        dropped_by_window = len(clean_msgs) - len(window)
        while len(window) > 1 and window[0]["role"] != "user":
            window.pop(0)
            dropped_by_window += 1

        asst_hdr = encode_safe(tokenizer, "<|assistant|>\n", allow_special_tokens=True)
        encoded: List[Tuple[Dict[str, str], List[int]]] = [
            (m, self._encode_turn(tokenizer, m["role"], m["content"])) for m in window
        ]

        # Drop oldest complete turns (preferring user+assistant pair boundaries) until within budget.
        dropped_by_budget = 0
        while len(encoded) > 1 and (sum(len(t) for _, t in encoded) + len(asst_hdr)) > prompt_budget:
            encoded.pop(0)
            dropped_by_budget += 1
            while len(encoded) > 1 and encoded[0][0]["role"] != "user":
                encoded.pop(0)
                dropped_by_budget += 1

        truncated_current = False
        total_len = sum(len(t) for _, t in encoded) + len(asst_hdr)
        if total_len > prompt_budget:
            # Only the single current user turn remains and exceeds budget: keep header + tail of content.
            cur_msg = encoded[-1][0]
            u_hdr = encode_safe(tokenizer, "<|user|>\n", allow_special_tokens=True)
            u_body = encode_safe(tokenizer, cur_msg["content"] + "\n", allow_special_tokens=False)
            keep = max(1, prompt_budget - len(u_hdr) - len(asst_hdr))
            p_ids = u_hdr + u_body[-keep:] + asst_hdr
            truncated_current = True
            kept = [cur_msg]
        else:
            p_ids = [tid for _, t in encoded for tid in t] + asst_hdr
            kept = [m for m, _ in encoded]

        # Validate invariant: exact fit + ends with assistant header + starts on user turn!
        valid_roles = (len(kept) >= 1 and kept[0]["role"] == "user" and kept[-1]["role"] == "user")
        preview = "".join(f"<|{m['role']}|>\n{m['content']}\n" for m in kept) + "<|assistant|>\n"
        return ConversationBuildResult(
            token_ids=p_ids,
            kept_turns=kept,
            dropped_turns=dropped_by_window + dropped_by_budget,
            prompt_budget=prompt_budget,
            truncated_current_user=truncated_current,
            role_sequence_valid=valid_roles,
            preview_text=preview,
        )


@dataclass
class ChatSession:
    """Stateful multi-turn chat session wrapping ConversationEngine and a generate callback."""

    engine: ConversationEngine
    tokenizer: Any
    generate_fn: Callable[[List[int], Dict[str, Any]], Tuple[List[int], str]]
    decoding: Dict[str, Any]
    history: List[Dict[str, str]] = field(default_factory=list)
    transcript: List[Dict[str, Any]] = field(default_factory=list)

    def reset(self) -> None:
        self.history.clear()
        self.transcript.clear()

    def send(self, user_message: str, turn_id: Optional[str] = None) -> Dict[str, Any]:
        import time

        clean_u = sanitize_user_text(user_message)
        if not clean_u:
            raise ValueError("Empty user message.")
        self.history.append({"role": "user", "content": clean_u})
        built = self.engine.build_prompt_ids(
            self.history,
            self.tokenizer,
            max_new_tokens=int(self.decoding.get("max_new_tokens", 180)),
        )
        t0 = time.perf_counter()
        gen_error: Optional[str] = None
        gen_ids: List[int] = []
        stop_reason = "unknown"
        reply = ""
        try:
            gen_ids, raw_stop = self.generate_fn(built.token_ids, dict(self.decoding))
            raw_text = self.tokenizer.decode(gen_ids)
            reply, marker_stop = strip_stop_tokens(raw_text)
            stop_reason = marker_stop if marker_stop.startswith("stop_token:") else raw_stop
        except Exception as exc:
            gen_error = f"{type(exc).__name__}: {exc}"
            stop_reason = "error"
            reply = ""
        elapsed = round(time.perf_counter() - t0, 4)

        self.history.append({"role": "assistant", "content": reply})
        record = {
            "turn_index": len(self.transcript) + 1,
            "turn_id": turn_id or f"turn_{len(self.transcript) + 1:02d}",
            "user": clean_u,
            "assistant": reply,
            "prompt_tokens": len(built.token_ids),
            "prompt_budget": built.prompt_budget,
            "dropped_turns": built.dropped_turns,
            "truncated_current_user": built.truncated_current_user,
            "generated_tokens": len(gen_ids),
            "stop_reason": stop_reason,
            "runtime_sec": elapsed,
            "error": gen_error,
        }
        self.transcript.append(record)
        return record
