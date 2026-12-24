"""Deterministic first-party record intake; no records are generated."""
# ruff: noqa
from pathlib import Path
from bhondu_ai.data.first_party import import_records

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    print(import_records(ROOT / "data/first_party_corpus/incoming", ROOT / "data/first_party_corpus/approved", ROOT / "data/first_party_corpus/quarantined"))
