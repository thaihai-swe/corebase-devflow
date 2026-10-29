# CoreBase DevFlow — Complete Practical Guide for Universal Agent Harness

> **Scope:** This is a prompt collection and proposed pilot plan for a separate example project. It preserves reusable skill prompts, but it does not prove that the example repository, milestone status, ZIP, or host integration was checked. Current DevFlow installs Markdown skills only. The host and project tools perform file access, command execution, state tracking, and approval.

We will use Universal Agent Harness as our first real software engineering project managed by CoreBase DevFlow.

The goal is to demonstrate that DevFlow can support the entire software development lifecycle: understanding an existing product, validating requirements and architecture, organizing milestones, producing detailed feature specifications, creating technical designs, implementing code, verifying evidence, and preparing releases.

Before using these prompts, confirm that the installed package contains the expected 16 skills and that the host can discover them. This guide does not verify a ZIP archive.

## 1. Our example scenario

Assume the following project situation:

| Item | Value |
| --- | --- |
| Project | Universal Agent Harness |
| Completed milestones | M0–M3 |
| Completed-milestone status | Assumed complete; evidence still needs verification |
| Current milestone | M4 — Secure Tool Execution |
| Selected development step | M4-S01 — Tool Descriptor & Registration |
| Development goal | From specification to accepted code |

We will use the existing Universal Agent Harness product documentation, requirements, architecture and technical designs rather than generating another competing set of documents.

Our focus is to show which DevFlow skill runs, which prompt you send, what it produces, and when to move to the next skill.

## 2. Complete workflow map

```text
Universal Agent Harness Repository
├── Product · Requirements · Architecture · Existing Code · Milestone Plan
├── Phase A — Project Onboarding
│   ├── devflow-product-init
│   ├── devflow-product-discover
│   ├── devflow-product-define
│   └── devflow-architecture-design
├── Phase B — Milestone Planning
│   ├── devflow-planning-roadmap
│   └── devflow-planning-milestone
├── Phase C — M4-S01 Feature Delivery
│   ├── devflow-engineering-specify
│   ├── devflow-engineering-design
│   ├── devflow-engineering-tests
│   ├── devflow-development-tasks
│   ├── devflow-development-implement
│   └── devflow-quality-verify
├── Repeat for M4-S02 through M4-S05
└── Phase D — devflow-quality-release
```

Run `devflow-quality-release` only when the intended release scope is ready.

The other three skills—`devflow-architecture-decision`, `devflow-system-knowledge` and `devflow-system-maintain`—are invoked when their specific responsibilities are needed.

## 3. How to start

First extract the DevFlow package and install its skills into your supported AI coding host, using the instructions included with the repository.

**Download CoreBase DevFlow**

Then open Universal Agent Harness as the working repository in your AI coding environment.

The prompts below assume the AI coding assistant can access the project files and the relevant DevFlow skill instructions. A skill name in a prompt is not necessarily a terminal command; its activation depends on the host.

For our example, give the agent this overarching instruction once.

### Reusable project instruction

```text
You are working on Universal Agent Harness using the CoreBase DevFlow engineering skills.

Treat existing approved product requirements, architecture decisions, technical designs and milestone documentation as authoritative.

We are assuming M0–M3 are complete and intend to begin M4 — Secure Tool Execution, starting with M4-S01 — Tool Descriptor & Registration. Verify existing acceptance evidence before treating prior milestones as complete.

Rules:
1. Inspect relevant repository files before making claims.
2. Reuse canonical documentation and existing requirement identifiers.
3. Distinguish approved decisions, existing implementation, proposals and unknowns.
4. Do not skip required specifications, reviews or verification.
5. Do not generate code until we explicitly begin implementation.
6. Record requirements, design, tasks, tests, source references and evidence.
7. Report blockers or missing context explicitly.
8. Do not claim PASS for tests that were not executed.
9. Do not overwrite existing documents without checking their contents.
10. Use the selected DevFlow skill for each stage and state its output and handoff.
```

