# Skill Catalogue — 16 DevFlow Engineering Skills

This document catalogs the 16 core engineering skills provided in `skills/`. Each skill defines procedural instructions, triggers, references, quality gates, and output deliverables for AI coding assistants.

---

## 1. Complete Skill Reference Matrix

| Skill | Domain | Activation Trigger | Reads (Project Inputs) | Creates / Updates (Owned Artifact) | Primary Handoff |
|---|---|---|---|---|---|
| [`devflow-product-init`](../../skills/devflow-product-init/SKILL.md) | Product | Workspace bootstrap or repo onboarding | Repository structure, project metadata | `docs/PROJECT_PROFILE.md`; optional scaffolding through workspace commands | Discover / Specify |
| [`devflow-product-discover`](../../skills/devflow-product-discover/SKILL.md) | Product | Inspecting existing code and baseline | Codebase, existing tests, git history | `docs/01-product/discovery.md` | Define / Specify |
| [`devflow-product-define`](../../skills/devflow-product-define/SKILL.md) | Product | Defining goals, user journeys, and PRD | Discovery report, stakeholder inputs | `docs/01-product/product-definition.md` and `docs/02-requirements/software-requirements.md` | Architecture |
| [`devflow-architecture-design`](../../skills/devflow-architecture-design/SKILL.md) | Architecture | Defining system structure, boundaries, and data flows | Requirements, existing code, ADRs | `docs/03-architecture/architecture-overview.md` | Roadmap / Design |
| [`devflow-architecture-decision`](../../skills/devflow-architecture-decision/SKILL.md) | Architecture | Architectural options or tradeoffs | Architecture docs, constraints, alternatives | `docs/03-architecture/decisions/{id}.md` (ADR) | Design / Architecture |
| [`devflow-planning-roadmap`](../../skills/devflow-planning-roadmap/SKILL.md) | Planning | Sequencing release outcomes and milestones | Product requirements, architecture | `docs/05-delivery/roadmap.md` | Milestone / Specify |
| [`devflow-planning-milestone`](../../skills/devflow-planning-milestone/SKILL.md) | Planning | Decomposing a milestone into steps | Roadmap, requirements, component design | `docs/05-delivery/development-steps/` | Specify |
| [`devflow-engineering-specify`](../../skills/devflow-engineering-specify/SKILL.md) | Engineering | Defining functional contracts and ACs | Feature idea, requirements, code | `artifacts/{work-id}/feature-specification.md` | Design |
| [`devflow-engineering-design`](../../skills/devflow-engineering-design/SKILL.md) | Engineering | Converting specification into code contracts | Feature specification, architecture, code | `artifacts/{work-id}/technical-design.md` | Tests |
| [`devflow-engineering-tests`](../../skills/devflow-engineering-tests/SKILL.md) | Engineering | Planning verification before code changes | Acceptance criteria, technical design | `artifacts/{work-id}/test-specification.md` | Tasks |
| [`devflow-development-tasks`](../../skills/devflow-development-tasks/SKILL.md) | Development | Breaking design and tests into tasks | Technical design, test specification | `artifacts/{work-id}/implementation-tasks.md` | Implement |
| [`devflow-development-implement`](../../skills/devflow-development-implement/SKILL.md) | Development | Writing code, running tests, recording evidence | Approved tasks, design, current code | Source code + `artifacts/{work-id}/implementation-record.md` | Verify |
| [`devflow-quality-verify`](../../skills/devflow-quality-verify/SKILL.md) | Quality | Validating observed evidence against gates | Executed test logs, code diff, review records | `artifacts/{work-id}/verification-report.md` | Release / Next Step |
| [`devflow-quality-release`](../../skills/devflow-quality-release/SKILL.md) | Quality | Assessing release readiness from evidence | Accepted milestone gates, CI logs, package | `docs/07-release-operations/release-readiness.md` | Release Operator |
| [`devflow-system-knowledge`](../../skills/devflow-system-knowledge/SKILL.md) | System | Capturing durable project insights | Verified findings, decisions, lessons | `docs/00-project/memory/` | Relevant Skill |
| [`devflow-system-maintain`](../../skills/devflow-system-maintain/SKILL.md) | System | Auditing skill naming, consistency, portability | Skill packages, configs, manifests | Diagnostic report & repair recommendations | Maintainer |

---

## 2. Capability Domains

