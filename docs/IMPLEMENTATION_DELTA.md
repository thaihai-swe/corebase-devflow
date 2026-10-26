# Replacement candidate: implemented changes

This package is based on the previous local CoreBase SpecHarness engineering-harness candidate, **not** a byte-for-byte checkout of the GitHub repository. Repository owner explicitly authorized reuse, but the public GitHub source was inaccessible from the container.

## Improvements now implemented

- Atomic JSON file replacement with fsync, protected by a POSIX advisory writer lock covering read-modify-write operations.
- Non-shell local subprocess execution (`run-check`), timeout, capped output, process exit-status recording, source digests and evidence provenance.
- Caller-provided PASS evidence is **unverified** and cannot satisfy quality gates.
- Directed, cycle-rejecting traceability links (`link`). Transitive impact invalidation (`invalidate`) and explicit acknowledgement that clears old check evidence.
- Regression tests for tampered PASS, real pass/fail, stale source, cycle, impact, re-verification and checks not declared.

## Not yet implemented or assured

- Integration with upstream 28-command CLI and original installer; host adapters; full feature state machine; signed external CI provenance; isolation of test subprocesses; database-grade cross-platform concurrency; comprehensive source provenance for undeclared inputs; full project artifact graph; benchmark comparisons.
- This runner executes repository-provided commands. Use only in trusted workspaces or a sandbox. It is **not a security sandbox**.
- Source snapshots only bind explicitly registered task source files, not the whole git working tree.
- Changes to a prerequisite's evidence without a matching explicit traceability edge are not automatically transitive; register links.
