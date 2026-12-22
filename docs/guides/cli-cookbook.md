# CLI Cookbook & Practical Examples

Use these worked examples alongside the [CLI reference](../reference/cli-and-api.md) for flags and exit codes.

All local utilities run on **plain Python 3.9+ standard library** (zero third-party installs) through the project-local launcher:

- **POSIX (macOS/Linux):** `./.corebase-devflow/bin/corebase-devflow`
- **Windows:** `.\.corebase-devflow\bin\corebase-devflow.cmd`
- **Optional shell shortcut:** `export PATH="$(pwd)/.corebase-devflow/bin:$PATH"`

Commands with slim output use it by default. Automation requiring full records must use `--format json` on those commands. Exit codes: `0` = OK / structurally checked, `1` = error (`DF_ERR_*` + `remediation`), `2` = CLI usage error, `3` = review required / partial / blocked / stale.

### 1. Diagnostics & lifecycle (`doctor`, `lifecycle`)

```bash
corebase-devflow doctor
corebase-devflow doctor --fix-safe
corebase-devflow lifecycle --file docs/product/product-definition.md
```

- `doctor` verifies `.corebase-devflow/manifest.json` SHA-256 hashes, `.corebase-devflow/VERSION`, and starter statuses.
- `doctor --fix-safe` restores a missing `.corebase-devflow/.gitignore` and removes corrupt disposable JSON files under `.corebase-devflow/cache/`.

### 2. Workflow helpers (`workflow`)

```bash
corebase-devflow workflow inventory
corebase-devflow workflow status --human
corebase-devflow workflow route --intent feature --risk security --human
corebase-devflow workflow init-work --type FEAT --slug session-timeout
corebase-devflow workflow set-omission --work-id FEAT-001 --stage technical-design.md --reason "Localized fix" --source-ref src/session.py
corebase-devflow workflow set-delta --work-id FEAT-001 --delta-file /tmp/srs-delta.json
corebase-devflow workflow delta-preview --work-id FEAT-001 --human
corebase-devflow workflow resume --work-id FEAT-001 --format slim
corebase-devflow workflow next --work-id FEAT-001 --human
corebase-devflow workflow close-check --work-id FEAT-001 --human
corebase-devflow workflow archive-check --work-id FEAT-001 --human
```

### 3. Bounded context retrieval (`context`)

`context` provides exactly four verbs: `get`, `assemble`, `handoff`, and `metrics`. Get, assemble and handoff create/resume use slim output automatically.

```bash
# Outlines, headings, symbols with local imports, multi-file sections, policies, git diffs
corebase-devflow context get --file src/session.py --outline --format slim
corebase-devflow context get --file src/session.py --symbol validate_token --with-imports --format slim
corebase-devflow context get --section artifacts/work/FEAT-001-session-timeout/requirements.md#Behavioral\ specification --format slim
corebase-devflow context get --policy core-protocol.md --heading "3. Progressive context & stop rule" --format slim
corebase-devflow context get --git-diff HEAD --format slim

# Task & evidence projections
corebase-devflow context get --work-id FEAT-001 --task-id T001 --format slim
corebase-devflow context get --work-id FEAT-001 --task-id T001 --evidence --failed-only --format slim

# Priority-ordered contract assembly
corebase-devflow context assemble --work-id FEAT-001 --skill devflow-engineering-design --format slim

# Handoff creation, validation, fresh-session prompt, embedding, and resume check
corebase-devflow context handoff --create --validate --work-id FEAT-001 --skill devflow-engineering-specify
corebase-devflow workflow resume --work-id FEAT-001 --prompt
corebase-devflow context handoff --resume --record .corebase-devflow/cache/handoffs/FEAT-001/devflow-engineering-specify.json
corebase-devflow context handoff --embed artifacts/work/FEAT-001-session-timeout/requirements.md --work-id FEAT-001 --record /tmp/context.json

# Excerpt & host telemetry metrics
corebase-devflow context metrics --selection /tmp/selection.json
```

### 4. Canonical task lifecycle (`task`)

Structured work uses `artifacts/work/{work-id-and-name}/implementation-tasks.json`. Every mutating command requires `--expected DIGEST` returned by `show`, `list`, or `validate`.

