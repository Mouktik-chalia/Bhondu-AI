# Portal architecture

The portal is a stdlib-only, local-bound service on `127.0.0.1`. It provides login, registration, contributor dashboard and submission routes; `PortalStore` provides salted scrypt password hashes, opaque in-memory sessions, role checks and CSRF tokens. Existing `first_party.py` and `operations.py` remain the source of truth for validation, review transitions, audit events and exports.

The filesystem is separated into incoming, approved, quarantined, contributor and report areas. No contributor-to-contributor data endpoint exists. Production deployment requires a separate security, privacy and legal review.
