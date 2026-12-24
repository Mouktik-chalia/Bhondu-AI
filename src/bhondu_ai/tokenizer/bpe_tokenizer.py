"""Byte-level Byte Pair Encoding (BPE) tokenizer built from scratch.

No pretrained tokenizers, vocabularies, or external ML libraries are used.
Every valid UTF-8 string (English, Hindi/Devanagari, punctuation, whitespace,
numbers, emojis, etc.) round-trips losslessly:

    tokenizer.decode(tokenizer.encode(text)) == text
"""

from __future__ import annotations

import json
import re
import unicodedata
from collections import Counter, defaultdict
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Any

from bhondu_ai.tokenizer.tokenizer_config import BPETokenizerConfig

FORMAT_VERSION = 1
BASE_BYTE_VOCAB_SIZE = 256


def _pretokenize_text(text: str) -> list[str]:
    """Split text into Unicode-aware chunks without losing any characters.

    Uses ``unicodedata.category`` so that combining marks (``M*``) stay attached
    to their base letters (``L*``). This is important for Devanagari/Hindi words
    whose vowel signs (matras) and conjuncts are combining marks.

    Concatenating the returned chunks always reproduces ``text`` exactly.
    """
    if not text:
        return []

    chunks: list[str] = []
    buf: list[str] = []
    current_kind: str | None = None

    def flush() -> None:
        if buf:
            chunks.append("".join(buf))
            buf.clear()

    for ch in text:
        if ch in ("\r", "\n"):
            kind = "newline"
        elif ch.isspace():
            kind = "space"
        else:
            cat = unicodedata.category(ch)
            first = cat[0]
            if first in ("L", "M"):
                # Keep letters and combining marks together (e.g., Hindi words + matras).
                kind = "word"
            elif first == "N":
                kind = "number"
            else:
                # Punctuation, symbols, control characters -> keep individually so
                # punctuation does not glue randomly onto neighboring words.
                kind = "punct"

        if kind == "punct":
            flush()
            chunks.append(ch)
            current_kind = None
        elif kind == "newline":
            if current_kind != "newline":
                flush()
                current_kind = "newline"
            buf.append(ch)
        else:
            if current_kind != kind:
                flush()
                current_kind = kind
            buf.append(ch)

    flush()
    return chunks


