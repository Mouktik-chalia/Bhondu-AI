"""Phase 43: Scalable commercially-safe source registry, legal gates, and corpus scale plan.

Strict safety & legal rules:
- All downloads are DISABLED by default (``downloads_enabled=False``).
- Never treats a repository license badge as automatic clearance of underlying content.
- Never modifies existing human decisions, active tokenizer, weights, or datasets.
- Never downloads datasets or calls external APIs.
"""

from __future__ import annotations

import json
import re
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent

VALID_CLASSIFICATIONS: frozenset[str] = frozenset(
    {"APPROVED", "CONDITIONAL", "REJECTED", "NEEDS_LEGAL_REVIEW"}
)
VALID_ORIGINS: frozenset[str] = frozenset(
    {"human_authored", "licensed_third_party", "synthetic"}
)
_ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE_RE = re.compile(r"(?:\+91[\s-]?)?\b[6-9]\d{9}\b")


class AcquisitionGateError(PermissionError):
    """Raised when a source fails legal clearance or download-disabled policy."""


def get_source_registry() -> list[dict[str, Any]]:
    """Return the audited Phase 43 registry of English and Roman Hinglish candidate sources."""
    return [
        # ---------------- English Candidate Sources ----------------
        {
            "source_id": "common_pile_project_gutenberg",
            "name": "Common Pile v0.1 (project_gutenberg subset)",
            "language_group": "english",
            "origin_type": "licensed_third_party",
            "source_url": "https://huggingface.co/common-pile",
            "reference_url": "https://arxiv.org/abs/2506.05209",
            "publisher": "EleutherAI, Hugging Face, Ai2, Vector Institute & collaborators",
            "repo_license": "Open Definition 2.1 / Public Domain curation",
            "underlying_content_license": "Public Domain (US); non-US/edition terms vary per book",
            "commercial_use": "conditional",
            "ai_ml_training": "allowed_with_review",
            "attribution_requirements": "None for raw PD text; follow Gutenberg trademark policy.",
            "share_alike_obligations": "None for public-domain subsets.",
            "non_commercial_restriction": False,
            "indian_copyright_notes": (
                "Verify Indian Copyright Act life+60 term and edition/translator rights per book."
            ),
            "classification": "NEEDS_LEGAL_REVIEW",
            "download_enabled": False,
            "verification_date": "2026-12-24",
            "evidence": (
                "Curated for open LLM pretraining with NC/ND excluded; maintainers still warn "
                "about metadata/license-laundering errors. Documented in DATASET_CANDIDATES.md."
            ),
        },
        {
            "source_id": "local_gutenberg_23_books",
            "name": "Local Cleaned Project Gutenberg Corpus (23 books, 2,253,611 words)",
            "language_group": "english",
            "origin_type": "licensed_third_party",
            "source_url": "https://www.gutenberg.org/",
            "reference_url": "https://www.gutenberg.org/policy/permission.html",
            "publisher": "Project Gutenberg (locally cleaned in Phase 28–30)",
            "repo_license": "Project Gutenberg US Public Domain",
            "underlying_content_license": "US Public Domain; Indian edition review pending",
            "commercial_use": "unknown",
            "ai_ml_training": "unknown",
            "attribution_requirements": "Remove/respect PG trademark if redistributing.",
            "share_alike_obligations": "None for public-domain text.",
            "non_commercial_restriction": False,
            "indian_copyright_notes": (
                "0/23 books have completed indian_copyright_review and edition_specific_rights "
                "sign-off in data/reviews/phase38/gutenberg_legal_review_ledger.jsonl."
            ),
            "classification": "NEEDS_LEGAL_REVIEW",
            "download_enabled": False,
            "verification_date": "2026-12-24",
            "evidence": "Phase 38/39/41 ledgers confirm 0/23 approved; 2,253,611 words pending.",
        },
        {
            "source_id": "openassistant_oasst1",
            "name": "OpenAssistant Conversations (OASST1)",
            "language_group": "english",
            "origin_type": "human_authored",
            "source_url": "https://huggingface.co/datasets/OpenAssistant/oasst1",
            "reference_url": "https://huggingface.co/datasets/OpenAssistant/oasst1",
            "publisher": "LAION & OpenAssistant volunteer contributors",
            "repo_license": "Apache-2.0",
            "underlying_content_license": "Apache-2.0 (crowdsourced volunteer contributions)",
            "commercial_use": "allowed",
            "ai_ml_training": "allowed",
            "attribution_requirements": "Retain Apache-2.0 copyright/license notices.",
            "share_alike_obligations": "None (permissive).",
            "non_commercial_restriction": False,
            "indian_copyright_notes": (
                "Confirm contributor agreement coverage; perform PII and toxicity scrubbing."
            ),
            "classification": "CONDITIONAL",
            "download_enabled": False,
            "verification_date": "2026-12-24",
            "evidence": (
                "161,443 messages / 10k+ multi-turn trees; low Hindi, no native Hinglish tag. "
                "Top English dialogue/SFT candidate pending PII/toxicity gate and sign-off."
            ),
        },
        {
            "source_id": "databricks_dolly_15k",
            "name": "Databricks Dolly-15k",
            "language_group": "english",
            "origin_type": "human_authored",
            "source_url": "https://huggingface.co/datasets/databricks/databricks-dolly-15k",
            "reference_url": "https://huggingface.co/datasets/databricks/databricks-dolly-15k",
            "publisher": "Databricks",
            "repo_license": "CC-BY-SA-3.0",
            "underlying_content_license": "CC-BY-SA-3.0 (employee-authored; some Wiki refs)",
            "commercial_use": "allowed",
            "ai_ml_training": "allowed",
            "attribution_requirements": "Credit Databricks, link CC-BY-SA-3.0, note changes.",
            "share_alike_obligations": "Yes — CC-BY-SA-3.0 applies to redistributed derivatives.",
            "non_commercial_restriction": False,
            "indian_copyright_notes": (
                "Legal counsel should confirm whether SA attaches to commercial model weights."
            ),
            "classification": "CONDITIONAL",
            "download_enabled": False,
            "verification_date": "2026-12-24",
            "evidence": (
                "~15k English instruction/response pairs (~13.1 MB), explicitly released for "
                "commercial LLM tuning subject to CC-BY-SA-3.0 acceptance."
            ),
        },
        {
            "source_id": "wikimedia_wikipedia_dumps",
            "name": "Wikimedia / Wikipedia Dumps (enwiki / hiwiki)",
            "language_group": "english",
            "origin_type": "human_authored",
            "source_url": "https://dumps.wikimedia.org/",
            "reference_url": "https://dumps.wikimedia.org/",
            "publisher": "Wikimedia Foundation & volunteer editors",
            "repo_license": "CC-BY-SA-4.0 / GFDL dual license",
            "underlying_content_license": "CC-BY-SA-4.0 / GFDL (occasional unflagged snippets)",
            "commercial_use": "conditional",
            "ai_ml_training": "restricted",
            "attribution_requirements": "Credit, license link, and modification notice.",
            "share_alike_obligations": "Yes — CC-BY-SA-4.0 for redistributed derivatives/RAG.",
            "non_commercial_restriction": False,
            "indian_copyright_notes": (
                "Share-alike implications on trained weights remain debated; hiwiki is Devanagari."
            ),
            "classification": "NEEDS_LEGAL_REVIEW",
            "download_enabled": False,
            "verification_date": "2026-12-24",
            "evidence": "Dual-licensed CC-BY-SA-4.0/GFDL; bulk download load limits apply.",
        },
        {
            "source_id": "huggingface_cosmopedia",
            "name": "HuggingFaceTB/cosmopedia (openstax, stories)",
            "language_group": "english",
            "origin_type": "synthetic",
            "source_url": "https://huggingface.co/datasets/HuggingFaceTB/cosmopedia",
            "reference_url": "https://huggingface.co/datasets/HuggingFaceTB/cosmopedia",
            "publisher": "Hugging Face (HuggingFaceTB)",
            "repo_license": "Apache-2.0",
            "underlying_content_license": "Synthetic text derived from seed sources (OpenStax/web)",
            "commercial_use": "unknown",
            "ai_ml_training": "unknown",
            "attribution_requirements": "Verify OpenStax CC-BY attribution & upstream seed terms.",
            "share_alike_obligations": "Verify per subset.",
            "non_commercial_restriction": False,
            "indian_copyright_notes": "Underlying web seeds remain legally unverified.",
            "classification": "NEEDS_LEGAL_REVIEW",
            "download_enabled": False,
            "verification_date": "2026-12-24",
            "evidence": "Phase 23 and Phase 37 kept legal clearance open due to seed provenance.",
        },
        {
            "source_id": "huggingface_fineweb_edu",
            "name": "HuggingFaceFW/fineweb-edu",
            "language_group": "english",
            "origin_type": "licensed_third_party",
            "source_url": "https://huggingface.co/datasets/HuggingFaceFW/fineweb-edu",
            "reference_url": "https://huggingface.co/datasets/HuggingFaceFW/fineweb-edu",
            "publisher": "Hugging Face (HuggingFaceFW)",
            "repo_license": "ODC-By-1.0",
            "underlying_content_license": "Unverified third-party Common Crawl web pages",
            "commercial_use": "unknown",
            "ai_ml_training": "unknown",
            "attribution_requirements": "Credit Hugging Face for compilation (ODC-By-1.0).",
            "share_alike_obligations": "None under ODC-By-1.0.",
            "non_commercial_restriction": False,
            "indian_copyright_notes": (
                "ODC-By covers compilation only; India lacks explicit broad TDM commercial "
                "safe harbor for copyrighted web scrapes."
            ),
            "classification": "NEEDS_LEGAL_REVIEW",
            "download_enabled": False,
            "verification_date": "2026-12-24",
            "evidence": "Repo ODC-By badge does not clear underlying web copyrights (Phase 10/37).",
        },
        # ---------------- Roman Hinglish & Indic Sources ----------------
        {
            "source_id": "local_hinglish_v3_approved_subset",
            "name": "Local Phase 42 Approved Hinglish v3 Subset (725 records, 20,421 words)",
            "language_group": "roman_hinglish",
            "origin_type": "synthetic",
            "source_url": "https://github.com/Mouktik-chalia/Bhondu-AI",
            "reference_url": "https://github.com/Mouktik-chalia/Bhondu-AI",
            "publisher": "Bhondu AI (first-party synthetic, human-reviewed)",
            "repo_license": "First-party project asset",
            "underlying_content_license": "First-party synthetic; no third-party text copied",
            "commercial_use": "allowed",
            "ai_ml_training": "allowed",
            "attribution_requirements": "Internal provenance disclosure (synthetic, not human).",
            "share_alike_obligations": "None.",
            "non_commercial_restriction": False,
            "indian_copyright_notes": "First-party synthetic; zero Devanagari/PII verified.",
            "classification": "APPROVED",
            "download_enabled": False,
            "verification_date": "2026-12-24",
            "evidence": (
                "Phase 42 extracted 725 rubric-complete, safety=PASS, deduplicated APPROVE "
                "records (20,421 words) from hinglish_decisions_log.jsonl."
            ),
        },
        {
            "source_id": "local_hinglish_v3_unapproved_remainder",
            "name": "Local Hinglish v3 Remainder (100 pending, 156 needs_rev, 18 legacy unscored)",
            "language_group": "roman_hinglish",
            "origin_type": "synthetic",
            "source_url": "https://github.com/Mouktik-chalia/Bhondu-AI",
            "reference_url": "https://github.com/Mouktik-chalia/Bhondu-AI",
            "publisher": "Bhondu AI (first-party synthetic)",
            "repo_license": "First-party project asset",
            "underlying_content_license": "First-party synthetic pending review/revision",
            "commercial_use": "conditional",
            "ai_ml_training": "restricted",
            "attribution_requirements": "Internal provenance disclosure.",
            "share_alike_obligations": "None.",
            "non_commercial_restriction": False,
            "indian_copyright_notes": "Requires human rubric review completion before promotion.",
            "classification": "CONDITIONAL",
            "download_enabled": False,
            "verification_date": "2026-12-24",
            "evidence": "Phase 41/42 audits show 274 unpromoted records remain outside training.",
        },
        {
            "source_id": "local_hinglish_pilot_500_5000",
            "name": "Local Phase 31+32 Synthetic Pilots (pilot_500, pilot_5000)",
            "language_group": "roman_hinglish",
            "origin_type": "synthetic",
            "source_url": "https://github.com/Mouktik-chalia/Bhondu-AI",
            "reference_url": "https://github.com/Mouktik-chalia/Bhondu-AI",
            "publisher": "Bhondu AI (early template scripts)",
            "repo_license": "First-party project asset",
            "underlying_content_license": "First-party synthetic (quarantined quality)",
            "commercial_use": "restricted",
            "ai_ml_training": "prohibited",
            "attribution_requirements": "N/A (quarantined).",
            "share_alike_obligations": "None.",
            "non_commercial_restriction": False,
            "indian_copyright_notes": "Quarantined due to template collapse, not copyright.",
            "classification": "REJECTED",
            "download_enabled": False,
            "verification_date": "2026-12-24",
            "evidence": "Phase 37 quarantined pilot_500/pilot_5000 for severe template repetition.",
        },
        {
            "source_id": "ai4bharat_sangraha",
            "name": "AI4Bharat Sangraha (Indic compilation)",
            "language_group": "roman_hinglish",
            "origin_type": "licensed_third_party",
            "source_url": "https://huggingface.co/datasets/ai4bharat/sangraha",
            "reference_url": "https://huggingface.co/datasets/ai4bharat/sangraha",
            "publisher": "AI4Bharat (IIT Madras)",
            "repo_license": "CC-BY-4.0",
            "underlying_content_license": (
                "Mixed web crawls, OCR & translated Wikimedia (unverified)"
            ),
            "commercial_use": "unknown",
            "ai_ml_training": "unknown",
            "attribution_requirements": "Credit AI4Bharat (CC-BY-4.0); check Wiki SA subsets.",
            "share_alike_obligations": "Applies to Wikimedia-derived subsets.",
            "non_commercial_restriction": False,
            "indian_copyright_notes": (
                "Outer CC-BY-4.0 does not clear third-party scraped websites. Also primarily "
                "native scripts (e.g. Devanagari), not Roman Hinglish."
            ),
            "classification": "NEEDS_LEGAL_REVIEW",
            "download_enabled": False,
            "verification_date": "2026-12-24",
            "evidence": (
                "Documented in DATASET_CANDIDATES.md; script & underlying copyright mismatch."
            ),
        },
        {
            "source_id": "public_scraped_roman_hinglish_social",
            "name": "Public Scraped Social/Chat/Movie Roman Hinglish Datasets",
            "language_group": "roman_hinglish",
            "origin_type": "licensed_third_party",
            "source_url": "https://huggingface.co/datasets",
            "reference_url": "https://huggingface.co/datasets",
            "publisher": "Various third-party uploaders",
            "repo_license": "Varies (often MIT/CC-BY or unspecified)",
            "underlying_content_license": "Unverified social posts, subtitles, chats, or news",
            "commercial_use": "prohibited",
            "ai_ml_training": "prohibited",
            "attribution_requirements": "Unclear / unverifiable.",
            "share_alike_obligations": "Unclear.",
            "non_commercial_restriction": True,
            "indian_copyright_notes": (
                "High copyright, privacy/PII, and platform-ToS violation risk under Indian law."
            ),
            "classification": "REJECTED",
            "download_enabled": False,
            "verification_date": "2026-12-24",
            "evidence": "Phase 37 policy rejects/quarantines scraped social/subtitle sources.",
        },
    ]