### Product Domain
- **`devflow-product-init`**: Bootstraps the project workspace, verifies repository orientation, and creates starter scaffolds (`docs/00-project/`). Never overwrites existing project documentation.
- **`devflow-product-discover`**: Inspects actual code, tests, and configuration before modification. Produces an objective gap analysis comparing claims with code reality.
- **`devflow-product-define`**: Establishes problem statement, target audience, user journeys, functional and non-functional requirements, and measurable acceptance criteria.

### Architecture Domain
- **`devflow-architecture-design`**: Formulates component architecture, trust boundaries, module relationships, and Mermaid visual diagrams.
- **`devflow-architecture-decision`**: Formulates ADRs using standard context, options evaluated, rationale, consequences, and compliance checks.

### Planning Domain
- **`devflow-planning-roadmap`**: Sequences deliverable milestones (`M01`, `M02`, ...), defines exit criteria, and maps dependency order.
- **`devflow-planning-milestone`**: Breaks down a milestone into ordered, bounded development steps (`M01-S01`, `M01-S02`, ...) with explicit prerequisites and readiness gates.

### Engineering Domain
- **`devflow-engineering-specify`**: Defines detailed behavior, schemas, edge cases, error modes, and Gherkin-style acceptance criteria for an individual feature or development step. Writes to `artifacts/{work-id}/feature-specification.md`.
- **`devflow-engineering-design`**: Defines exact component interfaces, class/data signatures, dependency injection, and data persistence contracts for the specified unit of work. Writes to `artifacts/{work-id}/technical-design.md`.
- **`devflow-engineering-tests`**: Derives test scenarios from every acceptance criterion. Includes positive, negative, boundary, security, and regression tests. Writes to `artifacts/{work-id}/test-specification.md`.

### Development Domain
- **`devflow-development-tasks`**: Organizes tasks into an ordered, test-linked checklist or backlog. Identifies tasks eligible for parallel execution versus sequential dependencies. Writes to `artifacts/{work-id}/implementation-tasks.md`.
- **`devflow-development-implement`**: Implements code and tests incrementally. Runs local tests through the host shell and records executed commands and outputs. Writes to `artifacts/{work-id}/implementation-record.md`.

### Quality Domain
- **`devflow-quality-verify`**: Audits collected evidence against declared acceptance criteria. Classifies each check as `PASS`, `FAIL`, `BLOCKED`, or `NOT_RUN`. Never manufactures evidence. Writes to `artifacts/{work-id}/verification-report.md`.
- **`devflow-quality-release`**: Evaluates whole-project release readiness, packaging, security posture, and migration guides before distribution. Writes to `docs/07-release-operations/release-readiness.md`.

### System Domain
- **`devflow-system-knowledge`**: Records verified project learnings, architectural insights, and domain knowledge under `docs/00-project/memory/`. Requires source links and dates.
- **`devflow-system-maintain`**: Self-checks the DevFlow installation, skill contracts, and manifest checksums. Ensures no drift between skills and operational standards.

---

## 3. Skill Integration Model

1. **Progressive Disclosure**: Each skill loads its own `SKILL.md` entry point first, then selectively loads files from `references/` and `templates/` only when needed.
2. **Context Compilation**: When invoked via `python -m specharness compile --task <ID> --skill <SKILL>`, only relevant mandatory and ranked optional sources are provided to the agent within the declared context budget.
3. **Template Ownership**: Exactly one skill owns each artifact template. Deliverables are placed in project `docs/` for systemic documentation or `artifacts/{work-id}/` for unit-level delivery.

New tasks use all six delivery stages. Runtime entry and exit validate prerequisites, output structure, ownership, and permitted handoffs. Specification and design need recorded artifact reviews. Supporting skills do not advance the delivery state. See the [runtime workflow](runtime-workflow.md).

## 4. How to read the execution matrices

These matrices answer four questions for every skill: what step runs, what the AI reads, how it receives that information, and what it produces.

The step detail describes the skill procedure. The runtime does not schedule each row or judge its reasoning. The host or agent performs the procedure. Runtime contracts come from [routes.py](../../specharness/routes.py), [skill_lifecycle.py](../../specharness/skill_lifecycle.py), and [artifacts.py](../../specharness/artifacts.py). Current per-skill method and output shape live in each skill folder.

