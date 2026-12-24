# ruff: noqa
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; BASE=ROOT/'experiments/evaluation'
def test_manifest_and_leakage():
    m=json.loads((BASE/'benchmark_manifest.json').read_text()); assert m['item_count']==24; assert m['phase42_overlap_count']==0; assert not m['training_eligible']
    ids=[json.loads(x)['item_id'] for x in (BASE/'dataset/inputs.jsonl').read_text(encoding='utf-8').splitlines()]
    assert len(ids)==len(set(ids))
def test_references_separate_from_inputs():
    inputs=(BASE/'dataset/inputs.jsonl').read_text(); refs=(BASE/'dataset/references.jsonl').read_text(); assert 'reference_answer' not in inputs; assert 'reference_answer' in refs
