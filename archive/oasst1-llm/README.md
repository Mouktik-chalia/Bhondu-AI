# oasst1-llm

A lightweight, CPU-friendly **from-scratch** decoder-only Transformer (`MiniGPT`) trained locally on the OpenAssistant (`oasst1`) dataset at `C:\Users\Mouktik\Desktop\oasst1`.

Reuses your existing PyTorch virtual environment at `..\bhondu-ai\.venv`.

## Quick Start (PowerShell)

```powershell
$PY = "c:\Users\Mouktik\Desktop\LLM\bhondu-ai\.venv\Scripts\python.exe"
cd "c:\Users\Mouktik\Desktop\LLM\oasst1-llm"

# 1. Prepare clean English conversations from oasst1
& $PY prepare_data.py

# 2. Train tokenizer + tiny GPT model on CPU
& $PY train.py --steps 600 --vocab-size 1024 --max-train-chars 3000000

# 3. Chat or run a single prompt
& $PY chat.py --prompt "What is Python?"
& $PY chat.py
```

## Notes
- This trains from **random initial weights** (no pretrained weights or tokenizers).
- Expect coherent formatting (`<|user|>` / `<|assistant|>`) and simple English phrasing from a ~1M parameter CPU demo — for strong assistant quality, train longer on a GPU or fine-tune a pretrained base model.
