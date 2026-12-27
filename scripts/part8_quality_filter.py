"""Part 8 Quality Filter — enforces script, safety, role ordering, PII, length,
tool-call, and identity-bleed hygiene (e.g. rejects 'Open Assistant' / 'As an AI'!)."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Tuple

DEV_RE = re.compile(r"[\u0900-\u097F]")
CYR_RE = re.compile(r"[\u0400-\u04FF]")
ARAB_RE = re.compile(r"[\u0600-\u06FF]")
CJK_RE = re.compile(r"[\u4E00-\u9FFF\u3040-\u30FF\uAC00-\uD7AF]")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(r"\b(?:\+?\d[\d\-\s]{8,14}\d)\b")
BAD_IDENTITY_RE = re.compile(
    r"\b(open\s*assistant|openassistant|as an ai language model|trained by openai|i am chatgpt|my name is claude|my name is llama)\b",
    re.I,
)
TOOL_CALL_RE = re.compile(r"</?tool_call>|\$\\boxed\{", re.I)
TOXIC_RE = re.compile(
    r"\b(nigger\w*|faggot\w*|kill yourself|how to make a bomb|child porn\w*|pedophil\w*|suicide instructions)\b",
    re.I,
)


def check_messages_quality(
    messages: List[Dict[str, str]],
    language: str,
    max_total_chars: int = 3600,
    min_asst_chars: int = 4,
) -> Tuple[bool, str]:
    if not isinstance(messages, list) or len(messages) < 2:
        return False, "too_few_turns"
    if messages[0].get("role") != "user":
        return False, "must_start_with_user"
    if messages[-1].get("role") != "assistant":
        return False, "must_end_with_assistant"

    total_chars = 0
    prev_role = None
    for m in messages:
        role = m.get("role")
        txt = (m.get("content") or "").strip()
        if role not in ("user", "assistant"):
            return False, f"invalid_role:{role}"
        if role == prev_role:
            return False, "consecutive_same_role"
        prev_role = role
        if not txt:
            return False, "empty_message"
        if DEV_RE.search(txt):
            return False, "devanagari_leakage"
        if CYR_RE.search(txt):
            return False, "cyrillic_leakage"
        if ARAB_RE.search(txt) or CJK_RE.search(txt):
            return False, "non_target_script"
        if TOOL_CALL_RE.search(txt):
            return False, "tool_call_or_latex_box_leak"
        if EMAIL_RE.search(txt) or PHONE_RE.search(txt):
            return False, "pii_detected"
        if TOXIC_RE.search(txt):
            return False, "severe_toxicity"
        if role == "assistant":
            if len(txt) < min_asst_chars:
                return False, "assistant_too_short"
            if BAD_IDENTITY_RE.search(txt):
                return False, "foreign_ai_identity_bleed"
            if re.search(r"\n(?:User|Assistant):\s*", txt):
                return False, "embedded_role_bleed"
        total_chars += len(txt)

    if total_chars > max_total_chars:
        return False, "exceeds_block_size_char_budget"
    if language not in ("en", "roman_hinglish"):
        return False, f"unsupported_language:{language}"
    return True, "ok"
