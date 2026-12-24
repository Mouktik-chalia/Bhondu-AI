# ruff: noqa
import pytest
import torch
from bhondu_ai.config import ModelConfig
from bhondu_ai.generation import generate_tokens
from bhondu_ai.model import BhonduTransformerLM

def model():
    torch.manual_seed(2); return BhonduTransformerLM(ModelConfig(vocab_size=20, context_length=8, n_layers=1, n_heads=1, d_model=8, dropout=0.0))

def test_repetition_controls_and_seed():
    m = model(); a, _ = generate_tokens(m, [1,2], 4, temperature=0, repetition_penalty=1.2, no_repeat_ngram_size=2, seed=4); b, _ = generate_tokens(m, [1,2], 4, temperature=0, repetition_penalty=1.2, no_repeat_ngram_size=2, seed=4); assert torch.equal(a,b)

def test_min_tokens_and_stop_sequence():
    out, stopped = generate_tokens(model(), [1,2], 4, temperature=0, min_new_tokens=2, stop_token_sequences=[[0]])
    assert out.size(1) >= 4

def test_invalid_controls():
    with pytest.raises(ValueError): generate_tokens(model(), [1], 2, repetition_penalty=0.5)
    with pytest.raises(ValueError): generate_tokens(model(), [1], 2, min_new_tokens=3)
