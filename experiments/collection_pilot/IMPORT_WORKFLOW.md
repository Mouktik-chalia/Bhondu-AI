# Import workflow

1. Register the contributor using the existing `PortalStore`/contributor registry. Never create placeholder identities.
2. Store the signed or otherwise counsel-approved consent reference and agreement version; a checkbox is not legal sufficiency.
3. Place manually authored JSONL in `data/first_party_corpus/incoming/` or submit through the local portal bound to `127.0.0.1`.
4. Run `scripts/import_first_party_records.py`. Inspect the deterministic counts and quarantine output.
5. Run dataset-v2 quality preparation. Resolve duplicates, PII and third-party flags manually; do not silently clear them.
6. A registered reviewer applies the checklist and existing review operations. Rights questions remain `RIGHTS_REVIEW_REQUIRED`.
7. Export only with existing rights-gated operations. Verify that withdrawn, expired, unresolved and unapproved records are absent.
8. Archive the audit log, provenance and review history with the export manifest.

No record is training-eligible merely because it passed schema validation.
