"""Unit tests for scripts/clean_cosmopedia.py (including false-positive cases)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from clean_cosmopedia import (  # noqa: E402
    CleaningConfig,
    clean_subset,
    evaluate_record,
)

_GOOD_BODY = (
    "Modern computers execute instructions very rapidly using layered memory caches. "
    "Understanding how processors fetch data helps developers write efficient programs. "
    "Even small improvements in locality can significantly reduce latency in practice. "
)


class TestCleanCosmopedia(unittest.TestCase):
    def setUp(self) -> None:
        self.cfg = CleaningConfig()

    def test_detects_real_corruption_and_truncations(self) -> None:
        # Broken year citation
        r_year = {"text": _GOOD_BODY + "Evidence supports this model (Nosil et al. 2"}
        self.assertIn("broken_year_citation", evaluate_record(r_year, self.cfg))

        # Base64 garbage
        b64 = "MTU1NTMxNDks" * 10
        r_b64 = {"text": _GOOD_BODY + b64 + "."}
        self.assertIn("base64_garbage", evaluate_record(r_b64, self.cfg))

        # Broken LaTeX
        r_tex = {"text": _GOOD_BODY + "Result simplifies to $4{5}^{\\circ}\\text{-}4{"}
        self.assertIn("broken_latex", evaluate_record(r_tex, self.cfg))

        # HTML clutter
        r_html = {"text": _GOOD_BODY + "<p>a</p><div>b</div><br><p>c</p>."}
        self.assertIn("html_clutter", evaluate_record(r_html, self.cfg))

        # Garbled Hindi + Arabic
        r_garbled = {"text": _GOOD_BODY + "Hindi: अत : यह महत्वपूर्ण थا व्यक़्ति."}
        self.assertIn("garbled_multilingual", evaluate_record(r_garbled, self.cfg))

        # Repeated-line spam
        spam_line = "Please pause right here and reflect carefully on this."
        r_spam = {"text": _GOOD_BODY + "\n" + "\n".join([spam_line] * 3)}
        self.assertIn("repeated_line_spam", evaluate_record(r_spam, self.cfg))

        # Boilerplate / AI refusal / placeholder
        r_ai = {"text": _GOOD_BODY + "As an AI language model I cannot continue."}
        self.assertIn("excessive_boilerplate", evaluate_record(r_ai, self.cfg))
        r_ph = {"text": _GOOD_BODY + "Best regards, [Your Name]"}
        self.assertIn("excessive_boilerplate", evaluate_record(r_ph, self.cfg))

        # Mid-sentence truncation
        r_trunc = {"text": _GOOD_BODY + "Temperatures have risen above pre-industrial"}
        self.assertIn("mid_sentence_truncation", evaluate_record(r_trunc, self.cfg))

        # Empty & too short
        self.assertEqual(evaluate_record({"text": "   "}, self.cfg), ["empty_text"])
        self.assertIn("too_short_chars", evaluate_record({"text": "Too short."}, self.cfg))

    def test_avoids_false_positives(self) -> None:
        # Valid bullet list ending
        bullet = {"text": _GOOD_BODY + "\nA) Workers\nB) Machines\nC) Resources (raw materials)"}
        self.assertEqual(evaluate_record(bullet, self.cfg), [])

        # Valid URL ending
        url = {"text": _GOOD_BODY + "\nSource: https://plato.stanford.edu/entries/galileo/"}
        self.assertEqual(evaluate_record(url, self.cfg), [])

        # Valid ASCII diagram ending
        diag = {"text": _GOOD_BODY + "\nA -- B\n|    |\nD -- E"}
        self.assertEqual(evaluate_record(diag, self.cfg), [])

        # Valid code snippet ending
        code = {"text": _GOOD_BODY + "\ndf = pd.read_csv(f)"}
        self.assertEqual(evaluate_record(code, self.cfg), [])

        # Normal English typography (smart quotes / dashes)
        typo = {"text": _GOOD_BODY + "It’s a “great” example — truly well-written."}
        self.assertEqual(evaluate_record(typo, self.cfg), [])

        # Common opening template is NOT rejected
        tpl = {"text": "Once upon a time in a small town, " + _GOOD_BODY}
        self.assertEqual(evaluate_record(tpl, self.cfg), [])

        # Phase 23 regression: "as an ai" must NOT match "was an air" / "was an aircraft"
        air = {"text": _GOOD_BODY + "There was an air of tension near the aircraft hangar."}
        self.assertEqual(evaluate_record(air, self.cfg), [])

        # Phase 23 regression: balanced trailing display LaTeX equation
        eq = {"text": _GOOD_BODY + "\n$$x\\_f = 190\\ \\text{m}$$"}
        self.assertEqual(evaluate_record(eq, self.cfg), [])

        # Phase 23 regression: complete trailing parenthetical note
        paren = {"text": _GOOD_BODY + "\n\\textbf{References:}\n\n(omitted for this format)"}
        self.assertEqual(evaluate_record(paren, self.cfg), [])

    def test_clean_subset_preserves_input_and_tracks_templates(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            inp = root / "sample.jsonl"
            out = root / "out"
            rows = [
                {"row_index": 0, "text": "Once upon a time there was a town. " + _GOOD_BODY},
                {"row_index": 1, "text": "Once upon a time there was a town. " + _GOOD_BODY},
                {"row_index": 2, "text": "Short."},
            ]
            inp.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
            before_bytes = inp.read_bytes()

            stats = clean_subset(inp, out, "openstax", self.cfg)
            self.assertEqual(inp.read_bytes(), before_bytes)
            self.assertEqual(stats["accepted_rows"], 2)
            self.assertEqual(stats["rejected_rows"], 1)
            self.assertTrue(len(stats["repeated_opening_templates_not_rejected"]) >= 1)
            self.assertTrue((out / "openstax" / "cleaned.jsonl").is_file())
            self.assertTrue((out / "openstax" / "rejected.jsonl").is_file())
            self.assertTrue((out / "openstax" / "stats.json").is_file())
            self.assertTrue((out / "openstax" / "cleaning_config.json").is_file())


if __name__ == "__main__":
    unittest.main()
