# First genuine language-learning experiment plan

## Preconditions

Collect and legally review original contributor records, then split by contributor and conversation group into train/validation/test. Require active consent, explicit commercial-training permission, human quality approval and no unresolved PII/third-party flags. Keep validation and test records physically separate from training and tuning.

## Planned tracks

1. English base-language learning: original English text, with independent English validation and test records.
2. Roman Hinglish learning: original Roman Hinglish text with script/language labels and independent validation/test records.
3. Mixed-language learning: naturally code-switched records grouped by conversation.
4. Instruction-response learning: contributor-authored instruction and answer pairs, separated from base text.
5. Multi-turn learning: conversation groups kept intact in one split, with held-out conversations for evaluation.

## Technical starting point

The existing 501-token tokenizer and small Transformer can run a controlled pipeline experiment. Tokenizer retraining is not required to verify the pipeline, but its compression is poor and should be reconsidered only after a larger eligible corpus exists. Begin with the tiny CPU configuration, measure loss/perplexity and overfitting, then profile the small GPU configuration. Do not use the 135K diagnostic checkpoint as evidence of learning.

## Evaluation

Compare the pre-training checkpoint and a newly trained experimental checkpoint on the same independent examples for readability, QA, instruction adherence, conversation continuity, Roman Hinglish generation, whitespace/repetition and unknown questions. Loss reduction alone is not a capability claim.