| Delivery method | What we give the AI | How we give it |
|---|---|---|
| Skill file read | `SKILL.md`, `references/procedure.md`, `references/quality-checklist.md`, the local template | Host skill loading or the agent's file-reading tool |
| Context pack | Selected sources, registered artifacts, rules, and applicable findings | Agent runs `skill-begin` for a strict task, or `compile`; CLI tool output contains text |
| Direct project file read | Relevant code, tests, configuration, or documents outside the pack | Agent's file/search tools; paths come from the task, plan, pack, or investigation |
| Runtime result | Check output, approval records, current gate, coverage, session status | Agent runs the applicable CLI command and reads its tool result |
| User input | Intent, priorities, constraints, unresolved product decisions | User's prompt and answers |

All skills first read their own instruction file. They load the procedure and template when needed and use the checklist before handoff. Those files are separate from the compiler's budget. The following tables concentrate on additional project input.

Project documents in a table are required reading when relevant. They are not all mandatory default compiler sources. Register required project sources for predictable selection. Direct file reads can fill other information needs. An unconfigured project does not have a hidden architecture or domain-memory route.

`skill-begin` prepares context automatically only for a strict task target. Legacy tasks and artifact targets need a separate `compile` call if context is wanted. The AI can run these commands itself. The CLI does not call the model. See [context and memory](context-and-memory.md) for delivery, acknowledgment, and host limits.

## 5. Six delivery skills in detail

All paths below use `artifacts/{work-id}/` unless stated otherwise. Each strict stage requires completion snapshots from all earlier stages. Specification and design also require current reviews before downstream work.

### 5.1 devflow-engineering-specify

Question answered: What behavior must the feature provide?

| Step | What AI reads | How we give it | Output |
|---|---|---|---|
| 1. Establish scope | User request and registered request source | User prompt; required source in the context pack | Selected actors, goals, boundaries, exclusions |
| 2. Establish current behavior | Existing contracts, relevant parent requirements, affected code | Registered/routed documents and direct file reads | Observed facts separated from proposed changes |
| 3. Define behavior | Inputs, states, permissions, errors, recovery, constraints | Investigation results and user decisions | Stable FR/NFR IDs and observable acceptance criteria |
| 4. Author | Specification template and checklist | Skill-local file reads | `feature-specification.md` |
| 5. Register and finish | Invocation ID, artifact registration result | CLI results for `artifact-register` and `skill-finish` | Completed specification stage; task in `SPEC_REVIEW` |
| 6. Review | Current specification and request sources | Reviewer file reads; `approve --stage spec --artifact …`, then `transition` | `SPEC_APPROVED`, if current review checks pass |

Entry requires `SELECTED` or `SPECIFYING` and a registered required request source. The runtime checks required headings for scope, acceptance criteria, and source/review information. It does not determine whether the criteria are sufficient. Next delivery skill: engineering design.

### 5.2 devflow-engineering-design

Question answered: How will the approved behavior fit the existing system?

| Step | What AI reads | How we give it | Output |
|---|---|---|---|
| 1. Check the contract | Current approved specification and review | Required artifact in pack; review prerequisite checks | Design boundary and fixed requirements |
| 2. Trace the system | Architecture, decisions, callers, data flow, current interfaces | Registered/routed docs; direct code reads | Reuse points and affected components |
| 3. Design | Schemas, ownership, failure handling, security, test seams | Existing contracts and evaluated options | Proposed interfaces and requirement mapping |
| 4. Author | Technical-design template and checklist | Skill-local file reads | `technical-design.md` |
| 5. Register and finish | Output ownership and invocation | CLI registration and finish results | Task in `DESIGN_REVIEW` |
| 6. Review | Current design and relevant source baselines | `approve --stage design --artifact …`, then `transition` | `DESIGN_APPROVED`, if review checks pass |

Entry requires `SPEC_APPROVED` or `DESIGNING`. Material architecture choices can require an ADR. A requirement conflict returns to specification review. Required design headings cover the approved feature, data/control flow, and trust boundaries. Next delivery skill: engineering tests.

### 5.3 devflow-engineering-tests

Question answered: What observations will establish that the behavior works?

| Step | What AI reads | How we give it | Output |
|---|---|---|---|
| 1. Map criteria | Approved specification and design | Required artifacts in pack | Acceptance-criterion coverage table |
| 2. Design scenarios | Existing tests, fixtures, conventions, public interfaces | Direct test/config reads; routed project rules | Positive, negative, boundary, integration, and applicable security/failure cases |
| 3. Define execution | Available commands and relevant implementation/test/config inputs | File inspection and user-confirmed project commands | Planned commands, input patterns, deterministic data, expected assertions |
| 4. Author and finish | Test template and checklist | Skill files; artifact registration and finish | `test-specification.md`; task in `TEST_PLANNED` |