> **Copy project instruction**

## 4. Copy-ready prompts for all 16 DevFlow skills

## Phase A — Understand and establish the project

These skills help DevFlow understand Universal Agent Harness before implementation begins.

### Skill 01 — `devflow-product-init`

Initialize DevFlow in the existing project without overwriting documents.

Use the devflow-product-init skill for the existing Universal Agent Harness repository. This is an existing product, not a new project. Inspect its structure, product documents, requirements, architecture, designs, milestones, source code and tests. Identify canonical documents, duplicates, missing references and the current implementation state. Establish the DevFlow project context without deleting, moving or overwriting existing files. Report the repository profile, prerequisite gaps, and the recommended next skill.

Expected output: Repository profile, authoritative document map, detected source modules and onboarding blockers.

### Skill 02 — `devflow-product-discover`

Investigate the real implementation and documentation baseline.

Use devflow-product-discover to analyze Universal Agent Harness as an existing Python AI agent execution SDK. Identify the kernel, model provider contracts, tool execution, run state, events, cancellation, optional platform services and evaluation boundaries. Compare documented requirements with actual code and tests. Determine what is implemented, designed only, missing or inconsistent. Verify whether M0–M3 have acceptance evidence and assess M4 readiness. Include exact source paths, findings, uncertainties and blocking issues. Do not change requirements or architecture during discovery.

Expected output: Source-grounded discovery report, gap analysis and risk register.

### Skill 03 — `devflow-product-define`

Reconcile product requirements without replacing approved scope.

Use devflow-product-define to review Universal Agent Harness product vision, scope, PRD, SRS, functional requirements and non-functional requirements. Preserve the product's purpose as a model-agnostic agent execution SDK, with a minimal kernel and optional platform capabilities. Do not add built-in subagent orchestration or a managed agent profile registry. Check that M4 Secure Tool Execution requirements are represented and consistent with the existing security model. Identify gaps and propose only necessary amendments, preserving existing requirement IDs. Mark every amendment as proposed until approved.

Expected output: Reviewed product definition and PRD/SRS change proposal.

### Skill 04 — `devflow-architecture-design`

Validate system-level architecture and M4 boundaries.

Use devflow-architecture-design to review the approved Universal Agent Harness architecture. Verify the boundaries between agent-harness-core, agent-harness-extensions and agent-harness-evals, the kernel components and the optional platform services. Focus on M4 tool registration, mandatory authorization, tool dispatch and execution without violating the model-agnostic kernel design. Check dependency direction, trusted principal binding, tool policy gate placement, run lifecycle integration and typed events. Reuse existing architecture diagrams and decisions. Propose necessary changes with rationale and impact; do not silently replace approved architectural contracts.

Expected output: Architecture review and any proposed architectural amendments.

Phase A manual review condition: the project record has a source-grounded baseline. Record unresolved issues that block M4; do not assume them away.

## Phase B — Plan M4 and its development steps

Our prior Universal Agent Harness planning identified these five development steps for Secure Tool Execution:

| Step   | Responsibility                 |
| ------ | ------------------------------ |
| M4-S01 | Tool Descriptor & Registration |
| M4-S02 | Preflight & Principal Binding  |
| M4-S03 | Mandatory Authorization Gate   |
| M4-S04 | Execution & Result Mapping     |
| M4-S05 | Conflict-Aware Dispatch        |

DevFlow must reconcile these names with the current project documents rather than assume they remain unchanged.

### Skill 05 — `devflow-planning-roadmap`

Review the existing M0–M12 roadmap and its dependencies.

Use devflow-planning-roadmap to inspect the existing Universal Agent Harness M0–M12 roadmap. Do not create a new competing roadmap. Verify milestone outcomes, dependencies, sequencing and exit criteria against the product requirements, architecture and current implementation. Focus on whether M4 — Secure Tool Execution can begin after M3 — Run Control & Event Integrity. Identify missing prerequisites, changes needed and impacts on subsequent milestones. Keep the existing milestone identifiers and provide an explicit M4 readiness recommendation.

