# Skill Catalogue — 16 DevFlow Engineering Skills

This document catalogs the 16 core engineering skills provided in `skills/`. Each skill defines procedural instructions, triggers, references, quality gates, and output deliverables for AI coding assistants.

---

## 1. Complete Skill Reference Matrix

| Skill | Domain | Activation Trigger | Reads (Project Inputs) | Creates / Updates (Owned Artifact) | Primary Handoff |
|---|---|---|---|---|---|
| [`devflow-product-init`](../../skills/devflow-product-init/SKILL.md) | Product | Workspace bootstrap or repo onboarding | Repository structure, project metadata | `docs/00-project/`, `AGENTS.md`, `.devflow/project.json` | Discover / Specify |
| [`devflow-product-discover`](../../skills/devflow-product-discover/SKILL.md) | Product | Inspecting existing code and baseline | Codebase, existing tests, git history | `docs/01-product/discovery-report.md` | Define / Specify |
| [`devflow-product-define`](../../skills/devflow-product-define/SKILL.md) | Product | Defining goals, user journeys, and PRD | Discovery report, stakeholder inputs | `docs/01-product/product-requirements.md` | Architecture / Specify |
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

1. **Progressive Disclosure**: Each skill loads its own `SKILL.md` entry point first, then selectively loads files from `references/`, `templates/`, and `examples/` only when needed.
2. **Context Compilation**: When invoked via `python -m specharness compile --task <ID> --skill <SKILL>`, only relevant mandatory and ranked optional sources are provided to the agent within the declared context budget.
3. **Template Ownership**: Exactly one skill owns each artifact template. Deliverables are placed in project `docs/` for systemic documentation or `artifacts/{work-id}/` for unit-level delivery.
