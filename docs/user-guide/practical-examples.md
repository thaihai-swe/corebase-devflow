# Practical CoreBase DevFlow prompts

These are illustrations, not evidence of completed project work. Use existing project IDs where available. Invoke one skill at a time; each prompt below is a separate manual request, not a chain authorization.

## Standalone feature

**Specify:** “Use `devflow-engineering-specify` for FEAT-001 session timeout. Read existing code, tests, and applicable requirements. Create `artifacts/FEAT-001-session-timeout/requirements.md` with measurable ACs and edge cases. If no applicable project SRS exists, do not invent one or a milestone as a prerequisite. Do not create later-stage placeholders.”

**Design:** “Use `devflow-engineering-design` for FEAT-001. Use its requirements and applicable architecture/current code to create technical-design.md in its work folder.”

**Tests:** “Use `devflow-engineering-tests` for FEAT-001. Map ACs to positive, negative, boundary, and regression scenarios in test-specification.md. Planned tests remain NOT_RUN.”

**Tasks:** “Use `devflow-development-tasks` for FEAT-001. Create bounded tasks with AC/test links in implementation-tasks.json.”

**Implement:** “Use `devflow-development-implement` for authorized FEAT-001 tasks. Edit applicable code, run permitted checks, and update only task execution fields with actual commands, revisions, results, and blockers through the task runtime.”

**Verify:** “Use `devflow-quality-verify` for FEAT-001. Check each AC against current executed evidence and write verification-report.md. Separate missing/stale evidence from PASS and reviewer approval.”

Start from the adopter repository root after completing [installation](installation.md). Use the same work ID and current source snapshot throughout. The user invokes each stage separately. Open the next stage only after resolving its required inputs.

| Stage | Current inputs | Record and exit criteria |
|---|---|---|
| Specify | Task objective, observed behavior, and applicable project requirements | `requirements.md` defines measurable acceptance criteria, scope, and exclusions. Resolve material requirement conflicts before proceeding. |
| Design | Current acceptance criteria, applicable architecture, and relevant code | `technical-design.md` records decisions and affected interfaces. Resolve material design decisions before planning their implementation. |
| Tests | Acceptance criteria and applicable design and conventions | `test-specification.md` maps positive and negative cases to acceptance IDs. Record planned checks as `NOT_RUN`. |
| Tasks | Current test specification and applicable design | `implementation-tasks.json` links bounded tasks to acceptance and test IDs. Obtain explicit human plan approval (`task approve --actor --note`) before implementation. |
| Implement | Selected authorized task, applicable design, and planned tests | Code and test changes remain in the application tree. Record commands, outcomes, revisions, and evidence. Resolve failing or missing required checks before declaring completion. |
| Verify | Acceptance criteria, actual diff, current evidence, and applicable gates | `verification-report.md` records independently evaluated outcomes. Changed code or evidence requires a freshness check before relying on the result. |

Use the shortest safe route for the scope and risk. The [runtime reference](../reference/runtime-interface.md) has the inputs and results for handoff, context assembly, task, and verification commands.

### Variations on the session-timeout example

- **Quick fix.** If one boundary comparison expires sessions a second early and the existing acceptance decision and regression case still apply, explicitly reference those sources in the work requirements. Account for omitted planning stages, obtain a bounded implementation authorization, and verify the boundary test and relevant regressions.
- **Resumed work.** Start from the same work ID and inspect the saved handoff and current task evidence. If the timeout code or test evidence changed after verification, revisit the affected checks. Preserve earlier results as history. When no receipt exists, assemble from the current contract and sources.
- **Higher risk.** If the change also alters authorization boundaries or a public session contract, escalate to the high-risk route. Resolve the affected interface and threat assumptions, exercise the relevant negative and regression tests, and obtain independent review before claiming verification.

Under all three variations, milestones can reference the canonical work item, and release-readiness review can reference its current verification evidence.

## Standalone defect or enhancement