Expected output: Reconciled milestone roadmap and readiness findings.

### Skill 06 — `devflow-planning-milestone`

Prepare M4-S01 as an independently deliverable development step.

Use devflow-planning-milestone for M4 — Secure Tool Execution. Inspect the existing milestone requirements, roadmap and development-step documents. Verify the planned steps M4-S01 Tool Descriptor & Registration, M4-S02 Preflight & Principal Binding, M4-S03 Mandatory Authorization Gate, M4-S04 Execution & Result Mapping and M4-S05 Conflict-Aware Dispatch against the authoritative repository. For each step identify dependencies, required capabilities, relevant requirements, integration obligations, completion criteria and verification gates. Select M4-S01 as the current development step only if prerequisites are satisfied. Do not implement code or mark M4 complete.

Expected output: M4 requirements, development-step plan, readiness check and acceptance criteria.

Phase B manual review condition: M4-S01 is selected, its parent requirements and prerequisites are known, and its acceptance criteria are defined.

## Phase C — Full development of M4-S01

This is where our DevFlow engineering skills should provide the greatest benefit.

For M4-S01, the previously proposed feature groups are:

| ID | Feature group |
| --- | --- |
| M4-S01-F01 | Tool Descriptor Identity |
| M4-S01-F02 | Input & Output Schemas |
| M4-S01-F03 | Security Metadata |
| M4-S01-F04 | Retry & Concurrency Metadata |
| M4-S01-F05 | Tool Catalog |
| M4-S01-F06 | Run-Scoped Tool Exposure |

These are starting feature groups, not evidence that their full specifications are approved.

### Skill 07 — `devflow-engineering-specify`

Produce implementation-ready detailed feature specifications.

Use devflow-engineering-specify to write the complete detailed feature specifications for Universal Agent Harness M4-S01 — Tool Descriptor & Registration. Start from approved M4 milestone requirements and existing tool/kernel designs. Cover F01 Tool Descriptor Identity, F02 Input/Output Schemas, F03 Security Metadata, F04 Retry & Concurrency Metadata, F05 Tool Catalog and F06 Run-Scoped Tool Exposure, after reconciling these with the repository. For each feature specify purpose, field names and types, required versus optional fields, defaults, validation, invariants, behavioral rules, failure semantics, security constraints, edge cases, NFRs, acceptance criteria and testability. Preserve parent requirement links and unique IDs. Separate normative approved values from proposed values. Do not choose implementation algorithms, write code or self-approve the specification.

Expected output: Approved-ready feature requirements with fields, constraints, invariants and testable acceptance criteria.

### Skill 08 — `devflow-engineering-design`

Convert approved specifications into exact technical contracts.

Use devflow-engineering-design for the approved M4-S01 feature specifications. Inspect current agent-harness-core modules and the approved kernel/platform design. Define the ToolDescriptor data contract, ToolCatalog interface, schema validation boundaries, immutable registration behavior, run-scoped exposure, error types, typed tool identifiers, security metadata, threading/concurrency requirements and compatibility behavior. Provide Python interface signatures and representative pseudocode where useful. Explain dependency direction and how later M4-S02 to M4-S05 components consume the contracts. Evaluate relevant alternatives and identify ADR-worthy decisions. Map each design element to its approved feature requirements. Do not modify code yet.

Expected output: M4-S01 component technical design and reviewed implementation decisions.

### Skill 09 — `devflow-engineering-tests`

Prepare complete verification coverage before implementation.

Use devflow-engineering-tests to design the complete test strategy and test cases for M4-S01. Derive tests from every approved feature requirement and acceptance criterion. Include valid/invalid tool IDs, duplicate registration, malformed input/output schemas, unknown tools, unsafe or incomplete security metadata, catalog immutability, tenant/run scope isolation, concurrency behavior, deterministic error mapping and no-tool regression. Specify test IDs, preconditions, fixtures, actions, expected results and evidence required. Separate tests executable now from later M4 integration tests. Produce a coverage matrix and report any untestable or ambiguous requirements.

