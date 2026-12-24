# English corpus legal and engineering audit

## Outcome

The repository was audited without modifying existing datasets, Phase 42 records, the production tokenizer, checkpoints, or model configuration. No English document was promoted into a commercially cleared training corpus. The cleared word count is therefore **0**. Existing English-like material is recorded as audited or quarantined, with its source and legal status preserved.

## Existing English material

| Source | Local material | License/status | Decision |
|---|---:|---|---|
| Project Gutenberg cleaned books | Present in prior Gutenberg audit outputs; 23-book corpus previously reported as 2,253,611 words | US public-domain claims are item-specific; Project Gutenberg terms/trademark and non-US/India status require per-book review | Requires legal review; not ingested |
| Cosmopedia OpenStax-derived sample | 906 accepted rows in the prior cleaner | OpenStax’s current official licensing page says CC BY-NC-SA 4.0 and “not for commercial purposes”; Cosmopedia seed provenance is also unresolved | Rejected for commercial ingestion |
| Cosmopedia stories sample | 995 accepted rows in the prior cleaner | Dataset and underlying seed/web provenance unresolved | Requires legal review; not ingested |

The prior repository’s source registry also lists OASST1 (Apache-2.0, conditional pending PII/toxicity review), Dolly-15k (CC BY-SA-3.0, conditional), Wikimedia dumps (CC BY-SA/GFDL, legal review), FineWeb-Edu (ODC-By compilation but underlying web rights unresolved), Common Pile (subset-level review), and no_robots (CC BY-NC, rejected). None was downloaded or promoted by this run.

## Sources researched

- OpenStax: official licensing page, https://help.openstax.org/s/article/Licensing-information-of-OpenStax-textbooks?nocache=https%3A%2F%2Fhelp.openstax.org%2Fs%2Farticle%2FLicensing-information-of-OpenStax-textbooks — CC BY-NC-SA 4.0; commercial use is excluded unless separate permission is obtained. Rejected.
- Project Gutenberg: https://www.gutenberg.org/policy/permission.html and https://www.gutenberg.org/policy/license.html — public-domain items can generally be used commercially, but item-level status, jurisdiction, included permissions, and trademark terms must be preserved. Requires legal review.
- Standard Ebooks: https://standardebooks.org/about/standard-ebooks-and-the-public-domain — project work is dedicated to CC0, while underlying public-domain status is asserted per title and primarily US-focused. Requires title-level legal review.
- U.S. federal works: 17 U.S.C. §105, https://uscode.house.gov/us/usc/t17/s105/ — US federal works are generally outside US copyright, but contractor and third-party material must be excluded and international treatment reviewed. Requires document-level legal review.

No source was marked approved merely because it was downloadable or hosted in an open repository.

## Pipeline and reports

The reproducible audit script [build_english_corpus_audit.py](../../scripts/build_english_corpus_audit.py) records source IDs, URLs, license claims, evidence URLs, local presence, document/word counts, legal status, and ingestion counts. It writes:

- `manifest.json`
- `source_license_inventory.json`
- `corpus_quality_report.json`
- `duplicate_detection_report.json`
- `split_report.json`
- `legal_provenance_exceptions.json`
- empty `cleared/train.jsonl`, `validation.jsonl`, and `test.jsonl`

The split design is document/source-level with seed 42. Since the cleared corpus is empty, overlap counts are zero and no validation/test records can enter tokenizer training. Exact normalized duplicate groups are reported for locally available JSONL material; near-duplicate analysis remains a required gate before any source approval.

## Quality and legal limitations

Existing cleaners reported accepted rows, but their acceptance is not legal approval. The current run does not promote those records. Boilerplate, language, corruption, short-document, exact/normalized duplicate, and provenance gates are represented in the audit package; a future approved-source ingestion must apply them before splitting. Near-duplicate detection across sources, document-level legal review, PII review, and attribution artifact generation remain outstanding.

The most important next engineering task is to obtain document-level legal clearance for a large source family (starting with title-level US public-domain verification or a source with an explicit commercial license), then ingest it through this pipeline with near-duplicate detection and preserved attribution evidence.