```bash
corebase-devflow task validate --work-id FEAT-001
corebase-devflow task list --work-id FEAT-001 --human
corebase-devflow task next --work-id FEAT-001 --human
corebase-devflow task graph --work-id FEAT-001 --format ascii
corebase-devflow task show T001 --work-id FEAT-001 --with-deps --human

# Human plan approval & auditable authorization receipt
corebase-devflow task approve --work-id FEAT-001 --actor "Jane Doe" --note "Reviewed scope and tests" --expected DIGEST
corebase-devflow task authorize --work-id FEAT-001 --skill devflow-development-implement --task-id T001 --actor "Jane Doe" --note "Authorized T001"

# Authorized implementation execution
corebase-devflow task start T001 --work-id FEAT-001 --expected DIGEST --authorization artifacts/work/FEAT-001-session-timeout/evidence/impl-auth.json
corebase-devflow task check T001 --work-id FEAT-001 --expected DIGEST --authorization artifacts/work/FEAT-001-session-timeout/evidence/impl-auth.json --run -- python3 -m unittest
corebase-devflow task progress T001 --work-id FEAT-001 --changed-file src/session.py --expected DIGEST --authorization artifacts/work/FEAT-001-session-timeout/evidence/impl-auth.json
corebase-devflow task finish T001 --work-id FEAT-001 --revision REV --expected DIGEST --authorization artifacts/work/FEAT-001-session-timeout/evidence/impl-auth.json
corebase-devflow task block T001 --work-id FEAT-001 --reason "Blocked on upstream schema decision" --expected DIGEST --authorization artifacts/work/FEAT-001-session-timeout/evidence/impl-auth.json

# Independent verification (write verification-report.md first)
corebase-devflow task verify T001 --work-id FEAT-001 --from-report --result passed --evidence evidence/RUN-001.log --expected DIGEST --authorization artifacts/work/FEAT-001-session-timeout/evidence/verify-auth.json
corebase-devflow task refresh --work-id FEAT-001 --expected DIGEST --authorization artifacts/work/FEAT-001-session-timeout/evidence/verify-auth.json
```

### 5. Unified check, impact, quality gates

```bash
corebase-devflow check --work-id FEAT-001 --human
corebase-devflow check --work-id FEAT-001 --strict --impact --delta
corebase-devflow impact analyze --work-id FEAT-001 --changed-file src/session.py --base-revision HEAD
corebase-devflow quality init --stack python
corebase-devflow quality validate
corebase-devflow quality evaluate --work-id FEAT-001 --task-id T001
```

#### Review work in an offline HTML report

Use an existing work ID and a new output filename. Add `--focus AC-001` to follow a single criterion and its links.

```bash
corebase-devflow trace view --work-id FEAT-001 --html FEAT-001.html
```

Open the HTML in a browser. See the [five report views and payment retry example](../specs/engineering-traceability.md).

### 6. Maintainer commands (source kit only)