Expected output: Traceable unit, integration, negative and security test scenarios.

### Skill 10 — `devflow-development-tasks`

Create developer-ready coding tasks with dependencies.

Use devflow-development-tasks to decompose the approved M4-S01 specifications, technical design and tests into an ordered implementation backlog. Organize tasks by foundation contracts, descriptors, schema validation, catalog registration, security metadata, run-scoped exposure, testing and integration. For each task provide an ID, purpose, target files or modules, prerequisites, requirements covered, expected code changes, associated tests, acceptance criteria and Definition of Done. Identify tasks that can run in parallel and tasks that must be sequential. Do not implement any task yet.

Expected output: Ordered implementation backlog and task-to-test traceability.

### Skill 11 — `devflow-development-implement`

Implement approved tasks and execute the applicable tests.

Use devflow-development-implement to implement Universal Agent Harness M4-S01 using the approved feature specifications, technical design and ordered tasks. Work only within the approved scope and repository boundaries. Implement one bounded task at a time, add corresponding automated tests, run them, and record actual commands and results. Preserve kernel isolation from optional extensions/evals, model-agnostic contracts and security metadata requirements. Do not bypass tests, invent successful outcomes, or silently change normative requirements. If implementation reveals an inconsistency, stop the affected task, document it and route the issue back to the appropriate specification/design skill. Provide a file-change summary, test evidence, remaining tasks and blockers.

Expected output: Actual code changes, executed tests, and implementation evidence.

### Skill 12 — `devflow-quality-verify`

Verify the implementation against requirements and evidence.

Use devflow-quality-verify to independently review the implemented M4-S01 Tool Descriptor & Registration development step. Compare source code against approved feature requirements, technical design, implementation tasks and acceptance criteria. Inspect actual unit/integration/security test execution results, source revision, unresolved failures and coverage gaps. Verify that kernel boundaries are preserved, tools cannot bypass security metadata requirements, catalog rules are enforced and no-tool runs remain functional. Record PASS, FAIL, BLOCKED or NOT_RUN for each applicable check. Do not claim approval from an AI-generated statement or an unexecuted test. Determine whether M4-S01 can be accepted, list outstanding evidence and specify the next development step.

Expected output: Formal M4-S01 verification report and acceptance recommendation.

### M4-S01 handoff example

If `devflow-engineering-specify` creates a requirement:

`M4-S01-F01-R01`: Every tool descriptor must have a valid unique identifier.

Its downstream evidence chain should resemble this:

| Artifact | Example |
| --- | --- |
| Requirement | `M4-S01-F01-R01` |
| Technical design | Descriptor identifier validation |
| Implementation task | Implement descriptor ID checks |
| Test case | Reject duplicate and malformed IDs |
| Execution evidence | Observed test result + source revision |
| Acceptance | Requirement satisfied only with valid evidence |

This is illustrative: the actual accepted identifier contract must come from the project's approved specification.

## Phase D — Supporting skills and release preparation

These four skills are not all mandatory for every feature. They support architecture decisions, knowledge continuity, maintenance and product delivery.

### Skill 13 — `devflow-architecture-decision`

**When to use:** A significant architectural choice needs formal justification.

Use devflow-architecture-decision to determine whether the M4-S01 ToolCatalog immutability model requires a new Architecture Decision Record. Inspect existing ADRs and architecture constraints. Compare relevant alternatives for registration-time mutability, runtime lookup, tool descriptor identity and run-scoped exposure. Document context, decision drivers, alternatives, consequences, security implications, affected contracts and the proposed decision. Do not mark the ADR accepted without authorized review.

### Skill 14 — `devflow-system-knowledge`

**When to use:** After important decisions, discoveries or verified implementation results.

