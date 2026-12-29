"""Fast from-scratch byte-level BPE tokenizer with special chat tokens."""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

SPECIAL_TOKENS = ["<|pad|>", "<|eos|>", "<|user|>", "<|assistant|>"]
PRETOKENIZE_RE = re.compile(r" ?[A-Za-z]+| ?[0-9]+| ?[^\sA-Za-z0-9]+|\n+|\s+")
SPECIAL_SPLIT_RE = re.compile("(" + "|".join(re.escape(t) for t in SPECIAL_TOKENS) + ")")


def _merge_pair(seq: tuple[int, ...], pair: tuple[int, int], new_id: int) -> tuple[int, ...]:
    out: list[int] = []
    i = 0
    n = len(seq)
    a, b = pair
    while i < n:
        if i + 1 < n and seq[i] == a and seq[i + 1] == b:
            out.append(new_id)
            i += 2
        else:
            out.append(seq[i])
            i += 1
    return tuple(out)


class ByteBPETokenizer:
    """Lossless byte-level BPE tokenizer with exact special token handling."""

    def __init__(self, merges: list[tuple[int, int, int]] | None = None) -> None:
        self.special_to_id: dict[str, int] = {tok: i for i, tok in enumerate(SPECIAL_TOKENS)}
        self.id_to_special: dict[int, str] = {i: tok for i, tok in enumerate(SPECIAL_TOKENS)}
        self.byte_offset = len(SPECIAL_TOKENS)
        self.merges: list[tuple[int, int, int]] = merges or []
        self.merge_map: dict[tuple[int, int], int] = {(a, b): new_id for a, b, new_id in self.merges}

        # Build byte decoding table for fast decode()
        self.token_bytes: dict[int, bytes] = {
            self.byte_offset + b: bytes([b]) for b in range(256)
        }
        for a, b, new_id in self.merges:
            self.token_bytes[new_id] = self.token_bytes[a] + self.token_bytes[b]

    @property
    def vocab_size(self) -> int:
        return self.byte_offset + 256 + len(self.merges)

    @property
    def eos_id(self) -> int:
        return self.special_to_id["<|eos|>"]

    @property
    def pad_id(self) -> int:
        return self.special_to_id["<|pad|>"]

    @classmethod
    def train(cls, text: str, vocab_size: int = 1024, max_chars: int = 1_500_000) -> "ByteBPETokenizer":
        """Train BPE merges on pre-tokenized chunk frequencies."""
        sample = text[:max_chars]
        counts: Counter[tuple[int, ...]] = Counter()
        for segment in SPECIAL_SPLIT_RE.split(sample):
            if not segment or segment in SPECIAL_TOKENS:
                continue
            for piece in PRETOKENIZE_RE.findall(segment):
                ids = tuple(len(SPECIAL_TOKENS) + b for b in piece.encode("utf-8"))
                if ids:
                    counts[ids] += 1

        # Keep most frequent chunks for fast training
        word_freqs = dict(counts.most_common(12_000))
        num_merges = max(0, vocab_size - len(SPECIAL_TOKENS) - 256)
        next_id = len(SPECIAL_TOKENS) + 256
        merges: list[tuple[int, int, int]] = []

        for step in range(num_merges):
            pair_counts: Counter[tuple[int, int]] = Counter()
            for seq, freq in word_freqs.items():
                if len(seq) < 2:
                    continue
                for i in range(len(seq) - 1):
                    pair_counts[(seq[i], seq[i + 1])] += freq
            if not pair_counts:
                break
            best_pair, best_freq = pair_counts.most_common(1)[0]
            if best_freq < 2:
                break

            a, b = best_pair
            new_word_freqs: dict[tuple[int, ...], int] = {}
            for seq, freq in word_freqs.items():
                if len(seq) >= 2 and a in seq and b in seq:
                    new_seq = _merge_pair(seq, best_pair, next_id)
                else:
                    new_seq = seq
                new_word_freqs[new_seq] = new_word_freqs.get(new_seq, 0) + freq
            word_freqs = new_word_freqs
            merges.append((a, b, next_id))
            next_id += 1

        return cls(merges=merges)

    def encode(self, text: str) -> list[int]:
        ids: list[int] = []
        cache: dict[str, list[int]] = {}
        merge_map = self.merge_map
        offset = self.byte_offset

        for segment in SPECIAL_SPLIT_RE.split(text):
            if not segment:
                continue
            sp = self.special_to_id.get(segment)
            if sp is not None:
                ids.append(sp)
                continue
            for piece in PRETOKENIZE_RE.findall(segment):
                cached = cache.get(piece)
                if cached is not None:
                    ids.extend(cached)
                    continue
                seq = [offset + b for b in piece.encode("utf-8")]
                while len(seq) >= 2:
                    # Find lowest-ID (earliest learned) valid merge pair
                    best_rank = None
                    best_pair = None
                    for i in range(len(seq) - 1):
                        pair = (seq[i], seq[i + 1])
                        rank = merge_map.get(pair)
                        if rank is not None and (best_rank is None or rank < best_rank):
                            best_rank = rank
                            best_pair = pair
                    if best_pair is None or best_rank is None:
                        break
                    a, b = best_pair
                    new_seq: list[int] = []
                    i = 0
                    while i < len(seq):
                        if i + 1 < len(seq) and seq[i] == a and seq[i + 1] == b:
                            new_seq.append(best_rank)
                            i += 2
                        else:
                            new_seq.append(seq[i])
                            i += 1
                    seq = new_seq
                cache[piece] = seq
                ids.extend(seq)
        return ids

    def decode(self, ids: list[int]) -> str:
        parts: list[str] = []
        buf = bytearray()
        for tid in ids:
            sp = self.id_to_special.get(tid)
            if sp is not None:
                if buf:
                    parts.append(buf.decode("utf-8", errors="replace"))
                    buf.clear()
                parts.append(sp)
            else:
                b = self.token_bytes.get(tid)
                if b is not None:
                    buf.extend(b)
        if buf:
            parts.append(buf.decode("utf-8", errors="replace"))
        return "".join(parts)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "special_tokens": SPECIAL_TOKENS,
            "merges": self.merges,
        }
        path.write_text(json.dumps(payload), encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "ByteBPETokenizer":
        payload = json.loads(path.read_text(encoding="utf-8"))
        merges = [(int(a), int(b), int(nid)) for a, b, nid in payload["merges"]]
        return cls(merges=merges)
