# Three Primary Development Workflows

CoreBase DevFlow is an **AI Software Engineering Harness**. Developers and AI coding assistants enter at the engineering stage relevant to their change; milestones and product-wide planning are **optional unless required by the scope of work**. **Every stage is a separate user invocation**, including when the goal describes end-to-end delivery. Arrows and sequence tables recommend the order; they do not authorize automatic skill selection or chaining. The selected skill resolves the required sources in `references/contract.json` and leaves a compact, reviewable handoff.

---

## 1. Feature-First Development (Direct Specification)

**Trigger:** A developer or agent delivers a feature without a roadmap or milestone.  
**Example:** “Specify and implement JWT authentication for our API.”

### Execution Path
1. `devflow-product-init`: Initialized once when scaffolding the workspace; optional if already installed.
2. `devflow-product-discover`: Inspects existing code, contracts, and tests to establish the baseline.
3. `devflow-engineering-specify`: Produces `artifacts/FEAT-001/feature-specification.md` with explicit functional behavior and acceptance criteria.
4. `devflow-engineering-design`: Produces `artifacts/FEAT-001/technical-design.md` detailing interfaces, data structures, and edge cases.
5. `devflow-engineering-tests`: Produces `artifacts/FEAT-001/test-specification.md` with traceable positive, negative, and security test cases.
6. `devflow-development-tasks`: Produces `artifacts/FEAT-001/implementation-tasks.md` with ordered, test-linked backlog tasks.
7. `devflow-development-implement`: Modifies code, runs automated tests via the host shell, and records results in `artifacts/FEAT-001/implementation-record.md`.
8. `devflow-quality-verify`: Validates recorded test evidence against acceptance criteria and produces `artifacts/FEAT-001/verification-report.md`.

### Operating Rules
- Milestone and step IDs are not prerequisites. Link to existing requirements if present, but do not invent parent requirements.
- Standalone features use `artifacts/FEAT-XXX/`. A feature may later join a milestone without losing its identity.
- Security-sensitive features require comprehensive threat design and negative test coverage.

---

## 2. Milestone-Driven Development (Roadmap Delivery)

**Trigger:** A multi-module project delivers sequenced development steps toward planned milestones.  
**Example:** A planned milestone with sequenced feature steps.

### Execution Path
1. `devflow-product-define`: Establishes product baseline, user personas, and system requirements.
2. `devflow-architecture-design`: Establishes component architecture and trust boundaries.
3. `devflow-planning-roadmap`: Sequences milestones (`M01`, `M02`, ...) and defines exit criteria.
4. `devflow-planning-milestone`: Decomposes the active milestone into bounded development steps (`M04-S01`, `M04-S02`) with prerequisites.
5. **Feature Delivery Cycle**: Selected step executes the 6-skill delivery cycle (`specify` → `design` → `tests` → `tasks` → `implement` → `verify`) under `artifacts/{step-id}/`.
6. Repeat for subsequent steps; execute an integrated milestone verification gate before closure.
7. `devflow-quality-release`: Evaluates whole-project release readiness when preparing a release candidate.

### Operating Rules
- Respect approved existing documentation; do not regenerate competing PRDs or roadmaps.
- Step completion does not imply milestone acceptance; milestone closure requires integrated multi-step evidence.
- Verify prerequisite evidence rather than assuming earlier milestones are complete.

---

## 3. Existing Codebase Change (Brownfield Maintenance)

**Trigger:** A bug fix, refactor, or enhancement in an existing codebase.  
**Example:** Add coupon discount validation to an existing checkout service.

### Execution Path
1. `devflow-product-discover`: Inspects affected code, test suites, and existing contracts.
2. Conduct targeted impact assessment.
3. `devflow-engineering-specify`: Records focused delta behavior and regression criteria.
4. `devflow-engineering-design`: Scoped strictly to the depth required for the modification.
5. `devflow-engineering-tests`: Specifies regression tests, negative cases, and invariants.
6. `devflow-development-tasks`: Formulates a concise task checklist.
7. `devflow-development-implement`: Applies code changes and executes local test suites.
8. `devflow-quality-verify`: Verifies evidence and confirms no unintended regressions.

### Operating Rules
- Do not require newly generated PRDs, system architecture, or milestones when existing context suffices.
- Use `devflow-architecture-decision` only when altering system-level architectural patterns.

---

