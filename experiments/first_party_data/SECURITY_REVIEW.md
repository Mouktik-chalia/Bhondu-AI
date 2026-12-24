# Security review and limitations

Implemented controls include salted scrypt password hashing, opaque sessions, role checks, CSRF token storage, explicit local binding, append-only audit integration and reuse of rights-gated deterministic exports. No personal information is returned to contributors by the service.

Limitations: the current surface is intentionally a local foundation and exposes only a health endpoint; it has no production TLS, external identity provider, persistent session store, mature rate limiter, browser UI, password reset, security headers or independent penetration test. Do not bind it to a non-loopback address or deploy publicly. Qualified security and Indian legal review are required before real contributor intake.