Use devflow-system-knowledge to consolidate verified knowledge from the Universal Agent Harness M4-S01 development work. Record approved descriptor contracts, architectural decisions, important implementation constraints, test findings and reusable engineering lessons. Link each knowledge entry to authoritative sources, tests or ADRs and retain source revision information. Distinguish verified facts from assumptions and proposals. Do not duplicate the normative feature specification or replace it with summarized memory.

### Skill 15 — `devflow-system-maintain`

**When to use:** When checking DevFlow itself or improving how it supports this project.

Use devflow-system-maintain to evaluate CoreBase DevFlow's performance during the Universal Agent Harness M4-S01 workflow. Review skill selection, prerequisite checking, context completeness, document quality, handoffs, traceability, approval handling, test evidence and error recovery. Identify duplicated instructions, unsupported capabilities, confusing templates and inconsistent artifact identifiers. Propose improvements to DevFlow separately from Universal Agent Harness feature changes. Do not modify project requirements or overwrite approved project artifacts.

### Skill 16 — `devflow-quality-release`

**When to use:** After the intended release scope, not merely M4-S01, is complete.

Use devflow-quality-release to evaluate Universal Agent Harness release readiness for the explicitly selected release scope. Inspect the release criteria, completed milestones, approved requirements, regression tests, security reviews, compatibility constraints, packaging, documentation, developer examples and outstanding risks. Verify whether all required evidence is current and complete. Distinguish development-step acceptance, milestone acceptance and product release approval. Produce a release-readiness report with PASS, FAIL, BLOCKED or NOT_RUN findings and a justified go/no-go recommendation. Do not declare the product production-ready because M4-S01 alone has passed.

## 5. Where should DevFlow save the generated artifacts?

For Universal Agent Harness, I recommend keeping the existing canonical project documentation rather than creating a second directory structure just for DevFlow.

The following is the intended output mapping, aligned with DevFlow's canonical artifact model (`artifacts/{work-id}/`) and standard documentation structure.

| DevFlow skill                   | Target documentation / Artifact location                                    |
| ------------------------------- | --------------------------------------------------------------------------- |
| `devflow-product-init`          | Project metadata and discovery references                                   |
| `devflow-product-discover`      | Discovery findings linked from project documentation                        |
| `devflow-product-define`        | `docs/01-product/`, `docs/02-requirements/`                                 |
| `devflow-architecture-design`   | `docs/03-architecture/`                                                    |
| `devflow-planning-roadmap`      | `docs/05-delivery/milestone-roadmap.md`                                     |
| `devflow-planning-milestone`    | `docs/02-requirements/milestone-requirements/`, `docs/05-delivery/development-steps/` |
| `devflow-engineering-specify`   | `artifacts/M04-S01-tool-descriptor/feature-specification.md`                |
| `devflow-engineering-design`    | `artifacts/M04-S01-tool-descriptor/technical-design.md`                     |
| `devflow-engineering-tests`     | `artifacts/M04-S01-tool-descriptor/test-specification.md`                    |
| `devflow-development-tasks`     | `artifacts/M04-S01-tool-descriptor/implementation-tasks.md`                 |
| `devflow-development-implement` | Application source/tests and `artifacts/M04-S01-tool-descriptor/implementation-record.md` |
| `devflow-quality-verify`        | `artifacts/M04-S01-tool-descriptor/verification-report.md` (evidence in `evidence/`) |
| `devflow-quality-release`       | `docs/07-release-operations/release-readiness.md`                           |

These are recommended project destinations. Skills do not create files automatically; the agent must author them in the existing project structure after review. The current package stores no invocation state, source fingerprints, sessions, or evidence indexes.

## 6. When do we move to the next skill?

This is the most important operating discipline.

### Example acceptance flow for M4-S01

1. **Specification ready:** All relevant parent requirements are covered. Behavior and acceptance criteria are unambiguous. Required reviews are complete.
2. **Design ready:** Technical contracts match the approved specification. Architectural conflicts are resolved.
3. **Tests ready:** Requirements have corresponding positive, negative and relevant security scenarios with clear expected outcomes.
4. **Tasks ready:** Coding tasks have owners or execution responsibility, dependencies, requirement links and completion conditions.
5. **Implementation complete:** Code is written. Appropriate tests are executed. Failures are addressed and changes are recorded.
6. **Development step reviewed:** Use the verification skill to compare recorded evidence with the requirements. An authorized project reviewer or CI process decides acceptance.

