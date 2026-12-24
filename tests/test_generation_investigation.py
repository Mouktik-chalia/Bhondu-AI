# ruff: noqa
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; BASE=ROOT/'experiments/generation_investigation'
def test_repetition_formula_is_explicit_and_empty_safe():
 d=json.loads((BASE/'repetition_metric_audit.json').read_text()); assert 'len(set' in d['current_formula']; assert d['bounded'] is False; assert 'Empty output' in d['interpretation']
def test_decoding_report_preserves_exact_runs():
 rows=json.loads((BASE/'decoding_comparison.json').read_text(encoding='utf-8')); assert len(rows)==24; assert all('token_ids' in r and 'generated_text' in r for r in rows)
