# CoreBase DevFlow — Workflow Playbook

End-to-end delivery workflows: standalone features, bug fixes, greenfield, brownfield, milestones, architecture changes, verification, and recovery.

## CoreBase DevFlow — artifact-first development workflows

The standalone work item is the delivery unit. Project `docs/` holds stable knowledge; `artifacts/work/{work-id-and-name}/` holds work requirements, engineering records, and evidence. Application code and actual tests stay in their established directories. **Every skill requires a separate explicit user invocation.** No arrow or handoff authorizes the next skill.

### Where to start: scenario-first navigation

The [**Choose your development scenario** guide](#corebase-devflow--workflow-overview) is the primary entry point for selecting work. It covers greenfield, standalone feature, quick bug fix, brownfield changes, architecture decisions, optional milestone coordination, release assessment, exploration, DevFlow maintenance, and resumption. The [practical prompt guide](../guides/cli-cookbook.md) gives a separate manual invocation example for each skill.

**Conceptual lifecycle (not a mandatory sequence):** project foundation (init / discover / define / architecture) → optional roadmap and milestone → *independent work item* (specify / design / tests / tasks / implement / verify, selected by scope and risk) → optional milestone or release assessment. Architecture-decision and system-knowledge are cross-cutting; system-maintain is for DevFlow itself. The roadmap does not authorize work, a milestone does not own work folders, a verification PASS does not authorize production release, and **no arrow invokes the next skill**.

Use the [routing matrix](#corebase-devflow--workflow-overview) to select a starting skill; then apply the risk, entry-input, source-freshness, evidence and manual-handoff rules below. Detailed procedures remain in their existing scenario-specific workflow guides.

### Choose a risk-based mode

Select a mode from actual scope and risk, not from the number of documents desired. A mode recommends a route through existing skills; it does not authorize invoking another skill or waive applicable gates.

| Mode | Entry criteria | Minimum decisions and evidence | Escalate when |
|---|---|---|---|
| Quick fix | Localized, understood defect with bounded effects and no material security, data, public-contract or operational risk | Record observed failure and expected behavior; establish a failing regression when practical or explain why not; preserve scope; run relevant regression and surrounding checks; report results and independent review where required | Cause or scope is uncertain, reproduction disagrees with expectation, or material risk appears; investigate and select a safer mode |
| Standard change | Bounded feature or behavior change without high-risk effects | Resolve work requirements and measurable ACs; record applicable design and test strategy; decompose nontrivial work; implement with checks and verify intent, implementation and evidence | Requirements conflict, scope grows, affected interfaces or dependencies are unknown, or high-risk effects appear |
| High-risk change | Authentication, authorization, sensitive data, persistent migrations, public contracts, production operations or other material irreversible impact | Explicit risk and design review; applicable security and compatibility checks; recovery/rollback plan when relevant; executed evidence; independent review and authorized decisions | Required authority, safeguards, recovery plan or evidence is missing; stop before the risky action |

Use existing authoritative scoped records where adequate. Capture decisions and evidence in existing artifacts; do not create files solely to satisfy the mode. If a required action is unavailable or not run, report the limitation and do not claim completion. Review [live pilot evaluation](../guides/live-pilot-evaluation.md) for assessing outcomes; it is not evidence that pilots have run.

### 1. Standalone feature, bug, or enhancement

Start with existing repository conventions and sources. For new work, manually invoke `devflow-engineering-specify` to create `requirements.md` with bounded behavior and measurable ACs. Use independent IDs such as `FEAT-001`, `BUG-001`, or `EN-001`, or preserve the project's existing IDs. No roadmap or milestone is required. Read a project-wide SRS when one exists and applies; do not invent one as an entry gate.

The reference flow is specify → design → tests → tasks → implement → verify. Select the shortest safe flow based on risk and available approved inputs. Existing valid requirements or design can be reused. Explain omitted stages, retain required approvals, reproduce defects, and obtain regression and security evidence as applicable. Create records only when their stage is performed; do not pre-create placeholders.

### 2. Optional milestone coordination

Use `devflow-planning-roadmap` only when a roadmap adds value. Manually invoke `devflow-planning-milestone` to create `artifacts/milestones/{milestone-id-and-name}/milestone-plan.md`, plus `milestone-requirements.md` only when needed. The plan references existing or planned standalone work paths and dependencies; it does not create engineering-stage placeholders, own work folders, or impose milestone-derived work IDs.

Execute each work item through its risk-based manual flow. Adding it to a milestone does not rename or move it. When assessing milestone completion, manually invoke `devflow-quality-release` for `milestone-verification.md`, with work reports and cross-work integration evidence. A work PASS is not milestone completion or release approval.

### 3. Existing-codebase changes and releases

Inspect current code, tests, approved requirements, and evidence before changing behavior. Use `devflow-product-discover` where useful, not as a mandatory ceremony. Specify a bounded behavior delta and regression criteria in the selected standalone work record. Preserve historical sources and IDs until explicit owner-approved reconciliation.

For a release, manually invoke `devflow-quality-release` to assess selected work, integration, compatibility, operational risks, and applicable milestone evidence. Write `artifacts/releases/{release-id-and-name}/release-readiness.md`. Releases can span milestones or have none. A readiness recommendation is not authorized approval.

### Output routing and resumption

Use the [skill responsibility and routing matrix](../specs/system-design.md) and selected skill contract for exact input/output paths. Do not load the entire skill catalog during an invocation. Existing authoritative inputs may satisfy a stage without creating duplicate documents.

For a resumed or next manually invoked engineering stage, choose reference-only reuse when references suffice, or bounded assembly (`context assemble --format slim`) when details are needed. Omit `--from-skill` for fresh contract resolution when no receipt exists. Run `corebase-devflow check --work-id ID` for unified artifact, context, and freshness validation; consult the [shared workflow contract](../../shared/policies/workflow-and-handoffs.md) and [target structure](../reference/artifacts.md).

---

## Standalone feature development

For new bounded work, manually invoke `devflow-engineering-specify` to create `artifacts/work/{work-id-and-name}/requirements.md`. Use `FEAT-001`, `BUG-001`, or `EN-001` as independent examples; preserve established IDs. Read an existing applicable project SRS, but do not require a new SRS, planner, roadmap, or milestone before standalone specification.

Reference sequence, with **a separate explicit user invocation for every skill**:

`devflow-engineering-specify` → `devflow-engineering-design` → `devflow-engineering-tests` → `devflow-development-tasks` → `devflow-development-implement` → `devflow-quality-verify`.

Use the shortest safe risk-based flow. Reuse valid existing inputs and explain inapplicable stages. Create applicable records alongside requirements as work occurs; do not scaffold placeholder stages. Code and tests stay in their established repository locations. Never present NOT_RUN checks as PASS or infer approval from stage completion.

A milestone is optional coordination that references this work path. It does not own or move the folder. Release assessment is separate and optional. See [milestone workflow](#corebase-devflow--milestone-development) and [workflow overview](#corebase-devflow--workflow-overview).

#### Offline contract regression boundary

The kit includes `tests/test_context_and_slim.py` to check each recommended handoff in the six-skill sequence, verify that none auto-invokes the next skill, and exercise traceability and evidence-negative paths on isolated sample artifacts. Run it with `python3 tests/test_context_and_slim.py` from the kit root. These checks establish **contract and validator behavior**, not a completed AI coding workflow. Actual coding, test execution, code review, and approval require a separately authorized host-backed pilot with recorded source revision and reproducible evidence; see [live pilot evaluation](../guides/live-pilot-evaluation.md).

### Workflow selection and consistency review

Use `workflow route --profile standard` to view the normal skill path; explicitly choose each skill. Review actual diff, security constraints and unrelated changes. Use `check --work-id` for structural inconsistencies and the independent quality skill for semantic correctness and actual execution evidence.

### Run a ledger-backed feature

1. Create the work item with `corebase-devflow workflow init-work --type FEAT --slug clamp-quantity`. Use the returned work ID in the commands below. Invoke the first four skills above in order. Define the quantity behavior, design the change, plan negative and positive test cases, and create task `T001`.
2. Ask the plan reviewer to inspect the ledger and record their actual decision. Replace `DIGEST` with the `expected` value from `task show`.

   ```bash
   corebase-devflow task show T001 --work-id FEAT-001
   corebase-devflow task approve --work-id FEAT-001 --expected DIGEST --actor "Plan reviewer" --note "Approved reviewed task scope"
   corebase-devflow task authorize --work-id FEAT-001 --task-id T001 --skill devflow-development-implement --actor "Implementer" --note "Authorized T001 implementation"
   corebase-devflow task next --work-id FEAT-001
   ```

3. Give the implementation skill the work ID, task ID, objective, and `authorization_path` from the previous command. The skill assembles context and uses the [implementation procedure](../../skills/devflow-development-implement/references/procedure.md) to start, capture checks, record changed paths, and finish the task. Reload `expected` after each ledger mutation. Use the revision returned by the current passing check for `task finish`.
4. Find implemented tasks awaiting verification with `corebase-devflow task list --work-id FEAT-001 --verification-pending`. Record authorization for a separate evaluator using `task authorize` with `--task-id T001 --skill devflow-quality-verify` and that evaluator’s identity. Invoke the verification skill with the work ID, task ID, and the evaluator’s authorization path.
5. The evaluator writes `verification-report.md` in the work folder, records the independent verdict, and checks the resulting task state. Replace `FILE` with the evaluator authorization path, `evidence/CHECK.log` with actual work-relative evidence, and `RESULT` with the observed verdict (`passed`, `failed`, or `blocked`).

   ```bash
   corebase-devflow task verify T001 --work-id FEAT-001 --expected DIGEST --authorization FILE --from-report --result RESULT --evidence evidence/CHECK.log
   corebase-devflow task show T001 --work-id FEAT-001
   corebase-devflow check --work-id FEAT-001
   ```

Use an independent evaluation receipt with `--receipt FILE` when acceptance criteria have mixed outcomes. The `--from-report` shortcut assigns one outcome to every criterion.

---

## Focused bug fix

**Trigger:** reproducible defect with bounded expected behavior.

1. Observe failure and capture the exact reproduction, environment and current revision. If not reproducible, investigate rather than asserting a cause.
2. With `devflow-engineering-tests`, define the regression case and expected result (normally observe it fail before the fix).
3. Use `devflow-development-tasks` only when tasks/dependencies are nontrivial; implement smallest authorized fix with `devflow-development-implement`.
4. Run the regression plus affected surrounding tests, then `devflow-quality-verify` evaluates evidence.

Every skill requires a separate explicit user invocation. Use the shortest safe flow. Existing requirements/design may be cited rather than rewritten if unchanged. For new standalone scope without valid requirements, invoke specify first to create `artifacts/work/{work-id-and-name}/requirements.md` (for example BUG-001); no milestone or invented project SRS is needed. An interface/security impact requires wider engineering-design and review stages. A nonpassing test leaves the defect OPEN, not approved.

For a small localized fix, `workflow route --profile quick` is advisory. Escalate material security, public interfaces, migrations, sensitive data or production impact.

### Run a bounded fix without a task ledger

1. Run `corebase-devflow workflow init-work --type BUG --slug token-expiry`. Use the returned work ID. Invoke `devflow-engineering-specify` with the reproduction and expected behavior. Record measurable acceptance criteria, affected paths, the regression check, and stop conditions in `requirements.md`.
2. Record each applicable omission using `workflow set-omission --work-id ID --stage STAGE --reason REASON --source-ref PATH`. Cite the scoped decision and existing evidence that make the stage unnecessary. See [workflow routing](#corebase-devflow--workflow-overview).
3. Invoke `devflow-development-implement` with explicit authorization for the bounded change. Bind the scoped decision as `implementation_tasks` and the regression plan as `planned_tests` with `--source ROLE=PATH`. Use `--objective` for the authorized scope and a heading selector when both inputs live in a longer requirements file. Reproduce the defect, apply the fix, rerun the regression and related tests, and save the actual output and revision under the work item’s `evidence/`.
4. Invoke `devflow-quality-verify` with the work ID and the changed files and evidence paths. Bind those paths as `implemented_change` and `actual_execution_evidence` in assembly. The evaluator writes a `verification-report.md` and checks the work with `corebase-devflow check --work-id ID`. The report carries the verdict for this ledger-free path.

---

## Greenfield development

**Use when:** starting a new product without an authoritative project foundation.

1. `devflow-product-init`: inspect the empty/existing repo, create missing foundation documents, record assumptions.
2. `devflow-product-discover`: clarify users, problem, constraints, external dependencies, and open decisions.
3. `devflow-product-define`: draft requirements with stable IDs and acceptance criteria.
4. `devflow-architecture-design`: specify boundaries, component decisions and deferred choices.
5. Optionally invoke `devflow-planning-roadmap` or `devflow-planning-milestone` to coordinate independent work paths. Neither is required for standalone work.
6. For each ready slice, use the feature-level [six-stage cycle](#corebase-devflow--feature-development).

Every skill requires a separate explicit manual invocation. Use the shortest safe risk-based flow; a bounded standalone request does not require a full product SRS or this entire sequence.

**Block when:** product scope or authority is unknown; do not invent architecture or claim roadmap approval. **Output:** project-owned documents, not installed kit documentation. Existing records are preserved rather than regenerated.

---

## Brownfield development

**Trigger:** change to an existing codebase, public contract, integration or behavior.

1. Inspect project source, tests, historical design, Git change scope and known behavior with `devflow-product-discover` or `devflow-system-knowledge`.
2. Locate technology evidence and match project engineering standards by affected path and glossary by domain; do not import irrelevant rules. Compare requested change with current interfaces and regression constraints. Explicitly record what must remain unchanged.
3. Choose [feature](#corebase-devflow--feature-development), [bug fix](#corebase-devflow--bug-fix), or [architecture change](#corebase-devflow--architecture-change) route according to the actual impact.
4. Perform focused tests plus required integration/security regression, document source revisions and executed results.
5. Keep existing project docs canonical; only modify the impacted artifacts. Preserve backward compatibility unless an authorized change says otherwise.

**Stop:** missing baseline code or contradictory authority → report blocker; a successful new feature test alone does not establish absence of regressions.

### Living-specification reconciliation

When the work modifies the applicable SRS, record the proposed exact change in the existing work requirements' brownfield section. Use the shared optional delta contract and run `workflow delta-preview --work-id WORK_ID`. Review affected and unknown dependencies before implementation. Keep current and proposed behavior distinct until verification and actual maintainer authorization. The SRS maintainer then applies the reviewed change, records the observed target fingerprint and review references, and checks convergence. Stale base or later changes require review; retain history in Git and the existing work record.

---

## Optional milestone coordination

A milestone groups standalone work by outcome and dependencies. It is not a prerequisite for a feature, bug fix, or enhancement.

1. Manually invoke `devflow-planning-roadmap` only if a project roadmap is useful.
2. Manually invoke `devflow-planning-milestone` for the selected milestone. Create `artifacts/milestones/{milestone-id-and-name}/milestone-plan.md`; create `milestone-requirements.md` only when distinct scoped requirements are needed. Reference canonical `artifacts/work/{work-id-and-name}/` paths and dependencies without duplicating their requirements or creating engineering placeholders.
3. Select each work item and separately invoke the applicable skills in the [standalone workflow](#corebase-devflow--feature-development). Work IDs remain stable and independent of milestone membership. Do not move work folders into milestones.
4. To assess milestone completion, manually invoke `devflow-quality-release` to reconcile required work reports and cross-work integration evidence into `milestone-verification.md` in the milestone folder.
5. Assess a release separately, when requested, in `artifacts/releases/{release-id-and-name}/release-readiness.md`. A release can span milestones or have none.

Every skill invocation requires explicit user selection. Work verification, milestone completion, release readiness, and authorized approval are distinct. Preserve existing root `milestones/` records and IDs unless the owner explicitly approves migration.

---

## Architecture change

**Trigger:** component boundary, interface, package ownership, integration approach or non-functional architecture changes.

1. `devflow-architecture-decision` records the existing decision, alternatives, proposed change, risk, owner and approval needed.
2. Inspect affected `DF-*` or adopter requirements, interface contracts, security boundaries, test plans and work items.
3. Use `devflow-architecture-design` and targeted engineering design/specification as necessary; update only affected authoritative records.
4. Regenerate or rerun impacted tests; label prior evidence stale and preserve its provenance.
5. Obtain authorized decision review and separate implementation verification.

A proposed ADR is not approved merely because a skill created it. If the deciding authority is unavailable, record BLOCKED and do not silently rewrite downstream contracts.

---

## Verification and release-readiness workflow

**Trigger:** completed code changes or a request to evaluate an intended release scope.

1. Identify work IDs, source revisions, acceptance criteria, positive/negative scenarios, planned checks and actual run outputs.
2. `devflow-quality-verify` compares each AC to evidence, investigates FAIL/BLOCKED/NOT_RUN, and reports missing/stale coverage.
3. For an intended release, `devflow-quality-release` aggregates verified scope, known risks, compatibility evidence, and unresolved blockers into `artifacts/releases/{release-id-and-name}/release-readiness.md`. Releases do not require milestones. For an explicitly requested milestone assessment, write `artifacts/milestones/{milestone-id-and-name}/milestone-verification.md` referencing work paths and integration evidence without moving work folders.
4. CI and authorized humans apply actual quality/release approval. Skills do not grant permission or approval.

Every skill above requires its own explicit user invocation.

**Evidence:** command, exit code, timestamp when known, environment, Git revision, log or stable CI link, mapping to test IDs. Lack of evidence must remain NOT_RUN. On a failure, return to the earliest impacted [stage](#corebase-devflow--feature-development) and revalidate affected work.

For structured work, resolve selected task state and revision from canonical YAML, independently evaluate code and ACs, write the report, then update only verification fields. See [task lifecycle and recovery](../../shared/policies/task-workflow.md).


When a project enables `.corebase-devflow/config/quality-gates.json`, inspect `quality evaluate --work-id ID` before recommending PASS. Required task gates constrain `task verify`; `--require-verification` separately checks independent verification for release review. Impact findings suggest revalidation, but neither impact nor gate commands authorize skill invocation or release approval.

Use `check --work-id` to inspect declared artifact and delta consistency; the result is not independent verification. Review specification compliance, engineering quality and the evidence supporting both. Include meaningful negative/boundary checks, test quality, unrelated diffs and stale revision checks; reject unsupported PASS. On release review, record actual branch/PR/CI state when available and retain missing checks as NOT_RUN. No automatic Git push, merge, deployment or approval.

---

## Workflow decisions and exceptional paths

| Request condition | Required minimum activity | Next step when verification fails |
|---|---|---|
| New feature | Specify standalone requirements, then applicable design/test/task/implementation/verification work based on risk | Reopen failed scenario and affected upstream contract only |
| Milestone | Milestone prerequisites → independent work cycles → integration verification | Block milestone readiness and list impacted work IDs |
| Existing code modification | Inspect existing interfaces → impact analysis → focused tests → change → regression evidence | Preserve interfaces or record authorized compatibility decision |
| Focused bug fix | Reproduce failure → linked regression test → fix → rerun affected tests | Keep defect OPEN, capture exact failing command |
| Architecture change | Architecture decision → requirement impact → affected stages → verification | Record superseded decision and blocked dependent artifacts |
| Interrupted task | Compare completed/pending task IDs, source snapshot, dirty/unknown tree and recheck state; resume incomplete owned step only after required source reinspection | Mark stale evidence and rebuild only affected links |
| Stale source evidence | Identify source revision change → impact assessment → revalidate dependent artifacts | Block claims depending on superseded source |
| Approval required | Provide evidence and request authorized reviewer; do not infer approval | Mark status AWAITING_REVIEW |

### Human review checklist
Check scope and idempotent ownership, source references, negative/error cases, source revision, test-to-AC mapping, change-impact links, evidence provenance, and rollback/recovery consequences. Condensing steps does not waive mandatory security or verification checks.

Structured task recovery preserves YAML execution checks, blockers and prior verification snapshots. Use the task runtime with a fresh expected digest; rework needs current explicit authorization. See [task recovery protocol](../../shared/policies/task-workflow.md).
