import ast
from pathlib import Path

CHAT = Path(__file__).resolve().parents[1] / "scripts" / "chat.py"

def test_chat_has_bounded_history_and_exit_commands():
    source = CHAT.read_text(encoding="utf-8")
    assert "history[-8:]" in source and "/exit" in source

def test_chat_warns_experimental_and_uses_controls():
    source = CHAT.read_text(encoding="utf-8")
    assert "EXPERIMENTAL" in source
    assert "repetition_penalty" in source and "no_repeat_ngram_size" in source
    ast.parse(source)
