# Phase 43 — Source Research & Legal Clearance Audit

**Date:** 2026-12-24  
**Machine-Readable Audit:** `reports/phase43/source_legal_audit.json`  
**Downloads Executed?** **NO** (all downloads disabled by default)

> **Core Governance Rule:** A repository license badge (MIT, Apache-2.0, ODC-By, CC-BY) **never** automatically clears underlying third-party text records. Every source is evaluated on both outer compilation license and underlying content rights, including Indian copyright considerations.

## 1. Classification Summary

| Classification | Count | Sources |
| --- | ---: | --- |
| `APPROVED` | 1 | `local_hinglish_v3_approved_subset` (725 synthetic human-reviewed records, 20,421 words) |
| `CONDITIONAL` | 3 | `openassistant_oasst1`, `databricks_dolly_15k`, `local_hinglish_v3_unapproved_remainder` |
| `NEEDS_LEGAL_REVIEW` | 6 | `common_pile_project_gutenberg`, `local_gutenberg_23_books`, `wikimedia_wikipedia_dumps`, `huggingface_cosmopedia`, `huggingface_fineweb_edu`, `ai4bharat_sangraha` |
| `REJECTED` | 2 | `local_hinglish_pilot_500_5000`, `public_scraped_roman_hinglish_social` |

## 2. English Candidate Sources

| Source | Origin | Repo License | Underlying Rights | SA / NC | Indian Law Notes | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| [Common Pile v0.1 (`project_gutenberg`)](https://huggingface.co/common-pile) | `licensed_third_party` | Open Def 2.1 / PD | US PD; edition terms vary | None / No NC | Verify Indian life+60 & edition rights per book | `NEEDS_LEGAL_REVIEW` |
| [Local Gutenberg (23 books, 2.25M words)](https://www.gutenberg.org/) | `licensed_third_party` | US Public Domain | US PD; Indian review pending | None / No NC | 0/23 cleared in Phase 38 legal ledger | `NEEDS_LEGAL_REVIEW` |
| [OpenAssistant OASST1](https://huggingface.co/datasets/OpenAssistant/oasst1) | `human_authored` | Apache-2.0 | Crowdsourced contributions | None / No NC | Confirm contributor terms + PII/toxicity scrub | `CONDITIONAL` |
| [Databricks Dolly-15k](https://huggingface.co/datasets/databricks/databricks-dolly-15k) | `human_authored` | CC-BY-SA-3.0 | Employee-authored (some Wiki refs) | **SA** / No NC | Confirm SA posture on commercial weights | `CONDITIONAL` |
| [Wikimedia / Wikipedia Dumps](https://dumps.wikimedia.org/) | `human_authored` | CC-BY-SA-4.0 / GFDL | Volunteer articles | **SA** / No NC | SA/attribution on weights debated; `hiwiki` is Devanagari | `NEEDS_LEGAL_REVIEW` |
| [HuggingFaceTB/cosmopedia](https://huggingface.co/datasets/HuggingFaceTB/cosmopedia) | `synthetic` | Apache-2.0 | Derived from OpenStax & web seeds | Verify / No NC | Underlying web seeds unresolved (Phase 23/37) | `NEEDS_LEGAL_REVIEW` |
| [HuggingFaceFW/fineweb-edu](https://huggingface.co/datasets/HuggingFaceFW/fineweb-edu) | `licensed_third_party` | ODC-By-1.0 | Unverified Common Crawl web pages | None / No NC | No broad Indian commercial TDM safe harbor | `NEEDS_LEGAL_REVIEW` |

## 3. Roman Hinglish & Indic Candidate Sources

| Source | Origin | Repo License | Underlying Rights | SA / NC | Notes | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| Local Phase 42 Approved Subset (725 recs, 20,421 w) | `synthetic` | First-party | First-party synthetic, human-reviewed | None / No NC | Zero Devanagari/PII; NOT human-authored | `APPROVED` |
| Local Hinglish v3 Remainder (274 recs) | `synthetic` | First-party | Pending review / revision / unscored | None / No NC | 100 pending + 156 needs_rev + 18 legacy | `CONDITIONAL` |
| Local Phase 31+32 Pilots (`pilot_500`, `pilot_5000`) | `synthetic` | First-party | First-party template scripts | None / No NC | Quarantined due to template collapse | `REJECTED` |
| [AI4Bharat Sangraha](https://huggingface.co/datasets/ai4bharat/sangraha) | `licensed_third_party` | CC-BY-4.0 | Web crawls, OCR, translated Wiki | Wiki SA / No NC | Unverified web text + native script (Devanagari) | `NEEDS_LEGAL_REVIEW` |
| Scraped Social / Chat / Subtitle Hinglish | `licensed_third_party` | Often MIT/CC-BY | Unverified third-party posts/chats | Unclear / **NC risk** | High copyright, PII & platform-ToS risk | `REJECTED` |