See [maintainer checks](../specs/README.md#verify-changes) for offline diagnostics and benchmarks. Use the [pilot guide](live-pilot-evaluation.md) for externally observed runs.

---

## Practical CoreBase DevFlow prompts

These are illustrations, not evidence of completed project work. Use existing project IDs where available. Invoke one skill at a time; each prompt below is a separate manual request, not a chain authorization.

### Standalone feature

**Specify:** “Use `devflow-engineering-specify` for FEAT-001 session timeout. Read existing code, tests, and applicable requirements. Create `artifacts/work/FEAT-001-session-timeout/requirements.md` with measurable ACs and edge cases. If no applicable project SRS exists, do not invent one or a milestone as a prerequisite. Do not create later-stage placeholders.”

**Design:** “Use `devflow-engineering-design` for FEAT-001. Use its requirements and applicable architecture/current code to create technical-design.md in its work folder.”

**Tests:** “Use `devflow-engineering-tests` for FEAT-001. Map ACs to positive, negative, boundary, and regression scenarios in test-specification.md. Planned tests remain NOT_RUN.”

**Tasks:** “Use `devflow-development-tasks` for FEAT-001. Create bounded tasks with AC/test links in implementation-tasks.json.”

**Implement:** “Use `devflow-development-implement` for authorized FEAT-001 tasks. Edit applicable code, run permitted checks, and update only task execution fields with actual commands, revisions, results, and blockers through the task runtime.”

**Verify:** “Use `devflow-quality-verify` for FEAT-001. Check each AC against current executed evidence and write verification-report.md. Separate missing/stale evidence from PASS and reviewer approval.”

Start from the adopter repository root after completing [installation](installation-and-setup.md). Use the same work ID and current source snapshot throughout. The user invokes each stage separately. Open the next stage only after resolving its required inputs.

| Stage | Current inputs | Record and exit criteria |
|---|---|---|
| Specify | Task objective, observed behavior, and applicable project requirements | `requirements.md` defines measurable acceptance criteria, scope, and exclusions. Resolve material requirement conflicts before proceeding. |
| Design | Current acceptance criteria, applicable architecture, and relevant code | `technical-design.md` records decisions and affected interfaces. Resolve material design decisions before planning their implementation. |
| Tests | Acceptance criteria and applicable design and conventions | `test-specification.md` maps positive and negative cases to acceptance IDs. Record planned checks as `NOT_RUN`. |
| Tasks | Current test specification and applicable design | `implementation-tasks.json` links bounded tasks to acceptance and test IDs. Obtain explicit human plan approval (`task approve --actor --note`) before implementation. |
| Implement | Selected authorized task, applicable design, and planned tests | Code and test changes remain in the application tree. Record commands, outcomes, revisions, and evidence. Resolve failing or missing required checks before declaring completion. |
| Verify | Acceptance criteria, actual diff, current evidence, and applicable gates | `verification-report.md` records independently evaluated outcomes. Changed code or evidence requires a freshness check before relying on the result. |

Use the shortest safe route for the scope and risk. The [runtime reference](../reference/cli-and-api.md) has the inputs and results for handoff, context assembly, task, and verification commands.

#### Variations on the session-timeout example

- **Quick fix.** If one boundary comparison expires sessions a second early and the existing acceptance decision and regression case still apply, explicitly reference those sources in the work requirements. Account for omitted planning stages, obtain a bounded implementation authorization, and verify the boundary test and relevant regressions.
- **Resumed work.** Start from the same work ID and inspect the saved handoff and current task evidence. If the timeout code or test evidence changed after verification, revisit the affected checks. Preserve earlier results as history. When no receipt exists, assemble from the current contract and sources.
- **Higher risk.** If the change also alters authorization boundaries or a public session contract, declare the additional risks. Resolve the affected interface and threat assumptions, exercise the relevant negative and regression tests, and obtain independent review before claiming verification.

Under all three variations, milestones can reference the canonical work item, and release-readiness review can reference its current verification evidence.

### Standalone defect or enhancement

“Use `devflow-engineering-specify` for BUG-001 session expiry. Record the behavior delta, reproduction, and regression criteria in `artifacts/work/BUG-001-session-expiry/requirements.md`. Preserve existing project IDs and approved sources. Do not create a maintenance milestone.” Use `EN-001` for an independently identified enhancement or enabler when consistent with project conventions.

### Optional milestone and independent release

**Plan:** “Use `devflow-planning-milestone` for M1 core runtime. Create `artifacts/milestones/M1-core-runtime/milestone-plan.md` with references to FEAT-001 and BUG-001 canonical work paths and dependencies. Create scoped milestone requirements only if needed. Do not move work folders or generate their engineering placeholders.”

**Milestone assessment:** “Use `devflow-quality-release` for M1 milestone verification. Reconcile required work reports and cross-work integration evidence into milestone-verification.md. Do not infer release approval.”

**Release assessment:** “Use `devflow-quality-release` for R1 first release. Assess selected work and integration evidence in `artifacts/releases/R1-first-release/release-readiness.md`. Do not require a milestone or claim authorized release approval.”

### Handoff sample

`Work ID: FEAT-001; milestone: none; source revision: UNKNOWN; produced: artifacts/work/FEAT-001-session-timeout/test-specification.md; evidence: NOT_RUN; blockers: recorded; decision needed: resolve blockers.`

### Scenario-first prompt index (all 16 skills)

Choose the scenario in [skill selection](workflows.md) before invoking a skill. These prompts are *individual* user actions, **never a batch command or authorization to proceed automatically**. Replace example IDs and objectives with real project information; confirm approvals and exact paths using the selected skill contract. For a full feature's six stages, use the prompts above.

#### Greenfield foundation

**1 — Discover & profile — `devflow-product-discover`:** “Use `devflow-product-discover` to inspect the target repository, reconcile `docs/project/project-profile.md` (preserving existing project records), and document the service's known users, problems, existing constraints and unresolved discovery questions. Distinguish sources from assumptions. Do not claim unperformed interviews or initialize unrelated work items.”

**2 — Define — `devflow-product-define`:** “Use `devflow-product-define` to define the product scope, boundaries and measurable goals using approved discovery evidence. Report open questions and missing authority; do not invent approvals.”

**3 — Architecture — `devflow-architecture-design`:** “Use `devflow-architecture-design` to document the approved system boundaries, components, interfaces, key risks and constraints. Reuse existing design when authoritative; identify decisions that require review.”

#### Optional delivery planning

**4 — Roadmap — `devflow-planning-roadmap`:** “Use `devflow-planning-roadmap` to propose a high-level delivery roadmap from the existing product scope and dependencies. Do not invent owners, dates, or commitments. A roadmap is optional and does not authorize delivery.”

**5 — Milestone — `devflow-planning-milestone`:** “Use `devflow-planning-milestone` for M1. Reference canonical standalone work item paths, scope, dependencies and acceptance evidence. Do not move work folders, generate placeholder stage artifacts, or treat the plan as approval.”

#### Unknown bug or production incident

**6 — Investigate — `devflow-engineering-investigate`:** “Use `devflow-engineering-investigate` on this crash / incident report. Reproduce the failure non-destructively, test ranked hypotheses, grep every caller, and write `investigation.md` with saved evidence logs. Do not edit application code or auto-invoke the next skill.”

#### Standalone feature or behavior change

**7–12 — Specify / design / tests / tasks / implement / verify:** Use the six separate **Standalone feature** prompts at the top of this guide. Reuse valid existing inputs and choose only the justified stages. Implement only explicitly authorized tasks and independently verify actual evidence.

#### Small understood bug

**Regression first — `devflow-engineering-tests`:** “Use `devflow-engineering-tests` for BUG-001. Inspect the existing failure and approved expected behavior; document reproduction and a regression scenario, marking unexecuted tests NOT_RUN. Stop and report missing expected behavior or unknown scope instead of guessing.”

**Correct — `devflow-development-implement`:** “Use `devflow-development-implement` for the authorized, bounded BUG-001 correction. Run applicable regression and surrounding checks. Record what actually executed, failures and source revision.”

**Check — `devflow-quality-verify`:** “Use `devflow-quality-verify` for BUG-001. Evaluate the current bug reproduction, code diff, regression results and relevant risk checks; report missing/stale evidence separately from PASS.”

If the cause, expected behavior or impacts are uncertain, manually invoke `devflow-engineering-investigate` (and `devflow-system-knowledge` or `devflow-product-discover` when needed) before `devflow-engineering-specify` and `devflow-engineering-design`. A quick-fix mode is not a security or approval waiver.

#### Cross-cutting architectural decision

**13 — Decision — `devflow-architecture-decision`:** “Use `devflow-architecture-decision` for the proposed session-store change. Compare options and constraints against current architecture. Record rationale, impact, open authority and reviewer status; do not implement code or infer decision approval.”

If the approved decision changes the baseline, explicitly invoke `devflow-architecture-design` separately and then the relevant work-item engineering stages.

#### Existing system exploration or work resumption

**14 — Knowledge — `devflow-system-knowledge`:** “Use `devflow-system-knowledge` to inspect the current authentication subsystem and capture reusable verified findings, relevant file paths, source revision and unknowns. Do not infer behavior unsupported by source evidence.”

**Resume:** “Use `devflow-engineering-design` for the existing FEAT-001 work item. First reconcile its canonical sources, current revision, prior handoff, blockers and stale evidence. Update only the affected design. Do not invoke downstream stages.” Choose the *actual earliest impacted* skill, which may not be design.

#### Milestone and release evidence

**15 — Release / milestone assessment — `devflow-quality-release`:** “Use `devflow-quality-release` for R1. Review current work-item verification, cross-work integration and relevant operational evidence; write the readiness assessment, identify missing evidence and open approvals. Do not claim deployment or release authorization.”

For milestone closure, choose the corresponding milestone ID and output; do not conflate milestone assessment with a production release decision.

#### Maintain DevFlow itself

**16 — Maintenance — `devflow-system-maintain`:** “Use `devflow-system-maintain` to diagnose a documented DevFlow installation or skill-compatibility issue in this repository. Preserve project-owned files, record diagnostics, and require maintainer approval before modifications. Do not claim tests or repairs that were not performed.”

### Reporting and portable handoffs

The invoked skill should state: work ID, exact created/changed paths, sources and known revisions, output state, real test/evidence state (`PASS`, `FAIL`, `NOT_RUN`, etc.), blockers and affected evidence requiring recheck. Suggest another skill only when asked. See [normative handoff requirements](../../shared/policies/workflow-and-handoffs.md). Partial retrieval (`PARTIAL`) describes incomplete information, not permission to proceed. If required or applicable inputs remain unresolved, report the dependent activity as `BLOCKED`; never fill gaps with fictional requirements, tests, decisions, dates or approvals.

### Three worked end-to-end transcripts

Each step below is a separate manual invocation; CLI commands run from the adopter project root using `./.corebase-devflow/bin/corebase-devflow`.

#### 1. Localized Bug Fix (`BUG-014` — off-by-one page limit)

1. **Initialize & route:**
   ```bash
   corebase-devflow workflow route --intent fix --signal localized
   corebase-devflow workflow init-work --type BUG --slug page-limit
   ```
2. **Manual invoke `devflow-engineering-specify`:** Writes `artifacts/work/BUG-014-page-limit/requirements.md` with `AC-001` (stop adding items when `count >= limit`). Records explicit stage omissions for design and multi-task ledger:
   ```bash
   corebase-devflow workflow set-omission --work-id BUG-014 --stage technical-design.md --reason "Single comparison operator fix; no interface change" --source-ref src/pagination.py
   corebase-devflow workflow set-omission --work-id BUG-014 --stage implementation-tasks.json --reason "Bounded single-file defect fix" --source-ref src/pagination.py
   corebase-devflow check --work-id BUG-014
   ```
3. **Manual invoke `devflow-development-implement`:** Reproduces failing boundary test first, fixes `>` to `>=` in `src/pagination.py`, captures unit test log under `artifacts/work/BUG-014-page-limit/evidence/pytest.log`.
4. **Manual invoke `devflow-quality-verify`:** Runs `context assemble --work-id BUG-014 --skill devflow-quality-verify --format slim` (auto-binds diff & evidence), records both assessments and the [reviewed baseline](adaptive-work.md#verify-lightweight-work-without-a-ledger) in `verification-report.md`, runs `corebase-devflow check --work-id BUG-014` (`exit 0`). Human reviews and merges.

#### 2. Brownfield Feature (`FEAT-021` — CSV export with SRS delta)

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
5. **Implement (`devflow-development-implement`):** Runs `task start`, edits `src/reports/exporter.py`, captures real tests via `task check T001 --work-id FEAT-021 --expected DIGEST --authorization auth.json --run -- python3 -m unittest tests/test_export.py`, then `task finish --revision <git-sha>`.
6. **Verify (`devflow-quality-verify`):** Writes `verification-report.md` first, persists independent verification via `task verify T001 --work-id FEAT-021 --from-report --result passed --evidence evidence/CHECK.log --expected DIGEST --authorization auth.json`, checks `workflow close-check --work-id FEAT-021`.

#### 3. High-Risk Security Change (`FEAT-030` — RBAC scope enforcement)

1. **Route with explicit risk escalation:**
   ```bash
   corebase-devflow workflow route --intent feature --risk security --risk public-interface
   ```
   Both safeguards apply. Investigate first if the cause is unknown. Obtain independent review and owner authorization.
2. **Specify & Design:** `devflow-engineering-specify` defines negative privilege-escalation ACs (`AC-001..AC-004`). `devflow-engineering-design` sets `promote_to_adr: true` because a trust boundary changes, recommending `devflow-architecture-decision` before tests.
3. **ADR (`devflow-architecture-decision`):** Writes `docs/architecture/decisions/FEAT-030.md` comparing RBAC enforcement options; awaits explicit human sign-off.
4. **Tests, Tasks, Implement & Verify:** Adds negative authorization tests (`TEST-003`, `TEST-004`), runs `quality evaluate`, executes `impact analyze --work-id FEAT-030 --base-revision main`, and produces independent `verification-report.md`.
5. **Release Readiness (`devflow-quality-release`):** Produces advisory `artifacts/releases/R2-rbac/release-readiness.md` with rollback steps and explicit `NOT_APPROVED` until human security sign-off.

### Brownfield feature with a changed requirement

Suppose `docs/requirements/functional-requirements.md` defines a multi-line `REQ-001` block and a new work item updates it. Keep the SRS unchanged while specifying the work: record an ID-anchored `devflow-requirement-delta-json` block with `corebase-devflow workflow set-delta`, preview the unified diff with `corebase-devflow workflow delta-preview --work-id FEAT-001`, complete verification, and then have the authorized maintainer reconcile the canonical SRS via `devflow-product-define`. Use `corebase-devflow check --work-id FEAT-001` for unified validation and `context handoff --create --validate` + `context assemble --format slim` across stages.
