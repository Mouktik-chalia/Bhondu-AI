"""Rights-gated, idempotent corpus expansion utilities and audit runner."""
# ruff: noqa: E401, E501, I001

from __future__ import annotations
import hashlib, json, re
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/corpus_expansion"
ALLOWED = {"APPROVED_CC0", "APPROVED_CC_BY_4"}


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().casefold()


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def enforce_license_gate(source: dict) -> None:
    if source.get("status") not in ALLOWED:
        raise PermissionError(f"Source is not cleared: {source.get('source_id')}")
    for field in ("license", "license_url", "commercial_use", "evidence_url"):
        if field not in source or source[field] is None or source[field] == "":
            raise ValueError(f"Missing legal gate field: {field}")
    if source["commercial_use"] is not True:
        raise PermissionError("commercial_use must be true")


def grouped_split(records: list[dict], seed: int = 42) -> dict[str, list[dict]]:
    groups = {}
    for record in records:
        groups.setdefault(record["source_id"], []).append(record)
    names = sorted(groups)  # deterministic source-level assignment
    n = len(names)
    a = max(1, round(n * 0.8)) if n else 0
    b = max(a, min(n - 1, round(n * 0.9))) if n > 1 else n
    return {
        "train": [r for name in names[:a] for r in groups[name]],
        "validation": [r for name in names[a:b] for r in groups[name]],
        "test": [r for name in names[b:] for r in groups[name]],
    }


def audit() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    now = datetime.now(UTC).isoformat()
    sources = [
        {
            "source_id": "databricks_dolly_15k",
            "publisher": "Databricks",
            "url": "https://huggingface.co/datasets/databricks/databricks-dolly-15k",
            "license": "CC BY-SA 3.0",
            "license_url": "https://creativecommons.org/licenses/by-sa/3.0/legalcode",
            "commercial_use": True,
            "status": "REQUIRES_LEGAL_REVIEW",
            "evidence_url": "https://www.databricks.com/blog/2023/04/12/dolly-first-open-commercially-viable-instruction-tuned-llm",
            "restrictions": "Share-alike; attribution; referenced Wikipedia material; downstream model-weight implications require legal review",
        },
        {
            "source_id": "openassistant_oasst1",
            "publisher": "OpenAssistant/LAION",
            "url": "https://huggingface.co/datasets/OpenAssistant/oasst1",
            "license": "Apache-2.0",
            "license_url": "https://www.apache.org/licenses/LICENSE-2.0",
            "commercial_use": True,
            "status": "REQUIRES_LEGAL_REVIEW",
            "evidence_url": "https://huggingface.co/datasets/OpenAssistant/oasst1",
            "restrictions": "Contributor agreement, PII, safety, and provenance review required",
        },
        {
            "source_id": "common_pile_v01",
            "publisher": "Common Pile collaborators",
            "url": "https://huggingface.co/common-pile",
            "license": "Per-subset public-domain/open licenses",
            "license_url": "https://common-pile.github.io/",
            "commercial_use": False,
            "status": "REQUIRES_LEGAL_REVIEW",
            "evidence_url": "https://papers.neurips.cc/paper_files/paper/2025/file/52acc050138d6f40dad6f12f91a4ce22-Paper-Datasets_and_Benchmarks_Track.pdf",
            "restrictions": "Subset-level rights, license-laundering and third-party excerpts remain unresolved",
        },
        {
            "source_id": "wikimedia_enwiki",
            "publisher": "Wikimedia Foundation",
            "url": "https://dumps.wikimedia.org/",
            "license": "CC BY-SA 4.0 / GFDL with project-specific terms",
            "license_url": "https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use",
            "commercial_use": True,
            "status": "REQUIRES_LEGAL_REVIEW",
            "evidence_url": "https://meta.wikimedia.org/wiki/Data_dumps",
            "restrictions": "Share-alike, attribution, non-free/third-party content and model-weight implications",
        },
        {
            "source_id": "openstax_textbooks",
            "publisher": "OpenStax",
            "url": "https://openstax.org/",
            "license": "CC BY-NC-SA 4.0",
            "license_url": "https://help.openstax.org/s/article/Licensing-information-of-OpenStax-textbooks",
            "commercial_use": False,
            "status": "REJECTED",
            "evidence_url": "https://help.openstax.org/s/article/Licensing-information-of-OpenStax-textbooks",
            "restrictions": "Non-commercial restriction",
        },
        {
            "source_id": "phase42_hinglish",
            "publisher": "Bhondu AI first-party synthetic corpus",
            "url": "https://github.com/Mouktik-chalia/Bhondu-AI",
            "license": "First-party project asset",
            "license_url": "https://github.com/Mouktik-chalia/Bhondu-AI",
            "commercial_use": True,
            "status": "APPROVED_CC0",
            "evidence_url": "data/processed/phase42_approved/manifest.json",
            "restrictions": "Synthetic-origin, human-reviewed; not human-authored; not an English expansion source",
        },
    ]
    (OUT / "source_inventory.json").write_text(
        json.dumps({"generated_at": now, "sources": sources}, indent=2) + "\n", encoding="utf-8"
    )
    evidence = {
        "generated_at": now,
        "evidence": [
            {
                "source_id": s["source_id"],
                "url": s["evidence_url"],
                "description": s["restrictions"],
                "accessed_at": now,
                "confidence": "documented_but_not_final_legal_clearance",
            }
            for s in sources
        ],
    }
    (OUT / "license_evidence.json").write_text(
        json.dumps(evidence, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / "acquisition_manifest.json").write_text(
        json.dumps(
            {
                "generated_at": now,
                "downloads_performed": [],
                "quarantined_sources": [
                    s["source_id"] for s in sources if s["status"] not in ALLOWED
                ],
                "rights_gate": "Only APPROVED_CC0 and APPROVED_CC_BY_4 may be acquired; none of the English candidates qualifies in this run.",
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    (OUT / "corpus_quality_report.json").write_text(
        json.dumps(
            {
                "documents_cleared": 0,
                "cleared_words": 0,
                "quarantined_documents": 0,
                "malformed_records": 0,
                "exact_duplicates": 0,
                "normalized_duplicates": 0,
                "near_duplicates": "not run because no source passed the gate",
                "english_words": 0,
                "roman_hinglish_words": 0,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    (OUT / "split_manifest.json").write_text(
        json.dumps(
            {
                "seed": 42,
                "method": "grouped by source_id/document_id",
                "train_documents": 0,
                "validation_documents": 0,
                "test_documents": 0,
                "leakage_check": "vacuously passed; no acquired records",
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    (OUT / "SOURCE_DISCOVERY_REPORT.md").write_text(
        "# Source discovery report\n\nSix candidates were audited. No new English or Roman Hinglish source passed the acquisition gate in this run. OpenStax is rejected because its official terms are CC BY-NC-SA 4.0. Dolly, OASST1, Common Pile and Wikimedia require additional source-level or downstream-rights review despite documented reuse claims. Phase 42 is already approved first-party synthetic data, not a new English source.\n",
        encoding="utf-8",
    )
    (OUT / "CORPUS_EXPANSION_REPORT.md").write_text(
        "# Corpus expansion report\n\nNo external text was downloaded or ingested. Cleared documents: **0**. Cleared words: **0**. Quarantined/unresolved candidate sources: **5**. Existing Phase 42 data was preserved and not copied. The pipeline is idempotent, source-grouped, and refuses acquisition unless commercial-use evidence and a supported license gate are present.\n\nRemaining blockers are attribution/share-alike implications, underlying-text rights, contributor/PII review, jurisdictional scope, and legal treatment of trained weights.\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    audit()
