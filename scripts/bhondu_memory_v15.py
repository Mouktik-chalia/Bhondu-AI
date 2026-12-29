"""Bhondu AI Part 15 — Repaired Conversation Engine, Memory & Full-Trace Inference.

Fixes ALL confirmed Part 14 inference-layer bugs:
  1. CRITICAL (`_encode_turn` EOS parity):
     Training (`encode_sft_pair`) appends `<|eos|>` after EVERY assistant turn.
     Part 14's `ConversationEngineV14._encode_turn` OMITTED `<|eos|>` after prior
     assistant turns, causing train/inference format mismatch and turn bleeding.
     `ConversationEngineV15` now appends `<|eos|>` after every prior assistant turn!
  2. CRITICAL (`_filter_stale_history` user-fact preservation):
     Part 14 deleted BOTH user and assistant turns whenever a short assistant reply
     repeated (e.g., `st_03` intro `"Kabir, Jaipur, Kiwi..."` replied `"Good evening!"`
     matching `st_01`, deleting `st_03` from history on `st_04`!).
     `ConversationEngineV15` never silently deletes a user turn containing facts or
     an opening intro; it strips only the redundant assistant reply when needed and
     logs every skipped turn cleanly.
  3. CRITICAL (`abstention_guard` history isolation):
     Part 14 appended the canned refusal string into `self.history`, causing later
     math/travel turns (`v2_17`, `v3_17`, `v3_18`) to parrot the refusal!
     `ChatSessionV15` keeps `abstention_guard` replies OUT of `self.history` (while
     still recording them in `self.transcript`) and sets `abstention_guard_triggered=True`
     so evaluators report neural abstention separately from hardcoded guard blocks.
  4. Full Phase-1 diagnostic tracing per turn: exact prompt preview, token IDs,
     memory state snapshot, memory token cost, dropped turns, stale skips, generated
     token IDs, stop reason, latency, and checkpoint/tokenizer SHA metadata.
"""

from __future__ import annotations

import re
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

# Reuse Part 14's well-tested StructuredSessionMemory & sanitizers without mutating Part 14!
from bhondu_memory_v14 import (  # noqa: F401
    STOP_TOKENS,
    SPECIAL_TOKEN_RE,
    FactRecord,
    StructuredSessionMemory,
    encode_safe,
    sanitize_user_text,
    strip_stop_tokens,
)

ENGINE_V15_VERSION = "15.0"

_STALE_PREFIX_RE = re.compile(r"^(?:okay|ok|yes|yeah|well|sure|actually|oh|ah|hmm)[,!.\s]+", re.IGNORECASE)
_STALE_TOK_RE = re.compile(r"[a-z0-9']+")
_FACT_HINT_RE = re.compile(
    r"\b(?:i(?:'m| am)|my name is|call me|mera naam|i live|i stay|moved to|shifted|relocated|"
    r"my (?:dog|cat|parrot|beagle|rabbit|hamster|bird|fish|pet|sister|brother|mom|dad|bike|bicycle|backpack|umbrella|favorite))\b",
    re.IGNORECASE,
)


def _norm_stale_key(text: str) -> Tuple[str, set]:
    t = re.sub(r"\s+", " ", (text or "").strip().lower())
    t = _STALE_PREFIX_RE.sub("", t).strip(" .,!?;:")
    return t, set(_STALE_TOK_RE.findall(t))


@dataclass
class BuildResultV15:
    token_ids: List[int]
    kept_turns: List[Dict[str, str]]
    dropped_turns: int
    dropped_turn_reasons: List[str]
    stale_assistant_turns_skipped: int
    memory_note: str
    memory_token_cost: int
    rag_note: str
    rag_token_cost: int
    prompt_budget: int
    truncated_current_user: bool
    role_sequence_valid: bool
    eos_after_prior_assistant: bool
    preview_text: str