def validate_source_entry(entry: dict[str, Any]) -> list[str]:
    """Validate required licensing, provenance, and classification fields."""
    errors: list[str] = []
    required = (
        "source_id",
        "name",
        "language_group",
        "origin_type",
        "source_url",
        "publisher",
        "repo_license",
        "underlying_content_license",
        "attribution_requirements",
        "share_alike_obligations",
        "indian_copyright_notes",
        "classification",
        "verification_date",
        "evidence",
    )
    for field in required:
        if not str(entry.get(field, "")).strip():
            errors.append(f"missing required field '{field}'")

    if entry.get("classification") not in VALID_CLASSIFICATIONS:
        errors.append(f"invalid classification {entry.get('classification')!r}")
    if entry.get("origin_type") not in VALID_ORIGINS:
        errors.append(f"invalid origin_type {entry.get('origin_type')!r}")
    if not str(entry.get("source_url", "")).startswith("https://"):
        errors.append("source_url must use https://")
    if not _ISO_DATE_RE.match(str(entry.get("verification_date", ""))):
        errors.append("verification_date must be ISO YYYY-MM-DD")
    if not isinstance(entry.get("download_enabled"), bool):
        errors.append("download_enabled must be boolean")
    return errors


def check_acquisition_gate(
    entry: dict[str, Any],
    *,
    downloads_enabled: bool = False,
) -> dict[str, Any]:
    """Enforce download-disabled-by-default and explicit per-source approval gates."""
    sid = str(entry.get("source_id", "<unknown>"))
    if not downloads_enabled:
        return {
            "source_id": sid,
            "allowed": False,
            "quarantined": True,
            "reason": "Downloads are disabled by default (Phase 43 safety gate).",
        }
    if entry.get("download_enabled") is not True:
        return {
            "source_id": sid,
            "allowed": False,
            "quarantined": True,
            "reason": f"Source '{sid}' does not have explicit per-source download approval.",
        }
    if entry.get("classification") != "APPROVED":
        return {
            "source_id": sid,
            "allowed": False,
            "quarantined": True,
            "reason": (
                f"Source '{sid}' classification is {entry.get('classification')!r} "
                "(must be 'APPROVED')."
            ),
        }
    if entry.get("non_commercial_restriction") is True:
        return {
            "source_id": sid,
            "allowed": False,
            "quarantined": True,
            "reason": f"Source '{sid}' has non-commercial restrictions.",
        }
    return {
        "source_id": sid,
        "allowed": True,
        "quarantined": False,
        "reason": "Approved for controlled ingestion.",
    }


