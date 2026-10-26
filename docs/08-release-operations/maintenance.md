# Maintenance and operational runbook

- **Before work:** inspect current revision and backups, run tests, review `audit` and outstanding gate blockers.
- **When a required source changes:** update the authoritative document, refresh source registration as appropriate, invalidate dependent records and rerun impacted checks.
- **When adding a skill:** review the 16-skill taxonomy and ownership rules; avoid overlapping procedures; update registry and tests together.
- **When upgrading installer outputs:** use a dry-run, check manifest ownership, copy backup and verify host-specific activation.
- **When a check fails:** preserve the observed command/output and source revision; do not change `FAIL` to `PASS` manually.
- **When state is corrupted:** stop writers, restore backup, inspect hashes, rerun audit and affected tests before any acceptance.
- **When deploying:** use external CI/code-review gates; SpecHarness is currently advisory, not a deployment controller.