Entry requires `DESIGN_APPROVED`. Output is a plan. It is not executed evidence. Required headings cover criterion coverage, explicit scenarios, and execution/evidence contracts. Next delivery skill: development tasks.

### 5.4 devflow-development-tasks

Question answered: In what order can we implement and check the approved design?

| Step | What AI reads | How we give it | Output |
|---|---|---|---|
| 1. Bound the work | Specification, design, test specification | Required artifacts in pack | Work units tied to requirement and test IDs |
| 2. Order the work | Component dependencies and existing implementation | Design plus direct source reads | Ordered tasks and explicit blockers |
| 3. Define completion | Planned checks, input patterns, expected behavior | Test specification and project check information | Validation and completion condition per task |
| 4. Author and finish | Task-plan template and checklist | Skill files; artifact registration and finish | `implementation-tasks.md`; task in `TASKS_READY` |

Entry requires `TEST_PLANNED`. Task decomposition is an AI procedure. The runtime does not parse this document into an automatic task scheduler. Explicit coverage registration is optional and advisory. Next delivery skill: development implement.

### 5.5 devflow-development-implement

Question answered: Can we implement the planned change and provide actual evidence?

| Step | What AI reads | How we give it | Output |
|---|---|---|---|
| 1. Choose ready work | Specification, design, tests, ordered task plan | Four required artifacts in pack | Selected task with known dependencies |
| 2. Inspect or reproduce | Current code and tests; observed defect when applicable | Direct file reads and host tool results | Concrete change boundary and failure observation |
| 3. Declare checks | Exact argv and code/test/config patterns | `confirm-check`; task provider inputs when applicable | Recorded verification configuration |
| 4. Implement and check | Selected task, relevant files, actual check output | Host edit tools; `run-check` or task-scoped `provider-run` | Code/tests and recorded run IDs/results |
| 5. Review and checkpoint | Code diff, failures, pending tasks | Host diff tools and `session-checkpoint` | Progress, blockers, decisions, next action |
| 6. Author and finish | Implementation-record template and actual results | Skill files; artifact registration and finish | `implementation-record.md`; task in `VERIFYING` |

Entry requires `TASKS_READY` or `IMPLEMENTING`. The command must match confirmed configuration when confirmation is required. Strict evidence requires declared input patterns. Completing this stage does not itself prove checks pass; the final gate evaluates them. Contract conflicts need review. Next delivery skill: quality verify.

### 5.6 devflow-quality-verify

Question answered: Does current evidence support acceptance of the current change?

| Step | What AI reads | How we give it | Output |
|---|---|---|---|
| 1. Fix the evaluated set | Five earlier documents and current evidence summary | Required artifacts in pack; `skill-begin` evidence summary | Reviewed revision/environment and check-run set |
| 2. Evaluate | Acceptance criteria, code diff, test results, review records | Direct code/diff reads; recorded execution output | PASS, FAIL, BLOCKED, or NOT_RUN per evaluated criterion |
| 3. Inspect coverage | Explicit trace records and evidence freshness | `coverage` result | Advisory missing links or stale definitions |
| 4. Author and finish | Verification template, checklist, observed results | Skill files; artifact registration and finish | `verification-report.md`; verify stage complete, state still `VERIFYING` |
| 5. Decide acceptance | All stage snapshots, current reviews and evidence | `gate`; separate `accept` operation | `ACCEPTED` only when the gate passes |

Entry requires `VERIFYING`. New evidence during or after this review invalidates its evidence snapshot. Start a new verification invocation. Required report headings cover the evaluated environment, actual execution summary, and gate decision/reviewer/date. The report does not authenticate its reviewer.

## 6. Supporting skills in detail

These ten skills do not advance strict delivery state. On a strict task, READY completion still checks their declared output types and ownership. A project can use these procedures before a delivery task exists. In that case, the agent reads project files directly; a runtime invocation requires an existing task or artifact target.

### 6.1 devflow-product-init

