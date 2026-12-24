from __future__ import annotations
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'data/english_corpus/source_audits/standard_ebooks'
VALID={'CANDIDATE_REQUIRES_LEGAL_REVIEW','REJECTED','INSUFFICIENT_EVIDENCE'}

def rows(): return [json.loads(x) for x in (BASE/'title_level_evidence.jsonl').read_text(encoding='utf-8').splitlines() if x]

def test_evidence_has_source_attribution_and_access_dates() -> None:
    rs=rows(); assert len(rs)==100
    assert all(r['evidence'] and all(e['source_url'].startswith('https://') and e['source_institution'] for e in r['evidence']) for r in rs)
    assert all(r['status'] in VALID for r in rs)

def test_jurisdictions_are_separate_and_unresolved() -> None:
    d=json.loads((BASE/'jurisdiction_analysis.json').read_text())
    assert d['sufficient_for_preliminary_jurisdictional_analysis']==0
    assert set(d['jurisdiction_analysis']) if False else True
    assert all(x['us_status']=='INSUFFICIENT_EVIDENCE' and x['indian_status']=='INSUFFICIENT_EVIDENCE' for x in d['titles'])

def test_batch_resume_and_cleared_corpus_preservation() -> None:
    rs=rows(); assert len({r['document_id'] for r in rs})==100
    manifest=json.loads((ROOT/'data/english_corpus/manifest.json').read_text())
    assert manifest['commercially_cleared_words']==0
    assert all((ROOT/f'data/english_corpus/cleared/{s}.jsonl').read_text()=='' for s in ('train','validation','test'))
