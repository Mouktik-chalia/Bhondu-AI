from __future__ import annotations
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'data/english_corpus/source_audits/standard_ebooks'
VALID={'CANDIDATE_REQUIRES_LEGAL_REVIEW','REJECTED','INSUFFICIENT_EVIDENCE'}

def test_catalogue_has_unique_ids_and_valid_classifications() -> None:
    rows=[json.loads(x) for x in (OUT/'candidate_catalogue.jsonl').read_text().splitlines() if x]
    assert len(rows)>=100
    assert len({r['document_id'] for r in rows})==len(rows)
    assert all(r['status'] in VALID for r in rows)
    assert all(r['official_project_url'].startswith('https://standardebooks.org/ebooks/') for r in rows)

def test_missing_rights_evidence_is_explicit_and_no_clearance() -> None:
    rows=[json.loads(x) for x in (OUT/'candidate_catalogue.jsonl').read_text().splitlines() if x]
    assert all(r['us_status']=='INSUFFICIENT_EVIDENCE' for r in rows)
    assert all(r['indian_status']=='INSUFFICIENT_EVIDENCE' for r in rows)
    assert all('India copyright analysis' in r['missing_evidence'] for r in rows)

def test_existing_cleared_corpus_is_untouched_and_no_ebook_text_ingested() -> None:
    manifest=json.loads((ROOT/'data/english_corpus/manifest.json').read_text())
    assert manifest['commercially_cleared_words']==0
    assert all((ROOT/f'data/english_corpus/cleared/{split}.jsonl').read_text()=='' for split in ('train','validation','test'))
