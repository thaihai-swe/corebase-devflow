# ADR-002 — File-backed state and evidence

**Status:** Adopted for local baseline.

**Decision:** Store state as `.specharness/project.json` with atomic replacement and POSIX advisory write locking. Use SHA-256 digests for registered source content.

**Benefits:** Simple, inspectable, low-dependency local use.

**Risks:** No authenticated origin, limited POSIX portability, long-lived writer coordination, partial-project source visibility, incomplete whole-repo attestation.

**Revisit:** If multi-user/remote workers or production assurance become required, define a stronger transactional store and attestation contract without silently changing current semantics.
