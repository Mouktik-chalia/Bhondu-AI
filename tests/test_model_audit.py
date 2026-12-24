# ruff: noqa
import torch
from bhondu_ai.config import ModelConfig
from bhondu_ai.model import BhonduTransformerLM

def test_shapes_gradients_and_padding_ignore():
    cfg = ModelConfig(vocab_size=32, context_length=8, n_layers=2, n_heads=2, d_model=16, dropout=0.0)
    model = BhonduTransformerLM(cfg); model.eval(); ids = torch.tensor([[1, 2, 3, 4], [1, 2, 0, 0]], dtype=torch.long)
    logits, loss = model(ids, ids, attention_mask=torch.tensor([[1,1,1,1],[1,1,0,0]]), pad_token_id=0)
    assert logits.shape == (2, 4, 32) and torch.isfinite(loss)
    loss.backward(); assert all(p.grad is None or torch.isfinite(p.grad).all() for p in model.parameters())

def test_causal_future_tokens_do_not_change_prefix_logits():
    torch.manual_seed(3); model = BhonduTransformerLM(ModelConfig(vocab_size=32, context_length=8, n_layers=1, n_heads=2, d_model=16, dropout=0.0)); model.eval()
    a = model(torch.tensor([[1,2,3,4]]) )[0]; b = model(torch.tensor([[1,2,3,4,9,10]]) )[0]
    assert torch.allclose(a[:, :4], b[:, :4], atol=1e-6)

def test_invalid_input_and_context_are_rejected():
    model = BhonduTransformerLM(ModelConfig(vocab_size=16, context_length=4, n_layers=1, n_heads=1, d_model=8))
    try: model(torch.ones((1, 2), dtype=torch.int32)); raise AssertionError
    except ValueError: pass
    try: model(torch.ones((1, 5), dtype=torch.long)); raise AssertionError
    except ValueError: pass
