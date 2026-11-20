# devflow-quality-verify — engineering procedure

## Required context and entry

The user must explicitly invoke `devflow-quality-verify`. Read `references/contract.json`, resolve mandatory sources and conditional applicability, and record their authoritative paths and revisions. Apply relevant sections of `.corebase-devflow/shared/context-selection.md`; resolve partial retrieval and freshness blockers before completion claims. A missing, stale or contradictory mandatory source is a **BLOCKER**, not permission to invent it. Preserve the existing project’s IDs, file ownership and accepted decisions.

## Work method

1. Freeze selected work ID, target revision and dirty working-tree state. Identify verified implementation diff and governing AC/requirement scope.
2. Pass 1 — Specification correctness: ask whether the accepted requirements and ACs express the work objective, user intent and applicable constraints. Identify conflicts or unsupported assumptions for human resolution; map each applicable AC to planned tests, observed execution evidence and outcome.
3. Pass 2 — Engineering correctness: ask whether the implementation correctly satisfies those requirements and constraints. Evaluate observed changes against architecture boundaries, security, project conventions, compatibility, code quality and regression invariants.
4. Ask whether the evidence is relevant, current, reproducible and of sufficient test quality for each conclusion. Inspect exact commands, exit codes, CI/test logs, source revisions and evaluated environments. Check meaningful regression tests and applicable negative or boundary cases; inspect whether tests were weakened and whether expected results were independently derived from requirements or trusted behavior rather than copied from the implementation. Flag missing, stale or inadequate evidence separately. Tool or structural checks do not imply semantic correctness.
5. Classify each check as PASS, FAIL, BLOCKED, NOT_RUN, DEFERRED or WAIVED with recorded waiver authority. Missing waiver/approval is not a PASS.
6. Reconcile contradictions and risks across both passes; recommend release consideration, remediation or additional evidence without granting human approval.
7. Create distinct two-axis findings, coverage summary and honest reviewer handoff. Leave authorized approval NOT_APPROVED until actually recorded.

- The first question maps to specification correctness; the second maps to engineering correctness. The third evaluates the evidence supporting both axes, not a third axis. Record actual evidence and gaps in the existing findings and ledger; retain NOT_RUN for unexecuted checks. Existing reports remain valid and need no new file or schema migration.
- Treat `corebase-devflow assurance consistency --work-id WORK_ID` as structural evidence only. Independently review specification correctness and engineering correctness; retain NOT_RUN for unexecuted checks.

If project quality gates are configured, inspect their applicable results using `quality evaluate`; missing or stale required evidence blocks a supported PASS. Gate execution needs explicit host authorization and the existing task authorization receipt. Use read-only `impact analyze` when changed sources require dependency review. Findings do not authorize scope changes or another skill. See `.corebase-devflow/shared/quality-gates.md` and `.corebase-devflow/shared/change-impact-rules.md`.

## Documentation ownership and applicability

Check documentation changes against their canonical owners, source revisions and applicable requirements. Unfilled or unreviewed templates do not establish approval, implementation or acceptance. Report missing mandatory information without creating another requirement baseline or altering upstream documents.

## Decision rules and boundaries

- Do not grant release approval, claim unrun checks passed or modify implementation as part of verification.
- Keep facts, proposals, checks and approval distinct. Inspect the repository before structural claims.
- Use bounded `corebase-devflow context` checks when needed. They cannot grant semantic approval or invoke skills. Unavailable checks are NOT_RUN.
- If evidence invalidates an accepted input, report its owner and impacted work IDs. Do not edit another skill's authoritative artifact.

## Output and handoff

Populate `templates/verification-report.md` at the contract’s `outputs[0].default_path` unless the project has an established canonical destination. Validate against `references/quality-checklist.md`, report gaps, and provide a compact handoff containing ID, exact source revisions, changed files, observed checks, blockers and suggested **manual** next skill.

## Canonical task runtime

Read `.corebase-devflow/shared/task-workflow.md`. If YAML exists, retrieve only selected tasks and dependencies. Resolve implementation revision, inspect actual diff and current changed files, evaluate each AC and relevant tests independently, and open detailed logs only as required. `implemented` does not mean verified; `passed` does not grant release approval.

Write `verification-report.md` first, then record a separate evaluator receipt with exact report/evidence digests, evaluated revision, AC outcomes, findings and evaluator identity. Use `task verify --receipt FILE --authorization FILE --expected DIGEST`. The runtime rejects missing evidence, self-verification and revision mismatches, archives report snapshots before YAML updates, and preserves unrelated tasks. A failed report write must never be followed by a passed YAML update. If YAML update fails, retain the report as an uncommitted evaluation and retry after reconciliation; never claim verification succeeded.

Use `task refresh` under the authorized verification process to persist stale states when code, report, receipt or execution evidence changes. Read-only retrieval also exposes detected stale results. Relevant unrecorded code changes require explicit authorized rework; preserve prior failures and report snapshots. For valid small fixes without YAML, use the existing bounded source and evidence workflow with this report; do not force a task plan.
