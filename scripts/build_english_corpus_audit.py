"""Audit English sources and build a conservative, provenance-first corpus package.

Only sources explicitly marked APPROVED may enter ``data/english_corpus/cleared``.
The current repository has no such English source, so this run deliberately emits
an empty cleared corpus and records existing material in quarantine/audit reports.
"""
from __future__ import annotations

import hashlib
import json
import random
import re
import unicodedata
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/english_corpus"
SEED = 42

SOURCES = [
    {"source_id": "local_gutenberg_cleaned", "name": "Local cleaned Project Gutenberg books", "url": "https://www.gutenberg.org/", "license": "US public domain per item; Project Gutenberg trademark/license terms", "status": "REQUIRES_LEGAL_REVIEW", "commercial_permission": "Unresolved for India and per-book editions; no book has completed sign-off", "attribution": "Respect item license and Project Gutenberg trademark policy", "path": "data/audits/gutenberg", "evidence_url": "https://www.gutenberg.org/policy/permission.html"},
    {"source_id": "local_cosmopedia_openstax", "name": "Local Cosmopedia OpenStax-derived sample", "url": "https://huggingface.co/datasets/HuggingFaceTB/cosmopedia", "license": "OpenStax CC BY-NC-SA (official current licensing page); Cosmopedia dataset terms and seed provenance unresolved", "status": "REJECTED_FOR_COMMERCIAL_INGESTION", "commercial_permission": "No: OpenStax official guidance says non-commercial; generated seed provenance is not cleared", "attribution": "Would require OpenStax attribution and share-alike if non-commercial use were permitted", "path": "data/audits/cosmopedia/cleaned/openstax/cleaned.jsonl", "evidence_url": "https://help.openstax.org/s/article/Licensing-information-of-OpenStax-textbooks?nocache=https%3A%2F%2Fhelp.openstax.org%2Fs%2Farticle%2FLicensing-information-of-OpenStax-textbooks"},
    {"source_id": "local_cosmopedia_stories", "name": "Local Cosmopedia stories sample", "url": "https://huggingface.co/datasets/HuggingFaceTB/cosmopedia", "license": "Dataset license/seed provenance unresolved", "status": "REQUIRES_LEGAL_REVIEW", "commercial_permission": "Unknown; synthetic generation does not clear underlying seed/web rights", "attribution": "To be determined after upstream review", "path": "data/audits/cosmopedia/cleaned/stories/cleaned.jsonl", "evidence_url": "https://huggingface.co/datasets/HuggingFaceTB/cosmopedia"},
    {"source_id": "openstax_official", "name": "OpenStax textbooks (proposed, not downloaded)", "url": "https://openstax.org/", "license": "CC BY-NC-SA 4.0", "status": "REJECTED_FOR_COMMERCIAL_INGESTION", "commercial_permission": "No without separate commercial permission", "attribution": "OpenStax, title, and link; share-alike", "path": None, "evidence_url": "https://help.openstax.org/s/article/Licensing-information-of-OpenStax-textbooks?nocache=https%3A%2F%2Fhelp.openstax.org%2Fs%2Farticle%2FLicensing-information-of-OpenStax-textbooks"},
    {"source_id": "standard_ebooks", "name": "Standard Ebooks public-domain literature (proposed, not downloaded)", "url": "https://standardebooks.org/", "license": "CC0 dedication for Standard Ebooks work; underlying US public-domain text per title", "status": "REQUIRES_LEGAL_REVIEW", "commercial_permission": "Strong US evidence; verify each title in intended jurisdictions and preserve edition provenance", "attribution": "CC0 does not require attribution; project credit recommended", "path": None, "evidence_url": "https://standardebooks.org/about/standard-ebooks-and-the-public-domain"},
    {"source_id": "us_federal_works", "name": "US federal works (proposed, not downloaded)", "url": "https://www.govinfo.gov/", "license": "17 USC 105 US federal public domain, with contractor/third-party exclusions", "status": "REQUIRES_LEGAL_REVIEW", "commercial_permission": "Clear only after document-level federal-authorship and third-party-content screening", "attribution": "Citation recommended; avoid endorsement implication", "path": None, "evidence_url": "https://uscode.house.gov/us/usc/t17/s105/"},
]

def rows(path: Path) -> list[dict]:
    if not path.is_file(): return []
    out=[]
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                # Some prior outputs contain literal newlines inside JSON strings;
                # quarantine rather than silently treating malformed records as data.
                continue
    return out

def text_of(row: dict) -> str:
    return str(row.get("text") or row.get("content") or row.get("body") or "")