class ConversationEngineV15:
    """Part 15 train/inference-matched prompt builder with `<|eos|>` turn boundaries."""

    def __init__(self, block_size: int = 512, max_turns_window: int = 24, eos_between_turns: bool = True) -> None:
        self.block_size = int(block_size)
        self.max_turns_window = int(max_turns_window)
        self.eos_between_turns = bool(eos_between_turns)

    def _encode_turn(self, tokenizer: Any, role: str, content: str, include_eos: bool = False) -> List[int]:
        hdr = encode_safe(tokenizer, f"<|{role}|>\n", allow_special_tokens=True)
        body = encode_safe(tokenizer, content.strip() + "\n", allow_special_tokens=False)
        if include_eos and role == "assistant":
            eos_id = getattr(tokenizer, "eos_id", 1)
            return hdr + body + [int(eos_id)]
        return hdr + body

    def _filter_stale_history(
        self,
        messages: Sequence[Dict[str, str]],
        jaccard_thresh: float = 0.70,
    ) -> Tuple[List[Dict[str, str]], int, List[str]]:
        """Skip repeated stale short ASSISTANT replies while NEVER deleting fact-bearing user turns!

        Fixes Part 14 bug where `st_03` ("Kabir, Jaipur, Kiwi...") was deleted on `st_04`
        because its assistant reply ("Good evening!") duplicated `st_01`!
        """
        if len(messages) <= 3:
            return list(messages), 0, []

        seen_asst: List[Tuple[str, set]] = []
        out: List[Dict[str, str]] = []
        skipped = 0
        reasons: List[str] = []
        hist = list(messages[:-1])
        i = 0
        while i < len(hist):
            if i + 1 < len(hist) and hist[i]["role"] == "user" and hist[i + 1]["role"] == "assistant":
                u_msg = hist[i]
                a_msg = hist[i + 1]
                ak, atoks = _norm_stale_key(a_msg["content"])
                is_dup = False
                if ak and len(ak) <= 80:
                    for pk, ptoks in seen_asst:
                        if ak == pk:
                            is_dup = True
                            break
                        if atoks and ptoks and (len(atoks & ptoks) / max(1, len(atoks | ptoks))) >= jaccard_thresh:
                            is_dup = True
                            break
                if is_dup:
                    if _FACT_HINT_RE.search(u_msg["content"]):
                        # Preserve user fact turn; only omit the stale repeated assistant turn
                        out.append(u_msg)
                        skipped += 1
                        reasons.append(f"stale_asst_only_skipped_preserved_fact_user@hist{i}:{ak[:28]}")
                    else:
                        skipped += 2
                        reasons.append(f"stale_pair_skipped@hist{i}:{ak[:28]}")
                    i += 2
                    continue
                if ak and len(ak) <= 80:
                    seen_asst.append((ak, atoks))
                out.extend([u_msg, a_msg])
                i += 2
            else:
                out.append(hist[i])
                i += 1
        # Enforce strict user/assistant alternation when a user turn was kept without its assistant reply
        collapsed: List[Dict[str, str]] = []
        for m in out:
            if collapsed and collapsed[-1]["role"] == "user" and m["role"] == "user":
                collapsed[-1] = {"role": "user", "content": collapsed[-1]["content"] + "\n" + m["content"]}
            else:
                collapsed.append(m)
        collapsed.append(messages[-1])
        return collapsed, skipped, reasons

    def build_prompt_ids(
        self,
        messages: Sequence[Dict[str, Any]],
        tokenizer: Any,
        max_new_tokens: int = 180,
        memory_note: str = "",
        rag_note: str = "",
        drop_stale_repeats: bool = False,
        recent_pairs_only: Optional[int] = None,
    ) -> BuildResultV15:
        prompt_budget = self.block_size - int(max_new_tokens)
        if prompt_budget < 32:
            raise ValueError(f"block_size {self.block_size} - max_new_tokens {max_new_tokens} < 32")

        drop_reasons: List[str] = []
        clean_msgs: List[Dict[str, str]] = []
        for m in messages:
            if m.get("role") in ("user", "assistant"):
                # Never feed synthetic guard-blocked replies into model context!
                if m.get("guard_blocked"):
                    drop_reasons.append("excluded_abstention_guard_reply")
                    continue
                c = sanitize_user_text(str(m.get("content") or ""))
                if c:
                    clean_msgs.append({"role": m["role"], "content": c})
        if not clean_msgs or clean_msgs[-1]["role"] != "user":
            raise ValueError("Conversation must end with a non-empty user turn.")

        stale_skipped = 0
        if drop_stale_repeats:
            clean_msgs, stale_skipped, s_reasons = self._filter_stale_history(clean_msgs)
            drop_reasons.extend(s_reasons)

        win = self.max_turns_window if recent_pairs_only is None else (recent_pairs_only * 2 + 1)
        window = clean_msgs[-win:]
        dropped_win = len(clean_msgs) - len(window)
        if dropped_win > 0:
            drop_reasons.append(f"window_trim:{dropped_win}")
        while len(window) > 1 and window[0]["role"] != "user":
            window.pop(0)
            dropped_win += 1

        mem_tok_cost = len(encode_safe(tokenizer, memory_note, allow_special_tokens=False)) if memory_note else 0
        rag_tok_cost = len(encode_safe(tokenizer, rag_note, allow_special_tokens=False)) if rag_note else 0

        prefix_parts = [p.strip() for p in (memory_note, rag_note) if p and p.strip()]
        if prefix_parts:
            cur_u = window[-1]
            augmented_u = {"role": "user", "content": "\n".join(prefix_parts) + "\n" + cur_u["content"]}
            window = window[:-1] + [augmented_u]

        asst_hdr = encode_safe(tokenizer, "<|assistant|>\n", allow_special_tokens=True)
        # Critical v15 fix: match training serialization by appending <|eos|> after every prior assistant turn!
        encoded = [
            (m, self._encode_turn(tokenizer, m["role"], m["content"], include_eos=(self.eos_between_turns and m["role"] == "assistant")))
            for m in window
        ]

        dropped_budget = 0
        while len(encoded) > 1 and (sum(len(t) for _, t in encoded) + len(asst_hdr)) > prompt_budget:
            encoded.pop(0)
            dropped_budget += 1
            while len(encoded) > 1 and encoded[0][0]["role"] != "user":
                encoded.pop(0)
                dropped_budget += 1
        if dropped_budget > 0:
            drop_reasons.append(f"budget_trim:{dropped_budget}")

        truncated_current = False
        if (sum(len(t) for _, t in encoded) + len(asst_hdr)) > prompt_budget:
            cur_msg = encoded[-1][0]
            u_hdr = encode_safe(tokenizer, "<|user|>\n", allow_special_tokens=True)
            u_body = encode_safe(tokenizer, cur_msg["content"] + "\n", allow_special_tokens=False)
            keep = max(1, prompt_budget - len(u_hdr) - len(asst_hdr))
            p_ids = u_hdr + u_body[-keep:] + asst_hdr
            truncated_current = True
            kept = [cur_msg]
            drop_reasons.append("current_user_truncated")
        else:
            p_ids = [tid for _, t in encoded for tid in t] + asst_hdr
            kept = [m for m, _ in encoded]

        eos_id = getattr(tokenizer, "eos_id", 1)
        prior_asst_count = sum(1 for m in kept if m["role"] == "assistant")
        eos_ok = (not self.eos_between_turns) or (prior_asst_count == 0) or (p_ids.count(int(eos_id)) >= prior_asst_count)
        valid = len(kept) >= 1 and kept[0]["role"] == "user" and kept[-1]["role"] == "user"

        preview_parts = []
        for m in kept:
            if m["role"] == "assistant" and self.eos_between_turns:
                preview_parts.append(f"<|assistant|>\n{m['content']}\n<|eos|>")
            else:
                preview_parts.append(f"<|{m['role']}|>\n{m['content']}\n")
        preview = "".join(preview_parts) + "<|assistant|>\n"

        return BuildResultV15(
            token_ids=p_ids,
            kept_turns=kept,
            dropped_turns=dropped_win + dropped_budget,
            dropped_turn_reasons=drop_reasons,
            stale_assistant_turns_skipped=stale_skipped,
            memory_note=memory_note,
            memory_token_cost=mem_tok_cost,
            rag_note=rag_note,
            rag_token_cost=rag_tok_cost,
            prompt_budget=prompt_budget,
            truncated_current_user=truncated_current,
            role_sequence_valid=valid,
            eos_after_prior_assistant=eos_ok,
            preview_text=preview,
        )


