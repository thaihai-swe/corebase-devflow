# Workflow and handoff design

**Authority:** cross-stage data flow, conditional entry requirements, artifact ownership and failure behavior. Stage selection is described in [workflow overview](../workflows/workflow-overview.md); canonical handoff fields are in [`shared/workflow-and-handoffs.md`](../../shared/workflow-and-handoffs.md).

Each stage is entered only through a fresh, explicit user invocation. Stage sequences are guidance, not implicit execution authorization; the selected skill must finish with its stage-owned artifact and a suggested next *manual* invocation.

## Stage contract

| Stage | Required input | Owned output | Completion criterion |
|---|---|---|---|
| Specify | User goal, authoritative sources | Standalone requirements.md with linked ACs | Unambiguous scope and acceptance conditions |
| Design | Accepted scoped requirements/ACs; applicable architecture constraints | Design decisions/interfaces | Critical alternatives and constraints addressed |
| Tests | ACs and applicable design | Positive/negative test scenarios | Every applicable AC covered |
| Tasks | Test strategy/acceptance oracles, and applicable scoped design | Canonical task YAML plan and dependencies | Each task points to acceptance, expected evidence and stop conditions |
| Implement | Explicit authorization, bounded scope/AC and planned validation; canonical YAML when applicable | Code and tests; YAML execution fields only when YAML exists | Actual commands/results labeled; unresolved work explicit |
| Verify | ACs, observed implemented revision and available executed evidence | Verification report; YAML verification fields only when YAML exists | Current evidence assessed or explicitly unverified; approval remains external |

A small bug fix may reuse existing specifications and design, but must still reproduce the failure, add a regression scenario and collect execution evidence. An architecture change reopens only impacted downstream artifacts. An optional milestone references independent work cycles and ends with integration evidence; it does not own or relocate work folders. Release readiness is independent of milestone completion. Use the shortest safe risk-based flow and create no placeholders for stages not performed. An existing applicable project SRS is conditional input, not an invented prerequisite for specify.

## Resumption / invalidation

Project Git revision + canonical artifact provenance provide continuity, not model conversation history. If requirements or code changed, mark dependent evidence stale, inspect the diff, and restart from the earliest affected stage. The host must report missing sources, unknown approval, or unexecuted checks as blockers/NOT_RUN.

## Cross-stage skill contract reconciliation

The 16 individual `skills/*/references/contract.json` records define the machine-checkable input/output and handoff shape. This table is a navigation aid, not a second authority for those contracts. Where an existing project artifact already supplies the requisite accepted content, reuse it and cite the source rather than creating a duplicate placeholder. A conditional input is required when its stated condition holds; an optional input does not become authoritative through existence alone.

| Skill | Upstream authority or entry source | Output authority | Suggested *manual* continuation |
|---|---|---|---|
| `devflow-product-init` | Repository snapshot and explicit objective | Project profile | Discover or define |
| `devflow-product-discover` | Discovery scope and applicable repository evidence | Discovery observations | Define or specify |
| `devflow-product-define` | Intent and applicable discovery/requirements | Product definition, conditional project SRS | Architecture or roadmap |
| `devflow-architecture-design` | Governing requirements and applicable constraints | System architecture | Decision, roadmap or scoped design |
| `devflow-architecture-decision` | Decision question and governing constraints | Architecture decision | Architecture or scoped design |
| `devflow-planning-roadmap` | Product scope and relevant delivery constraints | Roadmap | Milestone planning |
| `devflow-planning-milestone` | Selected milestone, applicable roadmap and readiness | Milestone plan, conditional allocation | Specify independent work |
| `devflow-engineering-specify` | Work objective, applicable project requirements and observed behavior | Work requirements/AC | Design or tests |
| `devflow-engineering-design` | Work requirements/AC and material constraints | Scoped technical design | Test specification |
| `devflow-engineering-tests` | Acceptance criteria and applicable design | Test specification | Task planning |
| `devflow-development-tasks` | Test specification and applicable design | Canonical YAML *plan/specification fields* | Implementation |
| `devflow-development-implement` | Explicit authorization, current scope/AC, planned validation; canonical plan where applicable | Code/tests and actual execution evidence; YAML *execution fields* only if present | Independent verification |
| `devflow-quality-verify` | Acceptance criteria, implemented change and current/available checks | Verification report; conditional YAML *verification fields* | Release assessment or authorized rework |
| `devflow-quality-release` | Release scope and work verification reports | Release readiness; conditional milestone closure assessment | None automatically |
| `devflow-system-knowledge` | Source-backed finding and topic | Durable source-linked project knowledge | None automatically |
| `devflow-system-maintain` | Explicit kit-maintenance request and installed kit | Kit diagnostics | None automatically |