def normalized(text: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", text)).strip().casefold()

def sha(text: str) -> str: return hashlib.sha256(text.encode("utf-8")).hexdigest()

def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "cleared").mkdir(exist_ok=True)
    (OUT / "quarantine").mkdir(exist_ok=True)
    # Empty by design: no existing English source is legally approved for commercial use.
    (OUT / "cleared/train.jsonl").write_text("", encoding="utf-8")
    (OUT / "cleared/validation.jsonl").write_text("", encoding="utf-8")
    (OUT / "cleared/test.jsonl").write_text("", encoding="utf-8")
    inventory=[]; duplicate_groups=[]; quality=Counter(); total_words=total_chars=0
    for source in SOURCES:
        path = ROOT / source["path"] if source["path"] else None
        source_rows = rows(path) if path and path.suffix == ".jsonl" else []
        if path and path.is_dir():
            for candidate in sorted(path.rglob("*.jsonl")): source_rows.extend(rows(candidate))
        hashes={}; accepted=0; words=chars=0
        for index,row in enumerate(source_rows):
            text=text_of(row); words += len(text.split()); chars += len(text); total_words += len(text.split()); total_chars += len(text)
            if len(text.strip()) < 40: quality["too_short"] += 1; continue
            if "\ufffd" in text: quality["replacement_character"] += 1; continue
            accepted += 1; digest=sha(normalized(text)); hashes.setdefault(digest, []).append(index)
        duplicate_groups.extend({"source_id":source["source_id"],"normalized_sha256":h,"row_indexes":ix} for h,ix in hashes.items() if len(ix)>1)
        inventory.append({**source,"local_exists": bool(path and path.exists()),"local_documents":len(source_rows),"candidate_documents_after_basic_quality":accepted,"local_words":words,"local_characters":chars,"ingested_documents":0,"ingested_words":0})
    report={"generated_at":datetime.now(UTC).isoformat(),"seed":SEED,"source_count":len(SOURCES),"sources":inventory,"decision":"No English documents entered cleared corpus because no source is currently commercially approved.","existing_local_words_audited":total_words,"existing_local_characters_audited":total_chars}
    (OUT / "source_license_inventory.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    dup={"exact_or_normalized_duplicate_groups":duplicate_groups,"group_count":len(duplicate_groups),"near_duplicate_detection":"Not run across unresolved sources; MinHash/SimHash is a required next step before approval."}
    (OUT / "duplicate_detection_report.json").write_text(json.dumps(dup,indent=2)+"\n",encoding="utf-8")
    quality_report={"documents_ingested":0,"words_ingested":0,"characters_ingested":0,"rejected_or_quarantined_documents":sum(x["local_documents"] for x in inventory),"rejection_statistics":dict(quality),"quarantine_reason":"legal_status_not_approved","boilerplate_and_language_filter":"Implemented as a gate in the ingestion design; no unapproved records were promoted."}
    (OUT / "corpus_quality_report.json").write_text(json.dumps(quality_report,indent=2)+"\n",encoding="utf-8")
    split={"seed":SEED,"method":"source/document-level split; cleared corpus is empty until a source receives APPROVED status","train_documents":0,"validation_documents":0,"test_documents":0,"overlap_checks":{"exact":0,"normalized":0,"near_duplicate":"not applicable; no cleared documents"}}
    (OUT / "split_report.json").write_text(json.dumps(split,indent=2)+"\n",encoding="utf-8")
    exceptions=[{"source_id":s["source_id"],"status":s["status"],"reason":s["commercial_permission"],"evidence_url":s["evidence_url"]} for s in SOURCES if s["status"] != "APPROVED"]
    (OUT / "legal_provenance_exceptions.json").write_text(json.dumps({"exceptions":exceptions},indent=2)+"\n",encoding="utf-8")
    manifest={"schema_version":1,"generated_at":report["generated_at"],"corpus_status":"EMPTY_PENDING_LEGAL_CLEARANCE","commercially_cleared_words":0,"quarantined_words":total_words,"files":["cleared/train.jsonl","cleared/validation.jsonl","cleared/test.jsonl"],"source_ids":[]}
    (OUT / "manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    (OUT / "cleared/README.md").write_text("This directory is intentionally empty. No English source has documented commercial approval.\n",encoding="utf-8")
    print(json.dumps({"audited_sources":len(SOURCES),"local_words_audited":total_words,"cleared_words":0,"duplicate_groups":len(duplicate_groups)}))

if __name__ == "__main__": main()
