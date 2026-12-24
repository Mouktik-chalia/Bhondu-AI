# First-party collection pilot plan

## Scope

The pilot targets 100 original records, not generated data and not an approval quota. Suggested distribution: 30 English, 30 Roman Hinglish and 20 mixed-language conversations; 8 general-knowledge context QA; 6 instruction-response; 3 summarization; and 3 reasoning records. Contributors may submit fewer or more records; all counts remain actual only after import.

## Workflow

1. An administrator registers a real contributor in the existing contributor registry and records the counsel-reviewed agreement version and consent reference.
2. The contributor writes original material using `CONTRIBUTOR_WORKSHEETS.md`, declares authorship and third-party material, and submits JSONL through the local portal or existing intake script.
3. Intake validates schema, rights fields, Unicode, duplicates and quality flags. Missing or conflicting rights are quarantined.
4. A human reviewer scores the existing rubric, records comments and chooses a supported review status. No automated score approves a record.
5. Only `APPROVED` records with verified active consent and commercial-training permission can be exported by the existing rights-gated functions.

## Pilot quality targets

Aim for varied turn counts, natural lengths and both direct and contextual questions. Track exact/normalized duplicate rate, PII flags, third-party-material flags, revision rate and reviewer disagreement. These are targets for monitoring, not evidence of legal clearance.

Current actual status: 0 contributors, 0 submitted records, 0 approved records and 0 approved words. Phase42 remains unchanged and synthetic-origin.
