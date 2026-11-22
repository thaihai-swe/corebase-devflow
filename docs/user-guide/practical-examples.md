# Practical CoreBase DevFlow prompts

These are illustrations, not evidence of completed project work. Use existing project IDs where available. Invoke one skill at a time; each prompt below is a separate manual request, not a chain authorization.

## Standalone feature

**Specify:** “Use `devflow-engineering-specify` for FEAT-001 session timeout. Read existing code, tests, and applicable requirements. Create `artifacts/FEAT-001-session-timeout/requirements.md` with measurable ACs and edge cases. If no applicable project SRS exists, do not invent one or a milestone as a prerequisite. Do not create later-stage placeholders.”

**Design:** “Use `devflow-engineering-design` for FEAT-001. Use its requirements and applicable architecture/current code to create technical-design.md in its work folder.”

**Tests:** “Use `devflow-engineering-tests` for FEAT-001. Map ACs to positive, negative, boundary, and regression scenarios in test-specification.md. Planned tests remain NOT_RUN.”

**Tasks:** “Use `devflow-development-tasks` for FEAT-001. Create bounded tasks with AC/test links in implementation-tasks.yaml.”

**Implement:** “Use `devflow-development-implement` for authorized FEAT-001 tasks. Edit applicable code, run permitted checks, and update only task execution fields with actual commands, revisions, results, and blockers through the task runtime.”

**Verify:** “Use `devflow-quality-verify` for FEAT-001. Check each AC against current executed evidence and write verification-report.md. Separate missing/stale evidence from PASS and reviewer approval.”

Use the shortest safe flow for the risk. Reuse valid existing inputs instead of requiring all example stages for every change.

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

## Brownfield feature with a changed requirement

Suppose the current SRS defines `- REQ-001: Filter 90 days.` and a new work item changes it to 12 months. Keep the SRS unchanged while specifying the proposed behavior. Have the coding host compute the observed SRS SHA-256 and record an optional inline `devflow-requirement-delta-json` fence in the work requirements using `operation: modify`, the exact before/after lines, a reason and affected references. The default SRS table is also supported. Run `corebase-devflow workflow delta-preview --work-id FEAT-001` and inspect the diff. Run only the chosen skills, record actual tests and independent verification, then ask the authorized project maintainer to reconcile the SRS. Record the observed target fingerprint and actual review references and run `workflow converge`. A stale or ambiguous result requires review rather than silent retry. Use `context handoff-create` after the artifact and `context assemble` in the next selected skill when excerpts are useful; see [runtime commands](../reference/runtime-interface.md).
