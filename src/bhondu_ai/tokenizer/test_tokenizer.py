"""Comprehensive unit tests for Bhondu AI's custom byte-level BPE tokenizer.

Run with:
    python -m unittest discover -s src/bhondu_ai/tokenizer -p "test_*.py" -v
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from bhondu_ai.tokenizer.bpe_tokenizer import BPETokenizer
from bhondu_ai.tokenizer.tokenizer_config import BPETokenizerConfig

SAMPLE_CORPUS_PATH = (
    Path(__file__).resolve().parents[3] / "tests" / "data" / "sample_corpus.txt"
)


class TestBPETokenizer(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.config = BPETokenizerConfig(vocab_size=512, min_frequency=2, seed=42)
        cls.tokenizer = BPETokenizer(config=cls.config)
        cls.train_stats = cls.tokenizer.train(SAMPLE_CORPUS_PATH)

    def test_base_vocab_and_merges(self) -> None:
        base_size = 256 + len(self.config.special_tokens)
        self.assertGreaterEqual(self.tokenizer.get_vocab_size(), base_size)
        self.assertEqual(
            self.tokenizer.get_vocab_size(),
            base_size + self.tokenizer.num_merges,
        )
        self.assertGreater(self.tokenizer.num_merges, 0)
        self.assertLessEqual(self.tokenizer.get_vocab_size(), self.config.vocab_size)

    def test_roundtrip_english(self) -> None:
        samples = [
            "Hello, world!",
            "Bhondu AI builds a decoder-only language model from scratch.",
            "the quick brown fox jumps over the lazy dog",
            "Capitalization and MixedCASE stay intact!",
        ]
        for text in samples:
            with self.subTest(text=text):
                encoded = self.tokenizer.encode(text)
                self.assertEqual(self.tokenizer.decode(encoded), text)

    def test_roundtrip_numbers_and_punctuation(self) -> None:
        text = 'Values: 0, 42, 3.14159, -99, 8,000! (a+b)*c = [1/2]; "quote" & \'single\' @#$%^'
        self.assertEqual(self.tokenizer.decode(self.tokenizer.encode(text)), text)

    def test_roundtrip_newlines_and_whitespace(self) -> None:
        samples = [
            "line1\nline2\n\nline3",
            "line1\r\nline2\r\n",
            "   leading and trailing spaces   ",
            "\tindented\twith\ttabs",
            " ",
            "\n\n\n",
        ]
        for text in samples:
            with self.subTest(text=repr(text)):
                self.assertEqual(self.tokenizer.decode(self.tokenizer.encode(text)), text)

    def test_roundtrip_unicode(self) -> None:
        samples = [
            "café naïve résumé über",
            "東京 한국어 العربية Ελληνικά",
            "Emojis: 🚀🔥✨🤖🎯",
            "Math symbols: ∑∏√∞≠≈≤≥",
        ]
        for text in samples:
            with self.subTest(text=text):
                self.assertEqual(self.tokenizer.decode(self.tokenizer.encode(text)), text)

    def test_roundtrip_hindi(self) -> None:
        samples = [
            "नमस्ते दुनिया!",
            "भोंदू एआई एक नया भाषा मॉडल है।",
            "हम शून्य से अपना खुद का लार्ज लैंग्वेज मॉडल बना रहे हैं।",
            "Mixing English और हिंदी together works smoothly — 2026!",
        ]
        for text in samples:
            with self.subTest(text=text):
                self.assertEqual(self.tokenizer.decode(self.tokenizer.encode(text)), text)

    def test_empty_string(self) -> None:
        self.assertEqual(self.tokenizer.encode(""), [])
        self.assertEqual(self.tokenizer.decode([]), "")
        encoded_wrapped = self.tokenizer.encode("", add_bos=True, add_eos=True)
        self.assertEqual(
            encoded_wrapped,
            [self.tokenizer.bos_token_id, self.tokenizer.eos_token_id],
        )
        self.assertEqual(self.tokenizer.decode(encoded_wrapped, skip_special_tokens=True), "")

    def test_special_and_unknown_tokens(self) -> None:
        for tok in ("<|pad|>", "<|unk|>", "<|bos|>", "<|eos|>"):
            tok_id = self.tokenizer.get_token_id(tok)
            self.assertEqual(self.tokenizer.get_token(tok_id), tok)

        # Inline special tokens should map directly to their reserved IDs.
        text = "<|bos|>Hello Bhondu<|eos|>"
        ids = self.tokenizer.encode(text, allow_special_tokens=True)
        self.assertEqual(ids[0], self.tokenizer.bos_token_id)
        self.assertEqual(ids[-1], self.tokenizer.eos_token_id)
        self.assertEqual(self.tokenizer.decode(ids), text)
        self.assertEqual(self.tokenizer.decode(ids, skip_special_tokens=True), "Hello Bhondu")

        # When special token recognition is disabled, they round-trip as plain bytes.
        plain_ids = self.tokenizer.encode("<|bos|>", allow_special_tokens=False)
        self.assertNotEqual(plain_ids, [self.tokenizer.bos_token_id])
        self.assertEqual(self.tokenizer.decode(plain_ids), "<|bos|>")

        # Unknown string token defaults to UNK ID or raises KeyError when requested.
        self.assertEqual(
            self.tokenizer.get_token_id("definitely_not_a_single_merged_token_xyz"),
            self.tokenizer.unk_token_id,
        )
        with self.assertRaises(KeyError):
            self.tokenizer.get_token_id(
                "definitely_not_a_single_merged_token_xyz",
                default_to_unk=False,
            )

        # Invalid token ID raises KeyError/ValueError.
        with self.assertRaises(KeyError):
            self.tokenizer.get_token(999999)
        with self.assertRaises(ValueError):
            self.tokenizer.decode([999999])

    def test_save_and_reload(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            save_path = self.tokenizer.save(tmpdir)
            self.assertTrue(save_path.is_file())

            reloaded = BPETokenizer.load(tmpdir)
            self.assertEqual(reloaded.get_vocab_size(), self.tokenizer.get_vocab_size())
            self.assertEqual(reloaded.num_merges, self.tokenizer.num_merges)
            self.assertEqual(reloaded.merges, self.tokenizer.merges)

            sample = "नमस्ते Bhondu AI! 2026 🚀\n<|eos|>"
            self.assertEqual(reloaded.encode(sample), self.tokenizer.encode(sample))
            self.assertEqual(reloaded.decode(reloaded.encode(sample)), sample)

    def test_reproducible_training(self) -> None:
        tok_a = BPETokenizer(BPETokenizerConfig(vocab_size=512, min_frequency=2, seed=42))
        tok_b = BPETokenizer(BPETokenizerConfig(vocab_size=512, min_frequency=2, seed=42))
        tok_a.train(SAMPLE_CORPUS_PATH)
        tok_b.train(SAMPLE_CORPUS_PATH)
        self.assertEqual(tok_a.merges, tok_b.merges)
        self.assertEqual(tok_a.get_vocab_size(), tok_b.get_vocab_size())


if __name__ == "__main__":
    unittest.main()