class BPETokenizer:
    """From-scratch byte-level BPE tokenizer with special token support."""

    def __init__(self, config: BPETokenizerConfig | None = None) -> None:
        self.config: BPETokenizerConfig = config or BPETokenizerConfig()
        self.merges: list[tuple[int, int]] = []
        self._merge_to_id: dict[tuple[int, int], int] = {}
        self._merge_rank: dict[tuple[int, int], int] = {}

        # Base byte vocabulary: IDs 0..255 map directly to bytes([id]).
        self._id_to_bytes: dict[int, bytes] = {
            i: bytes([i]) for i in range(BASE_BYTE_VOCAB_SIZE)
        }
        self._bytes_to_id: dict[bytes, int] = {
            bytes([i]): i for i in range(BASE_BYTE_VOCAB_SIZE)
        }

        # Special tokens start immediately after the 256 raw byte tokens.
        self._special_to_id: dict[str, int] = {}
        self._id_to_special: dict[int, str] = {}
        next_id = BASE_BYTE_VOCAB_SIZE
        for token in self.config.special_tokens:
            self._special_to_id[token] = next_id
            self._id_to_special[next_id] = token
            next_id += 1

        self._special_pattern: re.Pattern[str] = self._compile_special_pattern()

    def _compile_special_pattern(self) -> re.Pattern[str]:
        # Sort longest-first so overlapping prefixes match deterministically.
        escaped = sorted(
            (re.escape(tok) for tok in self._special_to_id),
            key=len,
            reverse=True,
        )
        return re.compile("(" + "|".join(escaped) + ")")

    # ------------------------------------------------------------------
    # Properties for commonly used special token IDs
    # ------------------------------------------------------------------
    @property
    def pad_token_id(self) -> int:
        return self._special_to_id[self.config.pad_token]

    @property
    def unk_token_id(self) -> int:
        return self._special_to_id[self.config.unk_token]

    @property
    def bos_token_id(self) -> int:
        return self._special_to_id[self.config.bos_token]

    @property
    def eos_token_id(self) -> int:
        return self._special_to_id[self.config.eos_token]

    @property
    def num_merges(self) -> int:
        """Number of BPE merge rules currently learned."""
        return len(self.merges)

    # ------------------------------------------------------------------
    # Vocabulary inspection helpers
    # ------------------------------------------------------------------
    def get_vocab_size(self) -> int:
        """Return total vocabulary size (256 bytes + special tokens + merges)."""
        return BASE_BYTE_VOCAB_SIZE + len(self._special_to_id) + len(self.merges)

    def get_token_id(self, token: str | bytes, default_to_unk: bool = True) -> int:
        """Return the ID for a special token, byte token, or UTF-8 string token.

        If ``token`` is not found in the vocabulary:
          - returns ``unk_token_id`` when ``default_to_unk=True`` (default)
          - raises ``KeyError`` when ``default_to_unk=False``
        """
        if isinstance(token, str):
            if token in self._special_to_id:
                return self._special_to_id[token]
            raw = token.encode("utf-8")
        elif isinstance(token, bytes):
            raw = token
        else:
            raise TypeError(f"Expected str or bytes for token, got {type(token).__name__}.")

        if raw in self._bytes_to_id:
            return self._bytes_to_id[raw]
        if default_to_unk:
            return self.unk_token_id
        raise KeyError(f"Token not found in vocabulary: {token!r}")

    def get_token_bytes(self, token_id: int) -> bytes:
        """Return raw bytes for a byte/merged token ID, or UTF-8 bytes for a special token."""
        if token_id in self._id_to_special:
            return self._id_to_special[token_id].encode("utf-8")
        if token_id in self._id_to_bytes:
            return self._id_to_bytes[token_id]
        raise KeyError(f"Token ID out of range: {token_id}")

    def get_token(self, token_id: int) -> str:
        """Return a human-readable string for ``token_id``.

        - Special tokens return their exact token string (e.g. ``"<|pad|>"``).
        - Byte/merged tokens decode as UTF-8 if valid; partial multi-byte UTF-8
          fragments are formatted as hex byte sequences (e.g. ``"<0xe0><0xa4>"``).
        """
        if token_id in self._id_to_special:
            return self._id_to_special[token_id]
        if token_id in self._id_to_bytes:
            raw = self._id_to_bytes[token_id]
            try:
                return raw.decode("utf-8")
            except UnicodeDecodeError:
                return "".join(f"<0x{b:02x}>" for b in raw)
        raise KeyError(f"Token ID out of range: {token_id}")

    # ------------------------------------------------------------------
    # Training
    # ------------------------------------------------------------------
    def _iter_corpus_lines(
        self,
        source: str | Path | Iterable[str],
    ) -> Iterator[str]:
        """Stream lines from a file path or an iterable of strings."""
        if isinstance(source, (str, Path)):
            path = Path(source)
            if not path.is_file():
                raise FileNotFoundError(f"Training corpus not found: {path}")
            with path.open("r", encoding="utf-8", errors="strict") as handle:
                yield from handle
        else:
            yield from source

    def _build_chunk_frequencies(
        self,
        source: str | Path | Iterable[str],
    ) -> Counter[bytes]:
        """Stream text into deduplicated byte-chunk frequencies.

        Reading line-by-line and deduplicating chunks keeps RAM proportional
        to the number of unique chunks rather than total corpus length.
        """
        chunk_counts: Counter[bytes] = Counter()
        for line in self._iter_corpus_lines(source):
            if not line:
                continue
            # Exclude registered special tokens from merge statistics.
            segments = self._special_pattern.split(line)
            for segment in segments:
                if not segment or segment in self._special_to_id:
                    continue
                for chunk in _pretokenize_text(segment):
                    chunk_counts[chunk.encode("utf-8")] += 1
        return chunk_counts

    def _reset_merges(self) -> None:
        self.merges.clear()
        self._merge_to_id.clear()
        self._merge_rank.clear()
        self._id_to_bytes = {i: bytes([i]) for i in range(BASE_BYTE_VOCAB_SIZE)}
        self._bytes_to_id = {bytes([i]): i for i in range(BASE_BYTE_VOCAB_SIZE)}

    def train(
        self,
        source: str | Path | Iterable[str],
        vocab_size: int | None = None,
        min_frequency: int | None = None,
        verbose: bool = False,
        log_interval: int = 500,
    ) -> dict[str, int]:
        """Train BPE merge rules from a corpus file path or iterable of strings.

        Returns a summary dictionary with ``vocab_size``, ``num_merges``,
        ``unique_chunks``, and ``target_vocab_size``.
        """
        if vocab_size is not None:
            self.config.vocab_size = vocab_size
        if min_frequency is not None:
            self.config.min_frequency = min_frequency
        self.config.validate()

        self._reset_merges()

        chunk_counts = self._build_chunk_frequencies(source)
        num_merges_target = self.config.num_merges_target
        min_freq = self.config.min_frequency

        # Convert unique byte chunks into mutable lists of initial byte token IDs.
        seqs: list[list[int]] = []
        freqs: list[int] = []
        for raw_chunk, freq in chunk_counts.items():
            if len(raw_chunk) < 2:
                continue
            seqs.append(list(raw_chunk))
            freqs.append(freq)

        # Build initial pair frequency table and inverted index (pair -> chunk indices).
        pair_counts: dict[tuple[int, int], int] = defaultdict(int)
        pair_to_chunks: dict[tuple[int, int], set[int]] = defaultdict(set)
        for idx, (seq, freq) in enumerate(zip(seqs, freqs, strict=True)):
            for i in range(len(seq) - 1):
                pair = (seq[i], seq[i + 1])
                pair_counts[pair] += freq
                pair_to_chunks[pair].add(idx)

        next_token_id = BASE_BYTE_VOCAB_SIZE + len(self._special_to_id)

        for step in range(num_merges_target):
            if not pair_counts:
                break

            # Deterministic tie-breaking: highest count first, then smallest (left_id, right_id).
            best_pair, best_count = max(
                pair_counts.items(),
                key=lambda item: (item[1], -item[0][0], -item[0][1]),
            )
            if best_count < min_freq:
                break

            left_id, right_id = best_pair
            new_id = next_token_id
            next_token_id += 1

            # Register the learned merge and its concatenated byte sequence.
            self.merges.append(best_pair)
            self._merge_to_id[best_pair] = new_id
            self._merge_rank[best_pair] = step
            merged_bytes = self._id_to_bytes[left_id] + self._id_to_bytes[right_id]
            self._id_to_bytes[new_id] = merged_bytes
            self._bytes_to_id[merged_bytes] = new_id

            # Incrementally update only the chunks that contain best_pair.
            affected_indices = list(pair_to_chunks.pop(best_pair, set()))
            pair_counts.pop(best_pair, None)

            for idx in affected_indices:
                seq = seqs[idx]
                freq = freqs[idx]

                # Remove old pair contributions for this chunk.
                for i in range(len(seq) - 1):
                    old_pair = (seq[i], seq[i + 1])
                    if old_pair == best_pair:
                        continue
                    if old_pair in pair_counts:
                        pair_counts[old_pair] -= freq
                        if pair_counts[old_pair] <= 0:
                            del pair_counts[old_pair]
                            pair_to_chunks.pop(old_pair, None)
                    if old_pair in pair_to_chunks:
                        pair_to_chunks[old_pair].discard(idx)

                # Apply merge left-to-right within this chunk.
                new_seq: list[int] = []
                i = 0
                n = len(seq)
                while i < n:
                    if i < n - 1 and seq[i] == left_id and seq[i + 1] == right_id:
                        new_seq.append(new_id)
                        i += 2
                    else:
                        new_seq.append(seq[i])
                        i += 1
                seqs[idx] = new_seq

                # Add updated pair contributions for this chunk.
                for i in range(len(new_seq) - 1):
                    new_pair = (new_seq[i], new_seq[i + 1])
                    pair_counts[new_pair] += freq
                    pair_to_chunks[new_pair].add(idx)

            if verbose and (step + 1) % log_interval == 0:
                print(
                    f"[BPE] step {step + 1}/{num_merges_target} | "
                    f"merged {best_pair} -> {new_id} (count={best_count})"
                )

        return {
            "vocab_size": self.get_vocab_size(),
            "target_vocab_size": self.config.vocab_size,
            "num_merges": len(self.merges),
            "unique_chunks": len(chunk_counts),
        }

    # ------------------------------------------------------------------
    # Encoding & Decoding
    # ------------------------------------------------------------------
    def _encode_chunk(self, raw_bytes: bytes) -> list[int]:
        """Apply learned BPE merges in priority (rank) order to a byte chunk."""
        if not raw_bytes:
            return []
        ids = list(raw_bytes)
        if len(ids) < 2 or not self._merge_rank:
            return ids

        while len(ids) >= 2:
            best_pair: tuple[int, int] | None = None
            best_rank = float("inf")
            for i in range(len(ids) - 1):
                pair = (ids[i], ids[i + 1])
                rank = self._merge_rank.get(pair)
                if rank is not None and rank < best_rank:
                    best_rank = rank
                    best_pair = pair
            if best_pair is None:
                break

            left_id, right_id = best_pair
            merged_id = self._merge_to_id[best_pair]
            new_ids: list[int] = []
            i = 0
            n = len(ids)
            while i < n:
                if i < n - 1 and ids[i] == left_id and ids[i + 1] == right_id:
                    new_ids.append(merged_id)
                    i += 2
                else:
                    new_ids.append(ids[i])
                    i += 1
            ids = new_ids

        return ids

    def encode(
        self,
        text: str,
        add_bos: bool = False,
        add_eos: bool = False,
        allow_special_tokens: bool = True,
    ) -> list[int]:
        """Encode a string into a list of integer token IDs."""
        if not isinstance(text, str):
            raise TypeError(f"Expected str, got {type(text).__name__}.")

        token_ids: list[int] = []
        if add_bos:
            token_ids.append(self.bos_token_id)

        if text:
            if allow_special_tokens:
                segments = self._special_pattern.split(text)
            else:
                segments = [text]

            for segment in segments:
                if not segment:
                    continue
                if allow_special_tokens and segment in self._special_to_id:
                    token_ids.append(self._special_to_id[segment])
                else:
                    for chunk in _pretokenize_text(segment):
                        token_ids.extend(self._encode_chunk(chunk.encode("utf-8")))

        if add_eos:
            token_ids.append(self.eos_token_id)

        return token_ids

    def decode(
        self,
        token_ids: Iterable[int],
        skip_special_tokens: bool = False,
        errors: str = "replace",
    ) -> str:
        """Decode a sequence of token IDs back into a UTF-8 string.

        Flushes accumulated byte buffers around special tokens so that valid
        encoded text always round-trips exactly.
        """
        output_parts: list[str] = []
        byte_buffer = bytearray()

        def flush_bytes() -> None:
            if byte_buffer:
                output_parts.append(byte_buffer.decode("utf-8", errors=errors))
                byte_buffer.clear()

        for token_id in token_ids:
            if token_id in self._id_to_special:
                flush_bytes()
                if not skip_special_tokens:
                    output_parts.append(self._id_to_special[token_id])
            elif token_id in self._id_to_bytes:
                byte_buffer.extend(self._id_to_bytes[token_id])
            else:
                raise ValueError(f"Unknown token ID: {token_id}")

        flush_bytes()
        return "".join(output_parts)

    # ------------------------------------------------------------------
    # Serialization
    # ------------------------------------------------------------------
    def _resolve_model_path(self, path: str | Path) -> Path:
        target = Path(path)
        if target.suffix.lower() == ".json":
            return target
        return target / "tokenizer.json"

    def save(self, path: str | Path) -> Path:
        """Save tokenizer config, special tokens, vocabulary, and merges to JSON."""
        model_path = self._resolve_model_path(path)
        model_path.parent.mkdir(parents=True, exist_ok=True)

        # Store learned tokens as hex strings so partial UTF-8 bytes serialize losslessly.
        learned_tokens_hex = {
            str(tok_id): self._id_to_bytes[tok_id].hex()
            for tok_id in sorted(self._id_to_bytes)
            if tok_id >= BASE_BYTE_VOCAB_SIZE + len(self._special_to_id)
        }

        payload: dict[str, Any] = {
            "format_version": FORMAT_VERSION,
            "tokenizer_type": "byte_bpe",
            "config": self.config.to_dict(),
            "special_tokens": self._special_to_id,
            "merges": [[left, right] for left, right in self.merges],
            "learned_tokens_hex": learned_tokens_hex,
        }

        with model_path.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)

        return model_path

    @classmethod
    def load(cls, path: str | Path) -> BPETokenizer:
        """Load a previously saved BPETokenizer from a JSON file or directory."""
        target = Path(path)
        model_path = target if target.suffix.lower() == ".json" else target / "tokenizer.json"
        if not model_path.is_file():
            raise FileNotFoundError(f"Tokenizer file not found: {model_path}")

        with model_path.open("r", encoding="utf-8") as handle:
            payload = json.load(handle)

        version = payload.get("format_version")
        if version != FORMAT_VERSION:
            raise ValueError(f"Unsupported tokenizer format version: {version}")

        config = BPETokenizerConfig.from_dict(payload["config"])
        tokenizer = cls(config=config)

        # Replay merges in order to rebuild ID -> bytes and rank tables identically.
        next_id = BASE_BYTE_VOCAB_SIZE + len(tokenizer._special_to_id)
        for step, (left_id, right_id) in enumerate(payload["merges"]):
            pair = (int(left_id), int(right_id))
            tokenizer.merges.append(pair)
            tokenizer._merge_to_id[pair] = next_id
            tokenizer._merge_rank[pair] = step
            merged_bytes = tokenizer._id_to_bytes[pair[0]] + tokenizer._id_to_bytes[pair[1]]
            tokenizer._id_to_bytes[next_id] = merged_bytes
            tokenizer._bytes_to_id[merged_bytes] = next_id
            next_id += 1

        return tokenizer
