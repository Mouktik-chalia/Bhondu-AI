"""Conservative, reproducible quality filtering pipeline for Cosmopedia audit samples.

Reads existing JSONL files under ``data/audits/cosmopedia/`` without modifying
them, applies configurable quality filters, records an explicit reason for every
rejected row, detects repeated opening templates without auto-rejecting them,
and writes separate per-subset outputs:
  - ``cleaned.jsonl``
  - ``rejected.jsonl``
  - ``stats.json``
  - ``cleaning_config.json``
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

_WORD_RE = re.compile(r"[A-Za-z']+")
_BROKEN_YEAR_END_RE = re.compile(
    r"(?:et\s+al\.?,?\s*2|\(\s*[A-Za-z][^)]{0,40}\b2|\bin\s+2|\b[12]\d{0,1})$"
)
_BASE64_RUN_RE = re.compile(r"(?<![/\w])[A-Za-z0-9+/]{64,}={0,2}(?![/\w])")
_HTML_TAG_RE = re.compile(
    r"</?(?:p|div|span|table|tr|td|th|br|hr|h[1-6]|ul|ol|li|script|style)\b[^>]*>",
    re.I,
)
_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
_ARABIC_RE = re.compile(r"[\u0600-\u06FF]")
_URL_LINE_RE = re.compile(r"https?://\S+\s*$")
_BULLET_LINE_RE = re.compile(r"^\s*(?:[-*•+]|\d+[.)]|[A-Za-z][.)])\s+\S+")
_ASCII_DIAGRAM_RE = re.compile(r"(?:[+][-=]+[+]|--{1,}|-->|<--|^\s*\|.*\|\s*$)")
_CODE_LINE_RE = re.compile(
    r"(?:^\s*(?:def |class |import |from |return |if |for |while |print\(|```)"
    r"|[A-Za-z_]\w*\s*=\s*\S+\([^)]*\)\s*$)"
)
_BOILERPLATE_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\bas an ai\b", re.I),
    re.compile(r"\bi cannot fulfill\b", re.I),
    re.compile(r"\[your name\]", re.I),
    re.compile(r"\[your username\]", re.I),
    re.compile(r"\[insert(?:\s|\])", re.I),
    re.compile(r"\blorem ipsum\b", re.I),
)


@dataclass
class CleaningConfig:
    """Configurable thresholds for conservative Cosmopedia filtering."""

    min_chars: int = 200
    min_words: int = 30
    max_repeated_line_count: int = 3
    base64_min_run: int = 64
    reject_mid_sentence_truncation: bool = True
    reject_broken_year_citation: bool = True
    reject_broken_latex: bool = True
    reject_html_clutter: bool = True
    reject_garbled_multilingual: bool = True
    reject_excessive_boilerplate: bool = True
    html_tag_threshold: int = 3
    template_prefix_words: int = 12


def _has_base64_garbage(text: str, min_run: int) -> bool:
    for match in _BASE64_RUN_RE.finditer(text):
        token = match.group(0)
        if len(token) < min_run:
            continue
        has_upper = any(c.isupper() for c in token)
        has_lower = any(c.islower() for c in token)
        has_digit = any(c.isdigit() for c in token)
        if has_upper and has_lower and has_digit:
            return True
    return False


def _has_broken_latex(text: str) -> bool:
    stripped = text.strip()
    # Unclosed trailing math expression (e.g., "$4{5}^{\circ }\text{-}4{").
    tail = stripped[-120:]
    if "$" in tail:
        open_braces = tail.count("{")
        close_braces = tail.count("}")
        if open_braces != close_braces and tail.rstrip().endswith(("{", "\\", "^", "_", "-")):
            return True
        # Odd number of single '$' delimiters in the entire document tail line.
        last_line = stripped.splitlines()[-1]
        if last_line.count("$") % 2 == 1 and "\\" in last_line:
            return True
    return False


def _is_exempt_non_prose_ending(last_line: str) -> bool:
    """Return True if ``last_line`` is a valid URL, bullet, diagram, code, math, or note line."""
    line = last_line.strip()
    if not line:
        return True
    if _URL_LINE_RE.search(line):
        return True
    if _BULLET_LINE_RE.match(line):
        return True
    if _ASCII_DIAGRAM_RE.search(line):
        return True
    if _CODE_LINE_RE.search(line):
        return True
    # Balanced display LaTeX equation (e.g. "$$x_f = 190\\ \\text{m}$$").
    if line.endswith("$$") and line.count("$$") >= 2 and line.count("$$") % 2 == 0:
        return True
    # Complete trailing parenthetical note (e.g. "(omitted for this format)").
    if line.startswith("(") and line.endswith(")") and line.count("(") == line.count(")"):
        return True
    return False


def _has_repeated_prose_line(text: str, max_repeats: int) -> bool:
    lines = [
        ln.strip().lower()
        for ln in text.splitlines()
        if len(ln.strip()) >= 25
        and not _ASCII_DIAGRAM_RE.search(ln)
        and not ln.strip().startswith(("```", "+-", "|"))
    ]
    if not lines:
        return False
    return Counter(lines).most_common(1)[0][1] >= max_repeats


def _has_garbled_multilingual(text: str) -> bool:
    """Detect Devanagari/Arabic script intrusion (or cross-script word corruption)."""
    has_dev = bool(_DEVANAGARI_RE.search(text))
    has_ar = bool(_ARABIC_RE.search(text))
    if has_dev and has_ar:
        return True
    # Any mixed-script word combining Latin/Devanagari/Arabic letters.
    for token in text.split():
        d = bool(_DEVANAGARI_RE.search(token))
        a = bool(_ARABIC_RE.search(token))
        l_count = sum(1 for c in token if c.isascii() and c.isalpha())
        if (d and a) or (d and l_count >= 2) or (a and l_count >= 2):
            return True
    return False


def evaluate_record(record: dict[str, Any], cfg: CleaningConfig) -> list[str]:
    """Return a list of rejection reasons for ``record`` (empty list = keep)."""
    reasons: list[str] = []
    text = record.get("text")
    if not isinstance(text, str) or not text.strip():
        return ["empty_text"]

    stripped = text.strip()
    if len(stripped) < cfg.min_chars:
        reasons.append("too_short_chars")

    words = _WORD_RE.findall(stripped)
    if len(words) < cfg.min_words:
        reasons.append("too_short_words")

    if _has_base64_garbage(stripped, cfg.base64_min_run):
        reasons.append("base64_garbage")

    if cfg.reject_html_clutter and len(_HTML_TAG_RE.findall(stripped)) >= cfg.html_tag_threshold:
        reasons.append("html_clutter")

    if cfg.reject_garbled_multilingual and _has_garbled_multilingual(stripped):
        reasons.append("garbled_multilingual")

    if _has_repeated_prose_line(stripped, cfg.max_repeated_line_count):
        reasons.append("repeated_line_spam")

    if cfg.reject_excessive_boilerplate:
        if any(pattern.search(stripped) for pattern in _BOILERPLATE_PATTERNS):
            reasons.append("excessive_boilerplate")

    if cfg.reject_broken_latex and _has_broken_latex(stripped):
        reasons.append("broken_latex")

    last_line = stripped.splitlines()[-1].strip()
    tail_clean = stripped.rstrip("\"'”’)]}*_")

    if cfg.reject_broken_year_citation and not _URL_LINE_RE.search(last_line):
        if _BROKEN_YEAR_END_RE.search(last_line) and not last_line.endswith("."):
            reasons.append("broken_year_citation")

    if (
        cfg.reject_mid_sentence_truncation
        and "broken_year_citation" not in reasons
        and "broken_latex" not in reasons
        and tail_clean
        and tail_clean[-1] not in ".!?:;>"
        and not _is_exempt_non_prose_ending(last_line)
    ):
        reasons.append("mid_sentence_truncation")

    return reasons


def read_jsonl_safe(path: Path) -> list[dict[str, Any]]:
    """Read JSONL splitting strictly on ``\\n`` (safe for embedded U+2028/U+2029)."""
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def clean_subset(
    input_path: Path,
    output_dir: Path,
    subset_name: str,
    cfg: CleaningConfig,
) -> dict[str, Any]:
    """Filter one subset JSONL file and write cleaned, rejected, stats, and config."""
    if not input_path.is_file():
        raise FileNotFoundError(f"Audit sample file not found: {input_path}")

    rows = read_jsonl_safe(input_path)
    accepted: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    reason_counts: Counter[str] = Counter()
    prefix_counts: Counter[str] = Counter()

    for row in rows:
        words = _WORD_RE.findall((row.get("text") or "").lower())
        if len(words) >= cfg.template_prefix_words:
            prefix_counts[" ".join(words[: cfg.template_prefix_words])] += 1

        reasons = evaluate_record(row, cfg)
        if reasons:
            for reason in reasons:
                reason_counts[reason] += 1
            rejected_row = dict(row)
            rejected_row["rejection_reasons"] = reasons
            rejected.append(rejected_row)
        else:
            accepted.append(row)

    subset_out = output_dir / subset_name
    subset_out.mkdir(parents=True, exist_ok=True)

    cleaned_path = subset_out / "cleaned.jsonl"
    rejected_path = subset_out / "rejected.jsonl"
    stats_path = subset_out / "stats.json"
    config_path = subset_out / "cleaning_config.json"

    for target, data in ((cleaned_path, accepted), (rejected_path, rejected)):
        with target.open("w", encoding="utf-8", newline="\n") as handle:
            for item in data:
                handle.write(json.dumps(item, ensure_ascii=False) + "\n")

    total = len(rows)
    retention = round((len(accepted) / total) * 100.0, 2) if total > 0 else 0.0
    repeated_templates = [
        {"prefix": prefix, "count": count}
        for prefix, count in prefix_counts.most_common(15)
        if count > 1
    ]

    stats: dict[str, Any] = {
        "subset": subset_name,
        "input_file": str(input_path),
        "total_rows": total,
        "accepted_rows": len(accepted),
        "rejected_rows": len(rejected),
        "retention_pct": retention,
        "rejection_reasons": dict(reason_counts.most_common()),
        "repeated_opening_templates_not_rejected": repeated_templates,
        "outputs": {
            "cleaned": str(cleaned_path),
            "rejected": str(rejected_path),
            "stats": str(stats_path),
            "config": str(config_path),
        },
    }

    stats_path.write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    config_path.write_text(json.dumps(asdict(cfg), ensure_ascii=False, indent=2), encoding="utf-8")
    return stats


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Conservatively filter Cosmopedia audit JSONL samples without modifying originals."
        )
    )
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=Path("data/audits/cosmopedia"),
        help="Directory containing <subset>_sample.jsonl files.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/audits/cosmopedia/cleaned"),
        help="Output directory for cleaned outputs (keeps subsets separate).",
    )
    parser.add_argument(
        "--subsets",
        nargs="+",
        default=["openstax", "stories"],
        help="Subsets to clean (default: openstax stories).",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    cfg = CleaningConfig()

    for subset in args.subsets:
        input_path = args.input_dir / f"{subset}_sample.jsonl"
        stats = clean_subset(input_path, args.output_dir, subset, cfg)
        print(
            f"[{subset}] total={stats['total_rows']} | accepted={stats['accepted_rows']} | "
            f"rejected={stats['rejected_rows']} | retention={stats['retention_pct']}%"
        )
        print(f"  reasons: {stats['rejection_reasons']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
