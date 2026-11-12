# Artifact and provenance design

**Authority:** metadata and record structure, with normative definitions in [`shared/artifact-contracts.md`](../../shared/artifact-contracts.md) and [`shared/traceability-rules.md`](../../shared/traceability-rules.md).

## Ownership

The project owns generated records. For a new feature with no established alternative, use `milestones/{milestone-id-and-name}/features/{feature-id-and-name}/feature.md`, `technical-design.md`, `test-specification.md`, `implementation-tasks.md`, `implementation-record.md`, and `verification-report.md`. Store immutable logs or stable CI evidence references under `milestones/{milestone-id-and-name}/features/{feature-id-and-name}/evidence/` when needed. Project `docs/` contains product- or architecture-level canonical records.

## Required record semantics

An existing implementation record may additionally carry a bounded implementation context with verified target paths, task/AC IDs, applicable standards, technology evidence, code examples, exclusions and exact validation commands. Optional inline continuity records can report completed/pending tasks, the source snapshot, and excerpt metrics with explicit measurement origin. Such records do not add a new mandatory PRP document. A work item carries a stable `work_id`, source references (prefer path and revision), relevant upstream IDs (`AC-*`, `TEST-*`, `TASK-*`), status, an accountable author/reviewer when known, current blockers, last review and next handoff. Reuse existing stable project IDs rather than generating a competing scheme. A planned test is NOT_RUN until a host/CI actually executes it; `REVIEWED` documentation is not authorized approval.

## Change rules

Do not overwrite project documents during installation. For engineering edits, inspect existing source, preserve unrelated content and record why each changed artifact is impacted. Keep old evidence as historical but label it stale when source changes; never silently convert stale evidence to PASS. An absent artifact is missing, not an empty placeholder that counts as done.

## Validation limits

`tools/validate_artifacts.py` performs optional structural checks on selected work IDs and references. It cannot prove the requirements are correct or the code passes tests. See [validation design](validation-design.md) and [artifact catalog](../reference/artifact-catalog.md).