### Lightweight implementation route and canonical task authority

A bounded small fix can enter `devflow-development-implement` without creating `implementation-tasks.yaml` **only** when an existing authoritative scoped task decision supplies objective/AC, permitted paths and exclusions, validation strategy, expected results and stop conditions, and the user explicitly authorizes implementation. Missing acceptance, security, regression or evidence obligations are not waived. If a structured plan is applicable or already canonical, its YAML is required and its protected fields/lifecycle must be respected. Without YAML, implementation records the actual code diff and test evidence in the existing work/evidence destination; it does not invent a second runtime ledger.

`devflow-development-tasks` owns task-plan fields, `devflow-development-implement` owns execution fields, `devflow-quality-verify` owns verification fields, and the authorized human owns approvals. Quality-release recommendations do not replace verification, external release authorization or milestone closure approval.

### Entry and handoff decisions

1. Establish the selected manually invoked skill, bounded work identity and expected project authority. The suggested next skill in the previous handoff is never authorization.
2. Inspect **required** inputs, determine the applicability of **conditional** inputs, and retrieve optional evidence only when useful. Track source version/dirty state and blockers.
3. If material required evidence is absent, stale, contradictory or unapproved, report `BLOCKED` or `PARTIAL` rather than silently promoting a starter, an old PASS or a generated plan to approval.
4. Produce only owned output and link actual checks. Preserve upstream IDs/decisions; if an input is invalidated, report impact to its owner instead of rewriting it from a downstream skill.
5. Handoff exact path, work ID, source revisions, evidence status, blockers and a *suggestion* for the next separate invocation.

The default routing is in [workflow overview](../workflows/workflow-overview.md), [skill selection](../user-guide/skill-selection.md), and the normative [manual handoff contract](../../shared/workflow-and-handoffs.md).

## Work item preflight and user control

The read-only `workflow preflight` combines canonical artifact structure checks, explicit source fingerprints, and optional impact analysis as a developer convenience. It is not an orchestration stage and does not replace any skill contract. Preflight distinguishes missing artifacts with valid declared omissions from missing artifacts requiring review; both remain absent, not completed. Results must retain `tests_executed=false`, `approval=NOT_EVALUATED`, `state_mutated=false`, and `next_skill_auto_invoked=false`. A reviewer evaluates applicability and source completeness, then explicitly invokes the relevant skill. Rejected or incomplete evidence must not be reported as tested, verified or approved. For high-risk changes, the tool always indicates a separate human/security review dependency.

## Discoverable workflow routes and convergence

`workflow route --profile quick|standard|high-risk|full` returns an ordered set of manually selectable skills. Quick recommends specify, implement, verify; standard and high-risk include design, tests and tasks; full adds product foundation, architecture, planning and release. An explicit risk flag escalates quick/standard to high-risk. The command does not infer risk from the repository. The user/host selects the route, resolves dependencies and records omission decisions using the existing stage-applicability contract. For high-risk work, seek applicable security, data, compatibility and independent approval evidence. Full includes that extra review when risk flags are present. Optional architecture decisions and milestone coordination are invoked separately as applicable, not mandatory output of every full route.

At stage boundaries, `workflow converge --work-id WORK_ID` combines artifact, declared consistency and requirement-delta diagnostics. Missing stages are meaningful progress findings, not always defects. A structurally checked result is not work readiness, a test run, or release approval. Correct upstream conflicts in their owner's scope; never let convergence rewrite plans or verification history.