def screen_record_for_quarantine(text: str) -> dict[str, Any]:
    """Screen a candidate record for Devanagari contamination or PII before staging."""
    reasons: list[str] = []
    if not text.strip():
        reasons.append("empty_text")
    if _DEVANAGARI_RE.search(text):
        reasons.append("devanagari_script_excluded")
    if _EMAIL_RE.search(text) or _PHONE_RE.search(text):
        reasons.append("pii_pattern_detected")
    return {"quarantined": bool(reasons), "reasons": reasons}


def build_corpus_targets(
    approved_hinglish_words: int = 20421,
    approved_english_words: int = 0,
) -> dict[str, Any]:
    """Calculate staged corpus-size targets and exact gaps from Phase 42 baseline."""
    stages = [
        {
            "stage": "stage_1_pipeline_smoke",
            "purpose": "End-to-end training/eval/checkpoint smoke test (not chat quality).",
            "english_target_words": 100_000,
            "roman_hinglish_target_words": 20_000,
            "total_target_words": 120_000,
            "mix_pct": {"english": 83.3, "roman_hinglish": 16.7},
        },
        {
            "stage": "stage_2_small_model_experiment",
            "purpose": "Meaningful small-model (~1M–3M params) bilingual fluency experiment.",
            "english_target_words": 3_500_000,
            "roman_hinglish_target_words": 1_500_000,
            "total_target_words": 5_000_000,
            "mix_pct": {"english": 70.0, "roman_hinglish": 30.0},
        },
        {
            "stage": "stage_3_base_model_baseline",
            "purpose": "First credible baseline for configs/base.yaml (13.8M params, 8k vocab).",
            "english_target_words": 35_000_000,
            "roman_hinglish_target_words": 15_000_000,
            "total_target_words": 50_000_000,
            "mix_pct": {"english": 70.0, "roman_hinglish": 30.0},
        },
    ]
    for st in stages:
        st["english_gap_words"] = max(0, st["english_target_words"] - approved_english_words)
        st["roman_hinglish_gap_words"] = max(
            0, st["roman_hinglish_target_words"] - approved_hinglish_words
        )
        st["total_gap_words"] = st["english_gap_words"] + st["roman_hinglish_gap_words"]

    return {
        "schema_version": 43,
        "generated_at": datetime.now(UTC).isoformat(),
        "current_verified_approved_baseline": {
            "english_approved_words": approved_english_words,
            "roman_hinglish_approved_words": approved_hinglish_words,
            "total_approved_words": approved_english_words + approved_hinglish_words,
            "note": (
                "Derived from Phase 42 rubric-complete subset (725 synthetic, human-reviewed "
                "records). All 23 Gutenberg books (2,253,611 words) remain PENDING_LEGAL_REVIEW."
            ),
        },
        "priority_domains": [
            "natural_dialogue",
            "multi_turn_conversations",
            "explanations_teaching",
            "qa_detailed",
            "reasoning_problem_solving",
            "programming_technical",
            "indian_everyday_contexts",
            "code_switching_roman_hinglish",
        ],
        "script_policy": "Roman script only; Devanagari excluded from target corpus.",
        "data_origin_policy": (
            "Explicitly separate human_authored, licensed_third_party, and synthetic records. "
            "Avoid template collapse and repetitive generated conversations."
        ),
        "staged_targets": stages,
    }


