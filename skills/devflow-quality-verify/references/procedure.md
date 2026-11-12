# devflow-quality-verify — engineering procedure

## Required context and entry

The user must explicitly invoke `devflow-quality-verify`. Read `references/contract.json`, resolve mandatory sources and conditional applicability, and record their authoritative paths and revisions. Read `.corebase-devflow/shared/context-selection.md` only where context rules are needed. A missing, stale or contradictory mandatory source is a **BLOCKER**, not permission to invent it. Preserve the existing project’s IDs, file ownership and accepted decisions.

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

## Decision rules and boundaries

- Do not grant release approval, claim unrun checks passed or modify implementation as part of verification.
- Record facts, proposals, executed checks and formal approval as separate states. Inspect the actual repository before making structural claims.
- Use bounded `corebase-devflow context` checks only when needed and available; they provide structural evidence, not semantic approval or permission to invoke another skill. If unavailable, mark the automated check NOT_RUN.
- If new evidence invalidates an accepted input, identify the upstream owner and impacted work IDs; do not quietly edit an authoritative artifact belonging to another skill.

## Output and handoff

Populate `templates/verification-report.md` at the contract’s `outputs[0].default_path` unless the project has an established canonical destination. Validate against `references/quality-checklist.md`, report gaps, and provide a compact handoff containing ID, exact source revisions, changed files, observed checks, blockers and suggested **manual** next skill.
