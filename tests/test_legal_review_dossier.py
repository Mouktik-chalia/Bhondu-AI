import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'data/corpus_expansion/legal_review'

def test_candidates_are_not_cleared_or_ingested():
    data=json.loads((BASE/'LEGAL_CLEARANCE_STATUS.json').read_text())
    assert all(
        not x['commercially_cleared'] and not x['downloaded'] and not x['ingested']
        for x in data.values()
    )
    assert all(x['status']=='REQUIRES_QUALIFIED_LEGAL_REVIEW' for x in data.values())

def test_primary_evidence_is_attributed():
    data=json.loads((BASE/'PRIMARY_SOURCE_EVIDENCE.json').read_text())
    for candidate in data['candidates'].values():
        assert candidate['sources']
        assert all(
            s['url'].startswith('https://') and s['institution']
            for s in candidate['sources']
        )
        assert candidate['unresolved']
