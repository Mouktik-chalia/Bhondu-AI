# Bhondu AI bilingual evaluation framework

This framework evaluates compatible checkpoints on an independent, project-maintained benchmark. The inputs and references are separate files; references are never passed to the model. The initial set contains 24 items spanning English, Roman Hinglish and mixed-language comprehension, instruction following, context QA, summarization, reasoning, grammar, multi-turn consistency, safety/refusal and unknown questions.

Automated results cover generation latency, generated tokens per second, empty outputs, invalid IDs, repetition and character loops. Exact match is reserved for items marked `exact_match`; open-ended items require human review. Pipeline-validation results do not establish intelligence, naturalness or conversational ability.