@dataclass
class ChatSessionV15:
    """Full-trace session supporting 'raw_baseline' | 'memory' | 'memory_rag'.

    Key v15 guarantee: `abstention_guard` replies NEVER enter `self.history`!
    """

    engine: ConversationEngineV15
    tokenizer: Any
    generate_fn: Callable[[List[int], Dict[str, Any]], Tuple[List[int], str]]
    decoding: Dict[str, Any]
    mode: str = "raw_baseline"
    memory: StructuredSessionMemory = field(default_factory=StructuredSessionMemory)
    retriever: Any = None
    history: List[Dict[str, Any]] = field(default_factory=list)
    transcript: List[Dict[str, Any]] = field(default_factory=list)
    checkpoint_sha256: str = ""
    tokenizer_sha256: str = ""

    def reset(self) -> None:
        self.memory.reset()
        self.history.clear()
        self.transcript.clear()

    def send(self, user_message: str, turn_id: Optional[str] = None) -> Dict[str, Any]:
        clean_u = sanitize_user_text(user_message)
        if not clean_u:
            raise ValueError("Empty user message.")
        turn_idx = len(self.transcript) + 1
        history_before_count = len(self.history)

        mem_note = ""
        rag_note = ""
        rag_sources: List[str] = []
        abstention_guard_triggered = False
        if self.mode in ("memory", "memory_rag"):
            self.memory.ingest_user_turn(clean_u, turn_idx)
            mem_note = self.memory.render_relevant_notes(clean_u, max_facts=4)

        # App-layer abstention guard: NEVER runs in raw_baseline, NEVER pollutes self.history!
        if self.mode in ("memory", "memory_rag") and clean_u.endswith("?") and self.memory.has_unknown_private_request(clean_u):
            abstention_guard_triggered = True
            reply = "I don't have access to private personal details or live real-time data, so I can't answer that."
            # Do NOT append guard reply (or its trigger question) to self.history so subsequent
            # non-private math/travel/QA turns are NEVER contaminated!
            rec = {
                "turn_index": turn_idx,
                "turn_id": turn_id or f"turn_{turn_idx:02d}",
                "mode": self.mode,
                "user": clean_u,
                "assistant": reply,
                "prompt_tokens": 0,
                "prompt_budget": self.engine.block_size - int(self.decoding.get("max_new_tokens", 180)),
                "history_len_before_trim": history_before_count,
                "dropped_turns": 0,
                "dropped_turn_reasons": ["guard_blocked_isolated_from_history"],
                "stale_assistant_turns_skipped": 0,
                "truncated_current_user": False,
                "eos_after_prior_assistant": True,
                "abstention_guard_triggered": True,
                "memory_note": "",
                "memory_token_cost": 0,
                "memory_state_snapshot": self.memory.snapshot(),
                "rag_note": "",
                "rag_token_cost": 0,
                "rag_sources": [],
                "prompt_preview": "[APPLICATION_ABSTENTION_GUARD_ISOLATED]",
                "prompt_token_ids": [],
                "generated_token_ids": [],
                "generated_tokens": 0,
                "stop_reason": "abstention_guard",
                "runtime_sec": 0.0,
                "decoding": dict(self.decoding),
                "checkpoint_sha256": self.checkpoint_sha256,
                "tokenizer_sha256": self.tokenizer_sha256,
                "error": None,
            }
            self.transcript.append(rec)
            return rec

        self.history.append({"role": "user", "content": clean_u})

        if self.mode == "memory_rag" and self.retriever is not None and getattr(self.retriever, "is_available", False):
            hits = self.retriever.search_confident(clean_u, top_k=1)
            if hits:
                h = hits[0]
                hdr = "Retrieved reference" if h.get("authoritative") else "UNVERIFIED experimental draft note (not human-verified)"
                rag_note = f"{hdr} ({h['source']}): {h['fact']}"
                rag_sources = [f"{h['doc_id']} ({h['source']}, auth={bool(h.get('authoritative'))}, status={h.get('fact_check_status','unreviewed')}, score={h['score']:.2f})"]

        built = self.engine.build_prompt_ids(
            self.history,
            self.tokenizer,
            max_new_tokens=int(self.decoding.get("max_new_tokens", 180)),
            memory_note=mem_note,
            rag_note=rag_note,
            drop_stale_repeats=(self.mode in ("memory", "memory_rag")),
            recent_pairs_only=(2 if self.mode in ("memory", "memory_rag") else None),
        )

        t0 = time.perf_counter()
        gen_error = None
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
        rec = {
            "turn_index": turn_idx,
            "turn_id": turn_id or f"turn_{turn_idx:02d}",
            "mode": self.mode,
            "user": clean_u,
            "assistant": reply,
            "prompt_tokens": len(built.token_ids),
            "prompt_budget": built.prompt_budget,
            "history_len_before_trim": history_before_count + 1,
            "dropped_turns": built.dropped_turns,
            "dropped_turn_reasons": built.dropped_turn_reasons,
            "stale_assistant_turns_skipped": built.stale_assistant_turns_skipped,
            "truncated_current_user": built.truncated_current_user,
            "eos_after_prior_assistant": built.eos_after_prior_assistant,
            "abstention_guard_triggered": abstention_guard_triggered,
            "memory_note": mem_note,
            "memory_token_cost": built.memory_token_cost,
            "memory_state_snapshot": self.memory.snapshot() if self.mode in ("memory", "memory_rag") else {},
            "rag_note": rag_note,
            "rag_token_cost": built.rag_token_cost,
            "rag_sources": rag_sources,
            "prompt_preview": built.preview_text,
            "prompt_token_ids": list(built.token_ids),
            "generated_token_ids": list(gen_ids),
            "generated_tokens": len(gen_ids),
            "stop_reason": stop_reason,
            "runtime_sec": elapsed,
            "decoding": dict(self.decoding),
            "checkpoint_sha256": self.checkpoint_sha256,
            "tokenizer_sha256": self.tokenizer_sha256,
            "error": gen_error,
        }
        self.transcript.append(rec)
        return rec