“Use `devflow-engineering-specify` for BUG-001 session expiry. Record the behavior delta, reproduction, and regression criteria in `artifacts/BUG-001-session-expiry/requirements.md`. Preserve existing project IDs and approved sources. Do not create a maintenance milestone.” Use `EN-001` for an independently identified enhancement or enabler when consistent with project conventions.

## Optional milestone and independent release

**Plan:** “Use `devflow-planning-milestone` for M1 core runtime. Create `artifacts/milestones/M1-core-runtime/milestone-plan.md` with references to FEAT-001 and BUG-001 canonical work paths and dependencies. Create scoped milestone requirements only if needed. Do not move work folders or generate their engineering placeholders.”

**Milestone assessment:** “Use `devflow-quality-release` for M1 milestone verification. Reconcile required work reports and cross-work integration evidence into milestone-verification.md. Do not infer release approval.”

**Release assessment:** “Use `devflow-quality-release` for R1 first release. Assess selected work and integration evidence in `artifacts/releases/R1-first-release/release-readiness.md`. Do not require a milestone or claim authorized release approval.”

## Handoff sample

`Work ID: FEAT-001; milestone: none; source revision: UNKNOWN; produced: artifacts/FEAT-001-session-timeout/test-specification.md; evidence: NOT_RUN; blockers: recorded; suggested next manually invoked skill: devflow-development-tasks.`

## Scenario-first prompt index (all 16 skills)

