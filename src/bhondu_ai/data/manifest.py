"""Dataset manifest schema and provenance validation utilities for Bhondu AI."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

MANIFEST_VERSION = 1

MANIFEST_CATEGORIES: tuple[str, ...] = (
    "pretraining_text",
    "sft_conversations",
    "validation_data",
    "test_data",
)

VALID_PERMISSION_STATUSES: frozenset[str] = frozenset(
    {"allowed", "restricted", "prohibited", "unknown"}
)
VALID_APPROVAL_STATUSES: frozenset[str] = frozenset(
    {"approved", "pending_review", "rejected"}
)

REQUIRED_STRING_FIELDS: tuple[str, ...] = (
    "name",
    "source_url",
    "publisher",
    "license_name",
    "commercial_use",
    "ai_ml_training",
    "attribution_requirements",
    "share_alike_requirements",
    "restrictions",
    "verification_date",
    "provenance_notes",
    "approval_status",
)


@dataclass
class DatasetProvenance:
    """Provenance and licensing record for a single dataset source."""

    name: str
    source_url: str
    publisher: str
    license_name: str
    commercial_use: str
    ai_ml_training: str
    attribution_requirements: str
    share_alike_requirements: str
    restrictions: str
    verification_date: str
    provenance_notes: str
    approval_status: str = "pending_review"

    def validate(self, require_approved: bool = False) -> None:
        """Validate required fields, status enums, URL, date, and approval gate."""
        for field_name in REQUIRED_STRING_FIELDS:
            value = getattr(self, field_name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(
                    f"Dataset provenance field '{field_name}' must be a non-empty str."
                )

        parsed = urlparse(self.source_url)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            raise ValueError(
                f"Dataset '{self.name}' has invalid source_url: {self.source_url!r} "
                f"(expected http/https URL)."
            )

        try:
            date.fromisoformat(self.verification_date)
        except ValueError as exc:
            raise ValueError(
                f"Dataset '{self.name}' has invalid verification_date "
                f"{self.verification_date!r} (expected YYYY-MM-DD)."
            ) from exc

        if self.commercial_use not in VALID_PERMISSION_STATUSES:
            raise ValueError(
                f"Dataset '{self.name}' has invalid commercial_use={self.commercial_use!r}. "
                f"Must be one of {sorted(VALID_PERMISSION_STATUSES)}."
            )
        if self.ai_ml_training not in VALID_PERMISSION_STATUSES:
            raise ValueError(
                f"Dataset '{self.name}' has invalid ai_ml_training={self.ai_ml_training!r}. "
                f"Must be one of {sorted(VALID_PERMISSION_STATUSES)}."
            )
        if self.approval_status not in VALID_APPROVAL_STATUSES:
            raise ValueError(
                f"Dataset '{self.name}' has invalid approval_status={self.approval_status!r}. "
                f"Must be one of {sorted(VALID_APPROVAL_STATUSES)}."
            )

        if require_approved:
            if self.approval_status != "approved":
                raise ValueError(
                    f"Dataset '{self.name}' is not approved (status={self.approval_status!r})."
                )
            if self.ai_ml_training in ("unknown", "prohibited"):
                raise ValueError(
                    f"Dataset '{self.name}' cannot be approved with "
                    f"ai_ml_training={self.ai_ml_training!r}."
                )
            if self.commercial_use == "unknown":
                raise ValueError(
                    f"Dataset '{self.name}' cannot be approved with commercial_use='unknown'."
                )

    @classmethod
    def from_dict(cls, data: dict[str, Any], require_approved: bool = False) -> DatasetProvenance:
        """Build and validate a ``DatasetProvenance`` from a JSON dictionary."""
        if not isinstance(data, dict):
            raise ValueError(f"Expected dict for dataset entry, got {type(data).__name__}.")
        missing = [f for f in REQUIRED_STRING_FIELDS if f not in data]
        if missing:
            raise ValueError(f"Dataset entry is missing required fields: {missing}.")

        entry = cls(
            name=data["name"],
            source_url=data["source_url"],
            publisher=data["publisher"],
            license_name=data["license_name"],
            commercial_use=data["commercial_use"],
            ai_ml_training=data["ai_ml_training"],
            attribution_requirements=data["attribution_requirements"],
            share_alike_requirements=data["share_alike_requirements"],
            restrictions=data["restrictions"],
            verification_date=data["verification_date"],
            provenance_notes=data["provenance_notes"],
            approval_status=data["approval_status"],
        )
        entry.validate(require_approved=require_approved)
        return entry


@dataclass
class DatasetManifest:
    """Manifest grouping dataset provenance records by split category."""

    manifest_version: int = MANIFEST_VERSION
    project_name: str = "bhondu-ai"
    pretraining_text: list[DatasetProvenance] = field(default_factory=list)
    sft_conversations: list[DatasetProvenance] = field(default_factory=list)
    validation_data: list[DatasetProvenance] = field(default_factory=list)
    test_data: list[DatasetProvenance] = field(default_factory=list)

    def validate(self, require_approved: bool = False) -> None:
        if self.manifest_version != MANIFEST_VERSION:
            raise ValueError(
                f"Unsupported manifest_version: {self.manifest_version!r} "
                f"(expected {MANIFEST_VERSION})."
            )
        if not isinstance(self.project_name, str) or not self.project_name.strip():
            raise ValueError("project_name must be a non-empty string.")
        for category in MANIFEST_CATEGORIES:
            entries = getattr(self, category)
            for entry in entries:
                entry.validate(require_approved=require_approved)

    @classmethod
    def from_dict(cls, data: dict[str, Any], require_approved: bool = False) -> DatasetManifest:
        if not isinstance(data, dict):
            raise ValueError(f"Expected dict for manifest, got {type(data).__name__}.")
        if data.get("manifest_version") != MANIFEST_VERSION:
            raise ValueError(
                f"Unsupported manifest_version: {data.get('manifest_version')!r} "
                f"(expected {MANIFEST_VERSION})."
            )

        parsed_categories: dict[str, list[DatasetProvenance]] = {}
        for category in MANIFEST_CATEGORIES:
            raw_list = data.get(category)
            if not isinstance(raw_list, list):
                raise ValueError(f"Manifest category '{category}' must be a list.")
            parsed_categories[category] = [
                DatasetProvenance.from_dict(item, require_approved=require_approved)
                for item in raw_list
            ]

        manifest = cls(
            manifest_version=data["manifest_version"],
            project_name=data.get("project_name", "bhondu-ai"),
            **parsed_categories,
        )
        manifest.validate(require_approved=require_approved)
        return manifest


def load_dataset_manifest(
    path: str | Path,
    require_approved: bool = False,
) -> DatasetManifest:
    """Load and validate a JSON dataset manifest file."""
    target = Path(path)
    if not target.is_file():
        raise FileNotFoundError(f"Dataset manifest file not found: {target}")
    try:
        payload = json.loads(target.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Malformed JSON in manifest {target}: {exc}") from exc
    return DatasetManifest.from_dict(payload, require_approved=require_approved)


def verify_manifest_for_category(
    manifest_path: str | Path,
    category: str = "pretraining_text",
    dataset_name: str | None = None,
) -> list[DatasetProvenance]:
    """Verify that ``manifest_path`` contains approved provenance for ``category``.

    Rejects unknown categories, pending/unverified/prohibited entries, and empty
    categories. When ``dataset_name`` is given, ensures that exact dataset is
    present and approved under ``category`` (keeping pretraining and SFT separate).
    """
    if category not in MANIFEST_CATEGORIES:
        raise ValueError(
            f"Invalid manifest category {category!r}. Must be one of {MANIFEST_CATEGORIES}."
        )

    manifest = load_dataset_manifest(manifest_path, require_approved=True)
    entries: list[DatasetProvenance] = getattr(manifest, category)
    if not entries:
        raise ValueError(
            f"Manifest {manifest_path} has no approved entries in category '{category}'."
        )

    if dataset_name is not None:
        matched = [entry for entry in entries if entry.name == dataset_name]
        if not matched:
            raise ValueError(
                f"Dataset {dataset_name!r} was not found as approved under '{category}' "
                f"in {manifest_path}."
            )
        return matched

    return entries