| Step | What AI reads | How we give it | Output |
|---|---|---|---|
| 1. Orient | Repository tree, existing instructions, stack markers | Host file and search tools | Detected project facts and missing information |
| 2. Plan onboarding | Existing docs and workspace plan | Direct reads; `workspace-plan` when used | Proposed additions and preserved project files |
| 3. Tailor | User policy decisions and current project conventions | User answers and existing docs; `workspace-apply` only when adopted | Project profile and any authorized missing scaffolds |
| 4. Record and hand off | Profile template/checklist, observed results | Skill files; register `project_profile` | `docs/PROJECT_PROFILE.md` |

The registered skill output is the project profile. The CLI workspace operation owns scaffold mechanics. The skill does not infer approved requirements from starter documents.

### 6.2 devflow-product-discover

| Step | What AI reads | How we give it | Output |
|---|---|---|---|
| 1. Frame the investigation | User question, scope, current project context | User prompt and available pack | Investigation boundary |
| 2. Gather observations | Code, tests, configuration, relevant history and behavior | Host read/search tools and actual command output | Source-linked findings |
| 3. Separate uncertainty | Observations, hypotheses, conflicting docs | Collected evidence and user answers | Risks, unknowns, recommended next action |
| 4. Record | Discovery template/checklist | Skill files; register `discovery_report` | `docs/01-product/discovery.md` |

### 6.3 devflow-product-define

| Step | What AI reads | How we give it | Output |
|---|---|---|---|
| 1. Identify needs | Stakeholder input, discovery, existing product sources | User prompt; registered sources or direct reads | Problem, users, goals, scope |
| 2. Define requirements | Product constraints, user journeys, approved decisions | Project documents and user decisions | Functional/nonfunctional requirements and open questions |
| 3. Record | Product template/checklist | Skill files; register both output types | `docs/01-product/product-definition.md` and `docs/02-requirements/software-requirements.md` |

The runtime contract expects both `product_definition` and `software_requirements` for a strict READY exit. One combined template does not remove the two declared artifact requirements. Existing project paths can be registered explicitly.

### 6.4 devflow-architecture-design

| Step | What AI reads | How we give it | Output |
|---|---|---|---|
| 1. Establish constraints | Requirements, quality attributes, current architecture/ADRs | Project sources and direct reads | Architectural boundaries and fixed decisions |
| 2. Map the system | Components, data flow, trust zones, deployment facts | Code/config inspection and approved documents | Component and responsibility model |
| 3. Record | Architecture template/checklist | Skill files; register `system_architecture` | `docs/03-architecture/architecture-overview.md` |

### 6.5 devflow-planning-roadmap

| Step | What AI reads | How we give it | Output |
|---|---|---|---|
| 1. Gather outcomes | Product requirements, architecture, release constraints | Project sources and user priorities | Capability groups and constraints |
| 2. Sequence | Dependencies, risk, independently checkable outcomes | Architecture and scope decisions | Ordered milestones with exit conditions |
| 3. Record | Roadmap template/checklist | Skill files; register `roadmap` | `docs/05-delivery/roadmap.md` |

### 6.6 devflow-planning-milestone

| Step | What AI reads | How we give it | Output |
|---|---|---|---|
| 1. Select milestone | Roadmap and parent requirements | User selection and project sources | Milestone scope and prerequisites |
| 2. Derive steps | Architecture, feature inventory, integration needs | Relevant project documents and code observations | Bounded steps and integration acceptance |
| 3. Record | Milestone template/checklist | Skill files; register both output types | Milestone requirements plus a development-step document |

Defaults are `docs/02-requirements/milestone-requirements/{id}.md` and `docs/05-delivery/development-steps/{milestone}/{step}.md`. Register `development_step` with the milestone via `--parent`. These documents do not replace feature specification detail.

### 6.7 devflow-architecture-decision

| Step | What AI reads | How we give it | Output |
|---|---|---|---|
| 1. State decision | Requirements, architecture, constraints, current decisions | Project sources and user decision scope | Decision context |
| 2. Compare options | Viable approaches and their evidence | Code/research observations, approved constraints | Tradeoffs, consequences, recommendation |
| 3. Record | Decision template/checklist and review authority | Skill files; register `architecture_decision` | `docs/03-architecture/decisions/{id}.md` |

Do not rewrite approved decision history as if the old decision never existed. The document can propose a decision. Runtime registration does not approve it.

### 6.8 devflow-system-knowledge

| Step | What AI reads | How we give it | Output |
|---|---|---|---|
| 1. Select a finding | Source-backed observations and existing memory | Project docs, recorded evidence, `recall` when applicable | Candidate reusable finding |
| 2. Review | Source revision, confidence, scope, review trigger | Direct source reads and user judgment where needed | Evidence-backed statement with limits |
| 3. Record | Knowledge template/checklist | Skill files; register `project_memory`; optionally `remember` | `docs/00-project/memory/{id}.md` and optional keyed finding |

