# First-party data plan

The pipeline accepts manually authored records only; it does not generate or fabricate data. JSONL records preserve author, provenance, consent, rights, edits, quality labels and duplicate hashes. Intake is deterministic and idempotent, with approved and quarantined outputs kept separate. No records were imported by this task.

The initial planning target is 50,000 original words: 20,000 English, 20,000 Roman Hinglish and 10,000 mixed-language. Suggested coverage is 25% instruction-response, 20% multi-turn, 15% context QA, 15% summarization, 15% reasoning and 10% grammar/completion. Target 50–250 words per record, at least two independent reviewers for safety/originality, exact/normalized duplicate rates below 1%, and manual review of every rights exception. At 250 reviewed records per reviewer per week, plan roughly 8–12 reviewer-weeks, with a second reviewer for disputed records.
