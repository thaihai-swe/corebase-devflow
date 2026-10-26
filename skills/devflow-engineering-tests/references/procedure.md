# Acceptance tests — focused procedure

## Required context
1. Resolve the selected scope and upstream authoritative artifacts.
2. Identify exact IDs, source paths, revisions and decision status.
3. Load only task-relevant sources; report missing mandatory sources rather than truncating them.

## Work method
For this skill, derive runnable positive, negative, boundary, concurrent, security, recovery, and regression scenarios with expected outcomes.

## Boundaries
- Do not label a written test as executed evidence.
- Preserve stable identifiers and explicit source lineage.
- State unknowns rather than inventing approvals or execution evidence.

## Review gate
The output is reviewable, all relevant IDs are linked, unsupported claims are marked, and every required downstream handoff identifies its inputs.

### Scenario generation procedure
1. Parse referenced requirement and acceptance-criteria IDs, check revisions.
2. For each AC identify setup, action, measurable expected result, required fixtures and environment.
3. Add risks-based negative/boundary/recovery/security/integration/regression scenarios.
4. Assign stable TEST IDs and an AC coverage table; flag missing or untestable acceptance criteria.
5. Write canonical `artifacts/{id}/test-specification.md` using `templates/test-specification.md`.
6. Keep execution status NOT_RUN until a test command is actually executed; link real evidence to the verification report.