The Markdown document and the `knowledge` JSON record are distinct. The runtime does not promote or compact lessons automatically.

### 6.9 devflow-system-maintain

| Step | What AI reads | How we give it | Output |
|---|---|---|---|
| 1. Bound the audit | Reported issue, skills, routes, shared/runtime contracts | User scope and direct package/config reads | Audit boundary |
| 2. Diagnose | Available health, link, and regression results | Maintainer tools and existing check output | Observed drift and unverified areas |
| 3. Record | Diagnostics template/checklist | Skill files; register `harness_diagnostics` | `artifacts/{id}/harness-diagnostics.md` |

Contract and behavior audits are agent or maintainer work. This guide does not add installation, upgrade, or migration verification to the current work scope.

### 6.10 devflow-quality-release

| Step | What AI reads | How we give it | Output |
|---|---|---|---|
| 1. Select release scope | Milestone acceptance, feature verification reports, release constraints | Project docs and actual CI/package evidence, when available | Evaluated scope and evidence gaps |
| 2. Assess readiness | Compatibility, operations, documentation, rollback risks | Current project sources and authorized check results | Readiness findings and unresolved risks |
| 3. Record | Release template/checklist | Skill files; register `release_readiness` | `docs/07-release-operations/release-readiness.md` |

The skill writes an assessment. It does not publish a release or authorize deployment. Installation/upgrade/migration verification remains excluded from the current implementation validation.

## 7. Runtime stage and handoff reference

Names in this table omit the `devflow-` prefix. Actual CLI skill and handoff arguments need that prefix. The first catalogue table describes typical next owners. This table states the runtime's accepted explicit handoffs for strict READY completion.

| Skill | Entry state → READY exit state | Declared output type(s) | Allowed explicit handoff |
|---|---|---|---|
| engineering-specify | SELECTED/SPECIFYING → SPEC_REVIEW | feature_specification | engineering-design |
| engineering-design | SPEC_APPROVED/DESIGNING → DESIGN_REVIEW | technical_design | engineering-tests |
| engineering-tests | DESIGN_APPROVED → TEST_PLANNED | test_specification | development-tasks |
| development-tasks | TEST_PLANNED → TASKS_READY | implementation_tasks | development-implement |
| development-implement | TASKS_READY/IMPLEMENTING → VERIFYING | implementation_record | quality-verify |
| quality-verify | VERIFYING → VERIFYING | verification_report | quality-release, system-knowledge |
| product-init | No delivery-state advance | project_profile | product-discover, product-define, engineering-specify |
| product-discover | No delivery-state advance | discovery_report | product-define, engineering-specify |
| product-define | No delivery-state advance | product_definition, software_requirements | architecture-design |
| architecture-design | No delivery-state advance | system_architecture | planning-roadmap, engineering-specify |
| planning-roadmap | No delivery-state advance | roadmap | planning-milestone |
| planning-milestone | No delivery-state advance | milestone_requirements, development_step | engineering-specify |
| architecture-decision | No delivery-state advance | architecture_decision | engineering-design |
| system-knowledge | No delivery-state advance | project_memory | system-maintain |
| system-maintain | No delivery-state advance | harness_diagnostics | None |
| quality-release | No delivery-state advance | release_readiness | system-knowledge |

Omitting `--handoff` is allowed. An explicit strict handoff must match the table. A handoff is a recorded next owner. It does not launch the next skill.

## 8. Readiness, output, and acceptance are different

| Result | What it establishes | What it does not establish |
|---|---|---|
| Context READY | Required selected input checks passed | Every relevant fact is known or understood |
| Invocation READY | Registered output and strict exit checks passed | A human approved the content |
| Artifact APPROVED | A review record covers the current named artifact | Reviewer identity is authenticated |
| Check PASS | The declared runner returned success against captured inputs | The check covers every possible defect |
| Gate PASS | Current declared acceptance conditions passed | Production behavior or host integration was tested |
| ACCEPTED | Gate passed and acceptance was recorded | Release publication or deployment occurred |

See the [runtime workflow](runtime-workflow.md) for a complete command sequence. See [context costs](context-cost.md) for measured skill-resource sizes and an acknowledgment example.