Choose the scenario in [skill selection](skill-selection.md#choose-your-development-scenario) before invoking a skill. These prompts are *individual* user actions, **never a batch command or authorization to proceed automatically**. Replace example IDs and objectives with real project information; confirm approvals and exact paths using the selected skill contract. For a full feature's six stages, use the prompts above.

### Greenfield foundation

**1 — Initialize — `devflow-product-init`:** “Use `devflow-product-init` to establish the project foundation for a new service. Inspect the target repository first; preserve any existing project records and identify gaps. Do not initialize unrelated work items.”

**2 — Discover — `devflow-product-discover`:** “Use `devflow-product-discover` to document the service's known users, problems, existing constraints and unresolved discovery questions. Distinguish sources from assumptions. Do not claim unperformed interviews.”

**3 — Define — `devflow-product-define`:** “Use `devflow-product-define` to define the product scope, boundaries and measurable goals using approved discovery evidence. Report open questions and missing authority; do not invent approvals.”

**4 — Architecture — `devflow-architecture-design`:** “Use `devflow-architecture-design` to document the approved system boundaries, components, interfaces, key risks and constraints. Reuse existing design when authoritative; identify decisions that require review.”

### Optional delivery planning

**5 — Roadmap — `devflow-planning-roadmap`:** “Use `devflow-planning-roadmap` to propose a high-level delivery roadmap from the existing product scope and dependencies. Do not invent owners, dates, or commitments. A roadmap is optional and does not authorize delivery.”

**6 — Milestone — `devflow-planning-milestone`:** “Use `devflow-planning-milestone` for M1. Reference canonical standalone work item paths, scope, dependencies and acceptance evidence. Do not move work folders, generate placeholder stage artifacts, or treat the plan as approval.”

### Standalone feature or behavior change

**7–12 — Specify / design / tests / tasks / implement / verify:** Use the six separate **Standalone feature** prompts at the top of this guide. Reuse valid existing inputs and choose only the justified stages. Implement only explicitly authorized tasks and independently verify actual evidence.

### Small understood bug

**Regression first — `devflow-engineering-tests`:** “Use `devflow-engineering-tests` for BUG-001. Inspect the existing failure and approved expected behavior; document reproduction and a regression scenario, marking unexecuted tests NOT_RUN. Stop and report missing expected behavior or unknown scope instead of guessing.”

**Correct — `devflow-development-implement`:** “Use `devflow-development-implement` for the authorized, bounded BUG-001 correction. Run applicable regression and surrounding checks. Record what actually executed, failures and source revision.”

**Check — `devflow-quality-verify`:** “Use `devflow-quality-verify` for BUG-001. Evaluate the current bug reproduction, code diff, regression results and relevant risk checks; report missing/stale evidence separately from PASS.”

If the cause, expected behavior or impacts are uncertain, manually invoke investigation (`devflow-system-knowledge` or `devflow-product-discover`) and/or `devflow-engineering-specify` and `devflow-engineering-design` before applying the fix. A quick-fix mode is not a security or approval waiver.

### Cross-cutting architectural decision

**13 — Decision — `devflow-architecture-decision`:** “Use `devflow-architecture-decision` for the proposed session-store change. Compare options and constraints against current architecture. Record rationale, impact, open authority and reviewer status; do not implement code or infer decision approval.”

If the approved decision changes the baseline, explicitly invoke `devflow-architecture-design` separately and then the relevant work-item engineering stages.

### Existing system exploration or work resumption

**14 — Knowledge — `devflow-system-knowledge`:** “Use `devflow-system-knowledge` to inspect the current authentication subsystem and capture reusable verified findings, relevant file paths, source revision and unknowns. Do not infer behavior unsupported by source evidence.”

**Resume:** “Use `devflow-engineering-design` for the existing FEAT-001 work item. First reconcile its canonical sources, current revision, prior handoff, blockers and stale evidence. Update only the affected design. Do not invoke downstream stages.” Choose the *actual earliest impacted* skill, which may not be design.

### Milestone and release evidence

**15 — Release / milestone assessment — `devflow-quality-release`:** “Use `devflow-quality-release` for R1. Review current work-item verification, cross-work integration and relevant operational evidence; write the readiness assessment, identify missing evidence and open approvals. Do not claim deployment or release authorization.”

For milestone closure, choose the corresponding milestone ID and output; do not conflate milestone assessment with a production release decision.

### Maintain DevFlow itself

**16 — Maintenance — `devflow-system-maintain`:** “Use `devflow-system-maintain` to diagnose a documented DevFlow installation or skill-compatibility issue in this repository. Preserve project-owned files, record diagnostics, and require maintainer approval before modifications. Do not claim tests or repairs that were not performed.”

## Every prompt must end with a portable handoff

The invoked skill should state: work ID, exact created/changed paths, sources and known revisions, output state, real test/evidence state (`PASS`, `FAIL`, `NOT_RUN`, etc.), blockers, affected evidence requiring recheck, and **one suggested next manual skill**. See [normative handoff requirements](../../shared/workflow-and-handoffs.md). If required inputs are missing, report `BLOCKED` or `PARTIAL`; never fill gaps with fictional requirements, tests, decisions, dates or approvals.

## Three worked end-to-end transcripts

Each step below is a separate manual invocation; CLI commands run from the adopter project root using `./.corebase-devflow/bin/corebase-devflow`.

### 1. Quick Bug Fix (`BUG-014` — off-by-one token expiry)

1. **Initialize & route:**
   ```bash
   corebase-devflow workflow route --profile quick
   corebase-devflow workflow init-work --type BUG --slug token-expiry-boundary
   ```
2. **Manual invoke `devflow-engineering-specify`:** Writes `artifacts/BUG-014-token-expiry-boundary/requirements.md` with `AC-001` (token expires strictly at `now >= exp`). Records explicit stage omissions for design and multi-task ledger:
   ```bash
   corebase-devflow workflow set-omission --work-id BUG-014 --stage technical-design.md --reason "Single comparison operator fix; no interface change" --source-ref src/auth/tokens.py
   corebase-devflow workflow set-omission --work-id BUG-014 --stage implementation-tasks.json --reason "Bounded single-file defect fix" --source-ref src/auth/tokens.py
   corebase-devflow check --work-id BUG-014
   ```
3. **Manual invoke `devflow-development-implement`:** Reproduces failing boundary test first, fixes `>` to `>=` in `src/auth/tokens.py`, captures unit test log under `artifacts/BUG-014-token-expiry-boundary/evidence/pytest.log`.
4. **Manual invoke `devflow-quality-verify`:** Runs `context assemble --work-id BUG-014 --skill devflow-quality-verify --format slim` (auto-binds diff & evidence), writes `verification-report.md` with Axis 1 & Axis 2 findings, runs `corebase-devflow check --work-id BUG-014` (`exit 0`). Human reviews and merges.

### 2. Standard Brownfield Feature (`FEAT-021` — CSV export with SRS delta)

1. **Initialize & specify (`devflow-engineering-specify`):**
   ```bash
   corebase-devflow workflow init-work --type FEAT --slug csv-export
   corebase-devflow workflow set-delta --work-id FEAT-021 --delta-file /tmp/req-delta.json
   corebase-devflow workflow delta-preview --work-id FEAT-021
   corebase-devflow context handoff --create --validate --work-id FEAT-021 --skill devflow-engineering-specify
   ```
2. **Design (`devflow-engineering-design`):** Runs `context assemble --work-id FEAT-021 --skill devflow-engineering-design --format slim` and `context get --file src/reports/exporter.py --symbol export_rows --with-imports --format slim`. Writes `technical-design.md` (`promote_to_adr: false`).
3. **Tests (`devflow-engineering-tests`):** Maps `AC-001..AC-003` to `TEST-001..TEST-004` (`NOT_RUN`) in `test-specification.md`.
4. **Tasks (`devflow-development-tasks`) & Human Approval:** Writes `implementation-tasks.json` (`T001`, `T002`), validates with `task validate --work-id FEAT-021`. Reviewer approves:
   ```bash
   corebase-devflow task approve --work-id FEAT-021 --actor "Alex Chen" --note "Scope and tests reviewed" --pr-url https://github.com/org/repo/pull/42 --expected sha256:...
   ```
5. **Implement (`devflow-development-implement`):** Runs `task start`, edits `src/reports/exporter.py`, captures real tests via `task check --work-id FEAT-021 --task-id T001 --expected sha256:... --authorization auth.json --run -- python3 -m unittest tests/test_export.py`, then `task finish --revision <git-sha>`.
6. **Verify (`devflow-quality-verify`):** Writes `verification-report.md` first, persists independent verification via `task verify --work-id FEAT-021 --task-id T001 --from-report artifacts/FEAT-021-csv-export/verification-report.md --evaluator "Sam Patel" --expected sha256:... --authorization auth.json`, checks `workflow close-check --work-id FEAT-021`.

### 3. High-Risk Security Change (`FEAT-030` — RBAC scope enforcement)

1. **Route with explicit risk escalation:**
   ```bash
   corebase-devflow workflow route --profile standard --risk security --risk public-interface
   ```
   Escalates automatically to `high-risk`, requiring `devflow-architecture-decision` and `devflow-quality-release`.
2. **Specify & Design:** `devflow-engineering-specify` defines negative privilege-escalation ACs (`AC-001..AC-004`). `devflow-engineering-design` sets `promote_to_adr: true` because a trust boundary changes, recommending `devflow-architecture-decision` before tests.
3. **ADR (`devflow-architecture-decision`):** Writes `docs/architecture/decisions/FEAT-030.md` comparing RBAC enforcement options; awaits explicit human sign-off.
4. **Tests, Tasks, Implement & Verify:** Adds negative authorization tests (`TEST-003`, `TEST-004`), runs `quality evaluate`, executes `impact analyze --work-id FEAT-030 --base-revision main`, and produces independent `verification-report.md`.
5. **Release Readiness (`devflow-quality-release`):** Produces advisory `artifacts/releases/R2-rbac/release-readiness.md` with rollback steps and explicit `NOT_APPROVED` until human security sign-off.

## Brownfield feature with a changed requirement

Suppose `docs/requirements/software-requirements.md` defines a multi-line `REQ-001` block and a new work item updates it. Keep the SRS unchanged while specifying the work: record an ID-anchored `devflow-requirement-delta-json` block with `corebase-devflow workflow set-delta`, preview the unified diff with `corebase-devflow workflow delta-preview --work-id FEAT-001`, complete verification, and then have the authorized maintainer reconcile the canonical SRS via `devflow-product-define`. Use `corebase-devflow check --work-id FEAT-001` for unified validation and `context handoff --create --validate` + `context assemble --format slim` across stages.
