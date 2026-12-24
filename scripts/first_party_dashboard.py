"""Print first-party collection progress; does not create records."""
# ruff: noqa
from pathlib import Path
import json
from bhondu_ai.data.operations import load_jsonl, progress

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    records = []
    for path in (ROOT / "data/first_party_corpus/approved").glob("*.jsonl"): records.extend(load_jsonl(path))
    for path in (ROOT / "data/first_party_corpus/quarantined").glob("*.jsonl"): records.extend(load_jsonl(path))
    print(json.dumps(progress(records), indent=2))
