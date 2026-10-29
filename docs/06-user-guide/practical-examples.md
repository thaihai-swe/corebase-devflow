# Practical prompts and example handoffs

These examples illustrate intended skill use. They are **not** reports of executed external projects. Replace work IDs with existing project identifiers when available.

## Known feature — sample prompts

**Specify:** “Use `devflow-engineering-specify` for FEAT-001. Read our current API contract and tests. Define observable acceptance criteria, error cases, source references and unknown decisions. Do not write code.”

**Design:** “Use `devflow-engineering-design` for FEAT-001. Consume the approved spec, preserve current interfaces, describe affected components, alternatives, security boundaries and implementation risks.”

**Plan scenarios:** “Use `devflow-engineering-tests` for FEAT-001. Map every AC to at least one positive or negative scenario, including regressions. Mark execution NOT_RUN.”

**Tasks:** “Use `devflow-development-tasks` for FEAT-001. Define small ordered tasks with dependency links and acceptance evidence.”

**Implement:** “Use `devflow-development-implement` for authorized FEAT-001 tasks. Use selected TASK/AC IDs, governing design and applicable indexed conventions; inspect 1–3 verified code patterns when available, preserve excluded paths, run approved checks, and record exact command/exit code/revision. Never invent results.”

**Verify:** “Use `devflow-quality-verify` for FEAT-001. Compare AC/test links to actual output and identify FAIL/BLOCKED/NOT_RUN or stale evidence. Recommend disposition; do not claim human approval.”

## Existing codebase — sample prompt

“Use `devflow-product-discover` to inventory the current service interface and test coverage before changing it. Report behavior with file paths/revisions and separate observed facts from proposed behavior. Then recommend the shortest safe delivery path.”

## Milestone project — illustrative scenario

For Universal Agent Harness M4-S01, first verify the current blueprint, milestone prerequisites and existing step identifiers. Do not assume prior milestones passed. Use `devflow-planning-milestone` only for missing milestone planning, then the feature cycle above. All project-specific examples are **illustrations**, not verified delivery claims.

For resumed work, report completed/pending TASK IDs, original source snapshot, dirty/unknown changes, blockers and one next bounded action. Do not invoke the next skill without a new explicit user request. Context excerpt size must never be represented as measured model tokens.

## Handoff record

`Work ID: FEAT-001; source revision: <git sha or UNKNOWN>; consumed: AC-1, AC-2; produced: artifacts/FEAT-001/test-specification.md; evidence: NOT_RUN; blockers: none or listed; next: devflow-development-tasks.`

For other routing choices see [skill selection](skill-selection.md) and [workflow overview](../05-workflows/workflow-overview.md).
