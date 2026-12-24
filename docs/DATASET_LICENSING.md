# Bhondu AI — Dataset Licensing & Provenance Framework

No external dataset may be added to Bhondu AI's training, fine-tuning, validation, or test pipelines until its license and provenance have been explicitly verified and recorded in the dataset manifest.

## Core Rules

1. **Repository licenses do not cover underlying datasets.** A permissive code license (MIT, Apache-2.0, etc.) on a GitHub repository or Hugging Face repo does **not** automatically grant rights to train on text, conversations, or scraped content bundled inside it.
2. **Default deny for unclear terms.** Any dataset with missing, ambiguous, conflicting, or unverified licensing terms must remain `pending_review` or `rejected`. It must **never** be marked `approved`.
3. **Separate splits explicitly.** Record datasets under the exact split category where they are used:
   - `pretraining_text`
   - `sft_conversations`
   - `validation_data`
   - `test_data`
4. **No silent edits to raw data.** Keep original downloads untouched under `data/raw/` and keep provenance records synced with `data/manifest_template.json` (or an active `data/manifest.json`).

## Required Metadata Fields

Every dataset entry must document all of the following fields:

| Field | Description |
| --- | --- |
| `name` | Human-readable dataset name and version/snapshot identifier. |
| `source_url` | Canonical `http://` or `https://` URL of the original dataset source. |
| `publisher` | Original author, organization, or custodian publishing the dataset. |
| `license_name` | Exact license name and version (e.g., `CC-BY-4.0`, `Apache-2.0`). |
| `commercial_use` | One of `allowed`, `restricted`, `prohibited`, or `unknown`. |
| `ai_ml_training` | One of `allowed`, `restricted`, `prohibited`, or `unknown`. |
| `attribution_requirements` | Required credit/citation text, or `"None"` if verified not required. |
| `share_alike_requirements` | Any copyleft/share-alike obligations (e.g., CC-BY-SA), or `"None"`. |
| `restrictions` | Known usage limits (e.g., no PII redistribution, non-commercial, domain caps). |
| `verification_date` | Date terms were last reviewed in `YYYY-MM-DD` format. |
| `provenance_notes` | How the dataset was collected, curated, filtered, and verified. |
| `approval_status` | One of `approved`, `pending_review`, or `rejected`. |

## Approval Gate

An entry passes strict validation (`require_approved=True`) only when:
- All required metadata fields are non-empty and properly formatted.
- `approval_status` is `"approved"`.
- `ai_ml_training` is `"allowed"` or `"restricted"` (never `"unknown"` or `"prohibited"`).
- `commercial_use` is explicitly resolved (never `"unknown"`).
- `verification_date` is a valid ISO calendar date (`YYYY-MM-DD`).