If a requirement changes after technical design or coding, the agent must manually trace affected artifacts, mark them for review, and rerun relevant checks. The package does not detect dependencies or require revalidation.

## 7. How to complete the entire M4 milestone

After accepting M4-S01, repeat the specification → design → tests → tasks → implement → verify cycle for the remaining steps.

### Prompt for the next development step

The remaining development steps are:

- M4-S02 — Preflight & Principal Binding
- M4-S03 — Mandatory Authorization Gate
- M4-S04 — Execution & Result Mapping
- M4-S05 — Conflict-Aware Dispatch

Use CoreBase DevFlow to prepare Universal Agent Harness M4-S02 — Preflight & Principal Binding. Verify readiness against the approved M4 milestone requirements, prior accepted steps, kernel contracts, security architecture and actual implementation state. Begin with devflow-engineering-specify. Produce implementation-ready feature specifications with traceable acceptance criteria. Then, through separate reviewed handoffs, use devflow-engineering-design, devflow-engineering-tests, devflow-development-tasks, devflow-development-implement and devflow-quality-verify. Do not skip approvals, fabricate evidence or mark this step accepted without completed checks.

> **Copy development-step prompt**

Once all five steps are accepted, use this separate milestone verification prompt:

Use devflow-quality-verify at milestone scope for Universal Agent Harness M4 — Secure Tool Execution. Verify completed M4-S01 through M4-S05 against the approved milestone requirements. Check integrated tool registration, trusted principal binding, mandatory policy authorization, denied/unknown tool behavior, approval and reauthorization, tool execution results, conflict-aware concurrency, typed events, cancellation and no-tool regression. Inspect actual integration, security and regression evidence, not only step completion statuses. Identify any missing tests, stale approvals, unresolved failures or requirement gaps. Produce the milestone acceptance report and an evidence-backed PASS, FAIL or BLOCKED recommendation.

> **Copy milestone verification**

## 8. What success looks like

At the end of this pilot, we should be able to demonstrate not just that Universal Agent Harness has a new Tool Execution capability, but that DevFlow managed the development process coherently.

| Validation area       | Required result                                                      |
| --------------------- | -------------------------------------------------------------------- |
| Project understanding | Correctly identifies the authoritative architecture and requirements |
| Source review | The agent reads relevant M4 sources and records gaps; stale dependencies are checked manually |
| Skill selection       | The agent recommends a relevant skill; the user reviews the choice   |
| Feature specification | Produces sufficiently detailed and testable contracts                |
| Technical design      | Preserves kernel architecture and approved decisions                 |
| Traceability          | Links requirements to designs, tasks, tests and evidence             |
| Implementation        | Produces actual code with relevant tests                             |
| Verification          | Distinguishes executed evidence from unverified claims               |
| Change impact         | The agent manually traces downstream artifacts after a source change |
| Milestone review      | A project reviewer checks integrated evidence, not only documents    |

One important distinction: the prompts are ready to use, but successful end-to-end behavior in a real AI coding host has not yet been independently demonstrated. This pilot is intended to verify those integrations and expose any remaining product gaps.

### My recommendation for your first real use

Do not ask the host to run all 16 skills in one giant prompt. Review each result and handoff before continuing.

Start with `devflow-product-init`, run `devflow-product-discover`, establish the M4-S01 prerequisites, and then execute one skill at a time with a review between major engineering stages.

For your existing Universal Agent Harness, most product-level documents already exist, so the initial product and architecture skills should largely review and reconcile, not regenerate them. The main development effort should occur in the six-skill M4-S01 feature delivery cycle.

Use CoreBase DevFlow as a guided engineering workflow: Markdown prompts plus host tools and project governance, not as an executable harness.
