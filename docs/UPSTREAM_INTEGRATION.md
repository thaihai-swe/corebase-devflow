# Upstream reconciliation

Owner authorization to reuse source was provided. The GitHub repository publicly documents the `kit/` payload, original 11 skills, embedded 28-command CLI, route-based context compiler, session deltas, installer and lifecycle. None of that source was copied in this candidate because no complete checkout was accessible in the build runtime. Do not replace those production components without a checkout-level diff and regression tests.

### Migration order
1. Obtain full GitHub repository ZIP/checkout, record commit SHA and inventory skill contracts, CLI commands, tests and installer ownership.
2. Preserve and benchmark original context compiler and session-delta logic; merge best mechanisms, no competing engine.
3. Migrate 16 skills with aliases for old entry points; retain skill metadata and host discovery behavior.
4. Integrate verified evidence provenance with original `verify` and `gate-check`; remove any route that treats deferred or claimed PASS as accepted.
5. Adopt graph/invalidation semantics after mapping existing artifact IDs and ownership.
6. Run original test suite, migration tests and end-to-end host tests before switching adopter installation.
