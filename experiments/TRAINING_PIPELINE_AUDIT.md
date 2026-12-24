# Training pipeline audit

## Findings

The dataset loader correctly creates shifted next-token windows and rejects empty, short, out-of-range, or over-context inputs. Train and validation token streams are loaded from separate files and the DataLoader uses a seeded generator. The model enforces context length and applies a causal mask. Checkpoints preserve model, optimizer, scheduler, scaler, epoch/step, and RNG state.

Two issues were fixed. Trainer loss reporting previously averaged per-batch losses, which biased metrics when the final batch was smaller; training and validation now use token-weighted loss. The trainer now raises on non-finite loss or gradients before optimizer updates. The CLI previously allowed an active tokenizer vocabulary smaller than the model vocabulary; it now requires exact equality to prevent silent unused embedding rows.

## Compatibility finding

The checked-in tokenizer has 501 active tokens while `configs/base.yaml` describes an 8,000-token target. These are not compatible for training under the stricter CLI check. Existing production configuration and tokenizer were left unchanged. The experimental configs use the active 501-token vocabulary only for infrastructure debugging; they do not endorse it as a production tokenizer.

No existing checkpoint files were present beyond `.gitkeep`. No Transformer training was started.

## Readiness

The infrastructure is technically ready for a controlled smoke run after a matching tokenizer/configuration is selected. The data is not sufficient for production pretraining or conversational claims: the approved Phase 42 set has 725 synthetic-origin, human-reviewed records and is only about 20k words. It is a debugging fixture, not a general-purpose pretraining corpus.

Evaluation must report token-weighted loss/perplexity, overfitting gaps, repetition, empty outputs, decode failures, context-limit behavior, and separate English/Roman Hinglish instruction tests. Existing evaluation helpers cover loss/perplexity; conversational quality remains unproven.
