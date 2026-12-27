# online_humour_converted/

- `cleancomedy_en_standalone_pending_rights.jsonl`: **24,848** English standalone jokes (`record_type="standalone_humour"`, `direct_sft_eligible=False`, `rights_status="PENDING_RIGHTS_REVIEW"`).
- Uses all **19 required Part 7 schema fields** verbatim **without** inventing fake user/assistant messages (`messages` uses `role="standalone_joke"`, so Bhondu's `APPROVED`-only conversational SFT loader strictly blocks it).
- **0** records in this folder are `APPROVED` or ready for SFT training.