def generate_phase43_reports(root: Path = ROOT) -> tuple[Path, Path]:
    """Write machine-readable Phase 43 legal audit and corpus target reports."""
    registry = get_source_registry()
    validation_errors: dict[str, list[str]] = {}
    for entry in registry:
        errs = validate_source_entry(entry)
        if errs:
            validation_errors[entry["source_id"]] = errs

    by_class: dict[str, list[str]] = {c: [] for c in sorted(VALID_CLASSIFICATIONS)}
    for entry in registry:
        by_class[entry["classification"]].append(entry["source_id"])

    audit_payload = {
        "schema_version": 43,
        "generated_at": datetime.now(UTC).isoformat(),
        "downloads_executed": False,
        "downloads_enabled_default": False,
        "validation_errors": validation_errors,
        "classification_summary": {k: len(v) for k, v in by_class.items()},
        "sources_by_classification": by_class,
        "sources": registry,
    }

    # Read Phase 42 verified baseline dynamically if present
    p42_path = root / "reports/phase42/corpus_quality_report.json"
    hg_words = 20421
    if p42_path.is_file():
        p42 = json.loads(p42_path.read_text(encoding="utf-8"))
        hg_words = int(p42.get("total_approved_words", hg_words))
    targets_payload = build_corpus_targets(
        approved_hinglish_words=hg_words, approved_english_words=0
    )

    out_dir = root / "reports/phase43"
    out_dir.mkdir(parents=True, exist_ok=True)
    audit_path = out_dir / "source_legal_audit.json"
    targets_path = out_dir / "corpus_targets.json"
    audit_path.write_text(
        json.dumps(audit_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    targets_path.write_text(
        json.dumps(targets_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return audit_path, targets_path


def get_phase45_english_expansion_sources() -> list[dict[str, Any]]:
    """Return Phase 45 English corpus expansion candidates (all downloads disabled)."""
    return [
        {
            "source_id": "openstax_textbooks_cc_by",
            "name": "OpenStax Peer-Reviewed Textbooks (CC-BY-4.0)",
            "language_group": "english",
            "origin_type": "licensed_third_party",
            "source_url": "https://openstax.org/",
            "reference_url": "https://openstax.org/license",
            "publisher": "OpenStax (Rice University)",
            "repo_license": "CC-BY-4.0",
            "underlying_content_license": (
                "CC-BY-4.0 (check individual embedded third-party figures/quotes)"
            ),
            "commercial_use": "allowed",
            "ai_ml_training": "allowed_with_attribution",
            "attribution_requirements": "Credit OpenStax, title, and link to CC-BY-4.0.",
            "share_alike_obligations": "None (permissive CC-BY-4.0).",
            "non_commercial_restriction": False,
            "indian_copyright_notes": (
                "CC-BY-4.0 permits commercial derivative use globally with attribution; "
                "strip third-party copyrighted figures/sidebars noted in source metadata."
            ),
            "intended_use": "pretraining",
            "classification": "CONDITIONAL",
            "download_enabled": False,
            "verification_date": "2026-12-24",
            "evidence": (
                "High-quality structured educational prose (science, CS, math, economics). "
                "Verify third-party asset notices and attribution workflow before ingestion."
            ),
        },
        {
            "source_id": "us_govinfo_public_domain",
            "name": "U.S. Government Publications (GovInfo)",
            "language_group": "english",
            "origin_type": "licensed_third_party",
            "source_url": "https://www.govinfo.gov/",
            "reference_url": "https://www.govinfo.gov/about",
            "publisher": "U.S. Government Publishing Office (GPO)",
            "repo_license": "U.S. Public Domain (17 U.S.C. § 105)",
            "underlying_content_license": (
                "US federal works PD domestically; contractor/third-party material varies"
            ),
            "commercial_use": "conditional",
            "ai_ml_training": "allowed_with_review",
            "attribution_requirements": "Recommended citation; no endorsement implication.",
            "share_alike_obligations": "None.",
            "non_commercial_restriction": False,
            "indian_copyright_notes": (
                "17 U.S.C. § 105 applies within the US; verify international/Indian copyright "
                "status and exclude contractor-authored copyrighted inserts."
            ),
            "intended_use": "pretraining",
            "classification": "NEEDS_LEGAL_REVIEW",
            "download_enabled": False,
            "verification_date": "2026-12-24",
            "evidence": (
                "Strong formal English explanatory & policy prose; requires selective filtering "
                "to exclude third-party appendices and personal data."
            ),
        },
        {
            "source_id": "standard_ebooks_pd",
            "name": "Standard Ebooks (Curated Public-Domain Literature)",
            "language_group": "english",
            "origin_type": "licensed_third_party",
            "source_url": "https://standardebooks.org/",
            "reference_url": "https://standardebooks.org/about",
            "publisher": "Standard Ebooks volunteer project",
            "repo_license": "CC0-1.0 (curation/formatting, US PD source texts)",
            "underlying_content_license": "US Public Domain; non-US terms vary per book",
            "commercial_use": "conditional",
            "ai_ml_training": "allowed_with_review",
            "attribution_requirements": "Follow CC0 / project guidelines; strip cover art.",
            "share_alike_obligations": "None.",
            "non_commercial_restriction": False,
            "indian_copyright_notes": (
                "Same Indian Copyright Act Sec. 22 per-book verification needed as Gutenberg."
            ),
            "intended_use": "pretraining",
            "classification": "NEEDS_LEGAL_REVIEW",
            "download_enabled": False,
            "verification_date": "2026-12-24",
            "evidence": (
                "Cleaner typography and fewer OCR artifacts than raw Gutenberg, but carries "
                "the same per-book Indian copyright verification requirement."
            ),
        },
        {
            "source_id": "bigcode_the_stack_v2_permissive",
            "name": "The Stack v2 (Permissive License Subsets)",
            "language_group": "english",
            "origin_type": "licensed_third_party",
            "source_url": "https://huggingface.co/datasets/bigcode/the-stack-v2",
            "reference_url": "https://huggingface.co/datasets/bigcode/the-stack-v2",
            "publisher": "BigCode / Software Heritage",
            "repo_license": "Per-repository open-source licenses",
            "underlying_content_license": "Mixed OSS (MIT/Apache/BSD/etc.); opt-out respected",
            "commercial_use": "conditional",
            "ai_ml_training": "allowed_with_review",
            "attribution_requirements": "Retain per-repo license/copyright notices if needed.",
            "share_alike_obligations": "Exclude GPL/AGPL/copyleft subsets for permissive posture.",
            "non_commercial_restriction": False,
            "indian_copyright_notes": (
                "Filter strictly to MIT/Apache-2.0/BSD subsets and honor BigCode opt-out list."
            ),
            "intended_use": "pretraining",
            "classification": "NEEDS_LEGAL_REVIEW",
            "download_enabled": False,
            "verification_date": "2026-12-24",
            "evidence": (
                "Strong technical/programming coverage; requires license filtering, secret/PII "
                "scanning, and Software Heritage access review."
            ),
        },
        {
            "source_id": "huggingface_no_robots",
            "name": "HuggingFaceH4/no_robots (10k human instructions)",
            "language_group": "english",
            "origin_type": "human_authored",
            "source_url": "https://huggingface.co/datasets/HuggingFaceH4/no_robots",
            "reference_url": "https://huggingface.co/datasets/HuggingFaceH4/no_robots",
            "publisher": "Hugging Face (H4)",
            "repo_license": "CC-BY-NC-4.0",
            "underlying_content_license": "CC-BY-NC-4.0 (human-authored, non-commercial)",
            "commercial_use": "prohibited",
            "ai_ml_training": "prohibited",
            "attribution_requirements": "N/A (rejected for commercial training).",
            "share_alike_obligations": "None (NC restriction blocks commercial use).",
            "non_commercial_restriction": True,
            "indian_copyright_notes": (
                "CC-BY-NC-4.0 strictly forbids commercial training or commercial product use."
            ),
            "intended_use": "sft",
            "classification": "REJECTED",
            "download_enabled": False,
            "verification_date": "2026-12-24",
            "evidence": "Explicit NC license on official dataset card; blocked by policy.",
        },
        {
            "source_id": "common_pile_comma_v01_non_gutenberg",
            "name": "Common Pile v0.1 (Non-Gutenberg PD/CC-BY subsets)",
            "language_group": "english",
            "origin_type": "licensed_third_party",
            "source_url": "https://huggingface.co/common-pile",
            "reference_url": "https://arxiv.org/abs/2506.05209",
            "publisher": "EleutherAI, Hugging Face, Ai2, Vector Institute & collaborators",
            "repo_license": "Open Definition 2.1 / Public Domain curation",
            "underlying_content_license": "Per-subset PD, CC0, CC-BY, CC-BY-SA, permissive OSS",
            "commercial_use": "conditional",
            "ai_ml_training": "allowed_with_review",
            "attribution_requirements": "Per-subset credit for CC-BY / CC-BY-SA components.",
            "share_alike_obligations": "Applies only to CC-BY-SA subsets (filterable).",
            "non_commercial_restriction": False,
            "indian_copyright_notes": (
                "Audit individual subsets before ingestion to avoid metadata/laundering errors."
            ),
            "intended_use": "pretraining",
            "classification": "NEEDS_LEGAL_REVIEW",
            "download_enabled": False,
            "verification_date": "2026-12-24",
            "evidence": (
                "~8 TB raw curated collection (30+ sources) explicitly excluding NC/ND; "
                "subset-level verification required."
            ),
        },
    ]


def generate_phase45_reports(root: Path = ROOT) -> tuple[Path, Path]:
    """Generate Phase 45 English source registry and comparison JSON reports."""
    p43_english = [s for s in get_source_registry() if s["language_group"] == "english"]
    p45_new = get_phase45_english_expansion_sources()
    all_english = p43_english + p45_new

    validation_errors: dict[str, list[str]] = {}
    for entry in all_english:
        errs = validate_source_entry(entry)
        if errs:
            validation_errors[entry["source_id"]] = errs

    by_class: dict[str, list[str]] = {c: [] for c in sorted(VALID_CLASSIFICATIONS)}
    for entry in all_english:
        by_class[entry["classification"]].append(entry["source_id"])

    registry_payload = {
        "schema_version": 45,
        "generated_at": datetime.now(UTC).isoformat(),
        "downloads_executed": False,
        "downloads_enabled_default": False,
        "validation_errors": validation_errors,
        "classification_summary": {k: len(v) for k, v in by_class.items()},
        "sources_by_classification": by_class,
        "sources": all_english,
    }

    comparison_rows = [
        {
            "source_id": "openstax_textbooks_cc_by",
            "intended_use": "pretraining",
            "classification": "CONDITIONAL",
            "format": "long-form educational prose",
            "license": "CC-BY-4.0",
            "estimated_scale_note": (
                "Dozens of full textbooks (multi-million words; exact count unverified)"
            ),
            "recommended_priority": 1,
        },
        {
            "source_id": "openassistant_oasst1",
            "intended_use": "sft",
            "classification": "CONDITIONAL",
            "format": "multi-turn human dialogue trees",
            "license": "Apache-2.0",
            "estimated_scale_note": "161,443 messages / 10k+ trees (~160 MB reported on card)",
            "recommended_priority": 2,
        },
        {
            "source_id": "databricks_dolly_15k",
            "intended_use": "sft",
            "classification": "CONDITIONAL",
            "format": "instruction/response pairs",
            "license": "CC-BY-SA-3.0",
            "estimated_scale_note": "~15,000 records (~13.1 MB JSONL reported on card)",
            "recommended_priority": 3,
        },
        {
            "source_id": "local_gutenberg_23_books",
            "intended_use": "pretraining",
            "classification": "NEEDS_LEGAL_REVIEW",
            "format": "long-form classic literature",
            "license": "US PD (India Sec. 22 review pending)",
            "estimated_scale_note": "2,253,611 cleaned words (already local)",
            "recommended_priority": 4,
        },
        {
            "source_id": "common_pile_comma_v01_non_gutenberg",
            "intended_use": "pretraining",
            "classification": "NEEDS_LEGAL_REVIEW",
            "format": "curated diverse web/academic/gov/code",
            "license": "Open Def 2.1 / PD per subset",
            "estimated_scale_note": "~8 TB full raw collection (subset-selectable)",
            "recommended_priority": 5,
        },
    ]

    comparison_payload = {
        "schema_version": 45,
        "generated_at": datetime.now(UTC).isoformat(),
        "downloads_executed": False,
        "corpus_scale_targets_words": {
            "general_english_pretraining": {"stage_2": 3_500_000, "stage_3": 35_000_000},
            "english_conversational_sft": {"stage_2": 500_000, "stage_3": 5_000_000},
            "roman_hinglish_instruction": {"stage_2": 1_500_000, "stage_3": 15_000_000},
        },
        "top_five_english_sources": comparison_rows,
        "cost_and_storage_notes": (
            "No paid APIs required for CC-BY / Apache-2.0 / PD sources. Exact disk/bandwidth "
            "costs depend on subset selection and are not estimated precisely until approved."
        ),
    }

    out_dir = root / "reports/phase45"
    out_dir.mkdir(parents=True, exist_ok=True)
    reg_path = out_dir / "english_source_registry.json"
    cmp_path = out_dir / "source_comparison.json"
    reg_path.write_text(
        json.dumps(registry_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    cmp_path.write_text(
        json.dumps(comparison_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return reg_path, cmp_path


def main(argv: Sequence[str] | None = None) -> int:
    _ = argv
    audit_path, targets_path = generate_phase43_reports(ROOT)
    print(f"Generated {audit_path}")
    print(f"Generated {targets_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
