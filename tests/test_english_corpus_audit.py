from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_english_corpus_audit import normalized, sha  # noqa: E402


def test_normalization_and_hash_are_deterministic() -> None:
    assert normalized(" A\nB  ") == "a b"
    assert sha("sample") == sha("sample")


def test_corpus_package_is_conservative_and_provenance_manifest_is_present() -> None:
    manifest = json.loads((ROOT / "data/english_corpus/manifest.json").read_text())
    assert manifest["corpus_status"] == "EMPTY_PENDING_LEGAL_CLEARANCE"
    assert manifest["commercially_cleared_words"] == 0
    assert manifest["source_ids"] == []
    for split in ("train", "validation", "test"):
        assert (ROOT / f"data/english_corpus/cleared/{split}.jsonl").read_text() == ""
