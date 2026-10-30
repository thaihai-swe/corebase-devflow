# devflow-quality-verify — engineering procedure

## Required context and entry

The user must explicitly invoke `devflow-quality-verify`. Read `references/contract.json`, resolve mandatory sources and conditional applicability, and record their authoritative paths and revisions. Read `.corebase-devflow/shared/context-selection.md` only where context rules are needed. A missing, stale or contradictory mandatory source is a **BLOCKER**, not permission to invent it. Preserve the existing project’s IDs, file ownership and accepted decisions.

## Work method

1. Freeze selected work ID, target revision and dirty working-tree state. Identify verified implementation diff and governing AC/requirement scope.
2. Pass 1 — Specification correctness: map each applicable AC to planned tests, observed execution evidence and outcome; flag missing/stale evidence separately.
3. Pass 2 — Engineering correctness: evaluate architecture boundaries, security, project conventions, compatibility, code quality and regression invariants against observed changes.
4. Inspect exact commands, exit codes, CI/test logs and evaluated environments; tool or structural checks do not imply semantic correctness.
5. Classify each check as PASS, FAIL, BLOCKED, NOT_RUN, DEFERRED or WAIVED with recorded waiver authority. Missing waiver/approval is not a PASS.
6. Reconcile contradictions and risks across both passes; recommend release consideration, remediation or additional evidence without granting human approval.
7. Create distinct two-axis findings, coverage summary and honest reviewer handoff. Leave authorized approval NOT_APPROVED until actually recorded.

- Treat `corebase-devflow assurance consistency --work-id WORK_ID` as structural evidence only. Independently review specification correctness and engineering correctness; retain NOT_RUN for unexecuted checks.

## Decision rules and boundaries

- Do not grant release approval, claim unrun checks passed or modify implementation as part of verification.
- Record facts, proposals, executed checks and formal approval as separate states. Inspect the actual repository before making structural claims.
- Use bounded `corebase-devflow context` checks only when needed and available; they provide structural evidence, not semantic approval or permission to invoke another skill. If unavailable, mark the automated check NOT_RUN.
- If new evidence invalidates an accepted input, identify the upstream owner and impacted work IDs; do not quietly edit an authoritative artifact belonging to another skill.

## Output and handoff

Populate `templates/verification-report.md` at the contract’s `outputs[0].default_path` unless the project has an established canonical destination. Validate against `references/quality-checklist.md`, report gaps, and provide a compact handoff containing ID, exact source revisions, changed files, observed checks, blockers and suggested **manual** next skill.
