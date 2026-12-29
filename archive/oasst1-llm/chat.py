"""Generate replies or chat with the trained oasst1 MiniGPT model."""

from __future__ import annotations

import argparse
from pathlib import Path

import torch

from model import GPTConfig, MiniGPT
from tokenizer import ByteBPETokenizer

ROOT = Path(__file__).resolve().parent


def load_model(ckpt_path: Path, device: torch.device) -> MiniGPT:
    ckpt = torch.load(ckpt_path, map_location=device, weights_only=True)
    config = GPTConfig(**ckpt["config"])
    model = MiniGPT(config).to(device)
    model.load_state_dict(ckpt["model"])
    model.eval()
    return model


def reply(
    model: MiniGPT,
    tokenizer: ByteBPETokenizer,
    prompt: str,
    device: torch.device,
    max_new_tokens: int = 120,
    temperature: float = 0.8,
    top_k: int = 40,
    repetition_penalty: float = 1.15,
) -> str:
    formatted = f"<|user|>\n{prompt.strip()}\n<|assistant|>\n"
    prompt_ids = tokenizer.encode(formatted)
    idx = torch.tensor([prompt_ids], dtype=torch.long, device=device)
    out = model.generate(
        idx,
        max_new_tokens=max_new_tokens,
        temperature=temperature,
        top_k=top_k,
        repetition_penalty=repetition_penalty,
        eos_id=tokenizer.eos_id,
    )
    new_ids = out[0, len(prompt_ids) :].tolist()
    text = tokenizer.decode(new_ids)
    for stop_tok in ("<|eos|>", "<|user|>"):
        if stop_tok in text:
            text = text.split(stop_tok, 1)[0]
    return text.strip()


def main() -> None:
    parser = argparse.ArgumentParser(description="Chat with your trained oasst1 MiniGPT model.")
    parser.add_argument("--checkpoint", type=Path, default=ROOT / "checkpoints" / "best.pt")
    parser.add_argument("--tokenizer", type=Path, default=ROOT / "data" / "tokenizer.json")
    parser.add_argument("--prompt", type=str, default=None)
    parser.add_argument("--max-new-tokens", type=int, default=120)
    parser.add_argument("--temperature", type=float, default=0.8)
    parser.add_argument("--top-k", type=int, default=40)
    parser.add_argument("--repetition-penalty", type=float, default=1.15)
    args = parser.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    tokenizer = ByteBPETokenizer.load(args.tokenizer)
    model = load_model(args.checkpoint, device)

    if args.prompt is not None:
        print(reply(model, tokenizer, args.prompt, device, args.max_new_tokens, args.temperature, args.top_k, args.repetition_penalty))
        return

    print("Interactive chat (type 'exit' or 'quit' to stop)")
    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if user_input.lower() in {"exit", "quit"}:
            break
        if not user_input:
            continue
        ans = reply(model, tokenizer, user_input, device, args.max_new_tokens, args.temperature, args.top_k, args.repetition_penalty)
        print(f"Model: {ans}")


if __name__ == "__main__":
    main()
