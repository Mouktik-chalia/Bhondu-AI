"""Quick interactive demo script for Bhondu AI's custom BPE tokenizer."""

from __future__ import annotations

from bhondu_ai.tokenizer import BPETokenizer


def main() -> None:
    tokenizer = BPETokenizer.load("data/tokenizer")
    print(f"loaded vocab: {tokenizer.get_vocab_size()}\n")

    while True:
        try:
            text = input("Enter text: ")
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break
        if not text:
            print("Bye!")
            break

        token_ids = tokenizer.encode(text)
        decoded = tokenizer.decode(token_ids)
        tokens = [tokenizer.get_token(tid) for tid in token_ids]

        print(f"Token IDs ({len(token_ids)}): {token_ids}")
        print(f"Tokens:         {tokens}")
        print(f"Decoded:        {decoded}")
        print(f"Exact match:    {decoded == text}\n")


if __name__ == "__main__":
    main()
