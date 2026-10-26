# Baseline contracts — proposed, testable

## Identity
- Product: `CoreBase SpecHarness`; public skill names `specharness-<verb>`.
- Project task ID: stable slug, e.g. `M04-S01`; each scope is `feature|step|milestone|release`.
- Artifact record fields: `id`, `path`, `kind`, `owner_skill`, `status`, `digest_sha256`, `depends_on`, `revision`, `reviewed_by`.
- Evidence record: `id`, `scope`, `target`, `check_id`, `status`, `command`, `exit_code`, `revision`, `timestamp`, `artifact_path`; only `PASS` with verifiable execution or controlled review satisfies a gate.

## ContextRequest
`task_id`, `skill`, `required_sources`, `optional_sources`, `budget_chars`, `source_digests`. All entries must resolve under project root and may be marked `trusted_configuration`, `authoritative_project`, `source_code`, or `untrusted_external`.

`ContextPack` returns `status` (`READY|CONTEXT_INCOMPLETE`), selected source records, budget usage, omitted optional sources, missing required sources and freshness digests. Budget overflow of required text fails rather than trims the required source.

## WorkflowGate
`scope`, `id`, `required_evidence`, `required_dependencies`, `required_approved_artifacts`, `result` (`PASS|BLOCKED|FAIL|STALE|NOT_RUN`). Scope gates are evaluated without inferred approval.

## ChangeImpact
Directed dependency edges record `dependent -> source`. A digest change marks all transitive dependents `STALE` (including approvals and tests), subject to explicit re-review. The reference CLI tracks digest freshness of selected documents; full graph integration is a future contract.

## Consistency / default policy
No automatic progression on a skill finishing its prose. Durable metadata should be versioned when evolving; unknown keys in controlled schemas are rejected or surfaced. Host integration may not convert missing test evidence to success. Preserve existing IDs and sources during migrations.