## 4. End-to-End SDLC Reference Sequence

For projects establishing full lifecycle traceability from inception to release:

| Phase | Skill | Primary Deliverable |
|---|---|---|
| **1. Initialize** | `devflow-product-init` | Project profile, workspace scaffolding, `AGENTS.md` |
| **2. Discover** | `devflow-product-discover` | Discovery report, code reality vs doc gap analysis |
| **3. Define** | `devflow-product-define` | Product requirements document (PRD) |
| **4. Architecture** | `devflow-architecture-design` | System architecture, trust boundaries, Mermaid diagrams |
| **5. Decision** | `devflow-architecture-decision` | Architecture Decision Record (ADR) |
| **6. Roadmap** | `devflow-planning-roadmap` | Milestone roadmap and delivery sequence |
| **7. Milestone** | `devflow-planning-milestone` | Milestone requirements and development-step plans |
| **8. Specify** | `devflow-engineering-specify` | Feature specification (`artifacts/{work-id}/feature-specification.md`) |
| **9. Design** | `devflow-engineering-design` | Technical design (`artifacts/{work-id}/technical-design.md`) |
| **10. Tests** | `devflow-engineering-tests` | Test specification (`artifacts/{work-id}/test-specification.md`) |
| **11. Tasks** | `devflow-development-tasks` | Task plan / backlog (`artifacts/{work-id}/implementation-tasks.md`) |
| **12. Implement** | `devflow-development-implement` | Source changes, test output (`artifacts/{work-id}/implementation-record.md`) |
| **13. Verify** | `devflow-quality-verify` | Verification report (`artifacts/{work-id}/verification-report.md`) |
| **14. Release** | `devflow-quality-release` | Release readiness assessment (`release-readiness.md`) |

---

## 5. Skill Handoff Contract Matrix

Every skill handoff records work item ID, source revisions, producing skill, output paths, open assumptions, required approvals, and **suggested** next manually invoked skill. Unresolved inputs or conflicts are reported, not guessed:

| Producing Skill | Consuming Skill | Handoff Acceptance Condition |
|---|---|---|
| Product Define | Architecture Design | Goals, scope, constraints, and NFRs are explicit |
| Architecture Design | Planning Roadmap | System boundaries and components are defined |
| Planning Roadmap | Planning Milestone | Milestone scope is bounded and dependencies mapped |
| Planning Milestone | Engineering Specify | Development step is selected and prerequisites identified |
| Engineering Specify | Engineering Design | Functional behavior and acceptance criteria accepted |
| Engineering Design | Engineering Tests | Component interfaces and observable invariants specified |
| Engineering Tests | Development Tasks | Every acceptance criterion maps to test scenarios |
| Development Tasks | Development Implement | Tasks are bounded, ordered, and test-linked |
| Development Implement | Quality Verify | Code diff and executed test logs are available |
| Quality Verify | Quality Release | Declared checks pass, gate validated, audit clean |

---

## 6. Change Impact and Revalidation Workflow

When an authoritative requirement, architecture decision or technical design changes:

1. **Identify delta:** Compare the edited source with its previous Git revision or an earlier preserved artifact; record exact paths, IDs and revisions. No `.devflow/project.json` is created.
2. **Select required context:** Read the changed canonical source, affected component/code/test owners, and [context selection rules](../../shared/context-selection.md). If a mandatory source is missing, mark its impact UNKNOWN.
3. **Trace dependencies:** Search stable IDs and explicit `source_refs` / `depends_on` in project documents, task plans, test cases, implementation records and past review reports. Record gaps and likely indirect dependencies.
4. **Mark affected records:** Set `STALE` or `IN_REVIEW` in the actual project-owned documents, without deleting previous review evidence. Create an impact table using [change impact rules](../../shared/change-impact-rules.md).
5. **Update and retest:** Revise affected specs, designs, scenarios, tasks and code. Run relevant test commands using the host's permitted shell and capture real logs, revision, environment and exit code.
6. **Review the gate:** `devflow-quality-verify` reviews fresh evidence; CI and an authorized reviewer decide acceptance. There is **no** `specharness compile`, `invalidate`, `run-check` or `gate` command.

Optional local structural inspection: `python3 tools/validate_artifacts.py --root <project> --work-id <work-id>` from the installed host directory (or from kit source for maintainers). This checks declarations and links only, not dependency-graph reachability or engineering correctness.
