# Which skill updates which file?

Find a path below to identify the responsible skill. For inputs, use the [reading matrix](../../shared/policies/skill-document-matrix.md). Reading a file does not authorize changing it. These are contract defaults, not automatic writes, a history of actual edits or a sequence of skills. Respect existing project equivalents and the selected skill’s procedure.

## Project knowledge

| File | Responsible skill | Scope |
|---|---|---|
| `docs/project/project-profile.md` | `devflow-product-discover` | Sourced project observations |
| `docs/project/maintenance/{work_id}/skill-diagnostics.md` | `devflow-system-maintain` | Kit diagnostics, not application repairs |
| `docs/product/discovery.md` | `devflow-product-discover` | Discovery findings when applicable |
| `docs/product/product-definition.md` | `devflow-product-define` | Product intent and boundaries |
| `docs/requirements/functional-requirements.md` | `devflow-product-define` | Applicable baseline, not pending work |
| `docs/architecture/overview.md` | `devflow-architecture-design` | System boundaries and shared design |
| `docs/architecture/decisions/{work_id}.md` | `devflow-architecture-decision` | Decision, alternatives and consequences |
| `docs/delivery/roadmap.md` | `devflow-planning-roadmap` | Delivery direction |
| `docs/knowledge/lessons/{work_id}.md` | `devflow-system-knowledge` | Reviewed lesson and supporting sources |
| `docs/knowledge/index.md` | `devflow-system-knowledge` | Lesson routing and supersession |

## Work, milestones and releases

| File | Responsible skill | Scope |
|---|---|---|
| `artifacts/work/{work-id-and-name}/investigation.md` | `devflow-engineering-investigate` | Diagnosis and applicable evidence logs, not fixes |
| `artifacts/work/{work-id-and-name}/requirements.md` | `devflow-engineering-specify` | Scoped requirements, criteria and proposed delta |
| `artifacts/work/{work-id-and-name}/technical-design.md` | `devflow-engineering-design` | Change-specific solution |
| `artifacts/work/{work-id-and-name}/test-specification.md` | `devflow-engineering-tests` | Test design, not execution results |
| `artifacts/work/{work-id-and-name}/implementation-tasks.json` | `devflow-development-tasks` | Plan, dependencies and targets |
| `artifacts/work/{work-id-and-name}/implementation-tasks.json` | `devflow-development-implement` | Authorized execution and check records |
| `artifacts/work/{work-id-and-name}/implementation-tasks.json` | `devflow-quality-verify` | Independent verification state |
| `artifacts/work/{work-id-and-name}/verification-report.md` | `devflow-quality-verify` | Observed results and independent assessment |
| `artifacts/milestones/{milestone-id-and-name}/milestone-plan.md` | `devflow-planning-milestone` | Coordination and work references |
| `artifacts/milestones/{milestone-id-and-name}/milestone-requirements.md` | `devflow-planning-milestone` | Only distinct milestone requirements |
| `artifacts/milestones/{milestone-id-and-name}/milestone-verification.md` | `devflow-quality-release` | Milestone assessment when selected |
| `artifacts/releases/{release-id-and-name}/release-readiness.md` | `devflow-quality-release` | Readiness, not deployment permission |

Use supported task commands for ledger transitions, not manual JSON edits. Ledger-free work does not need a ledger for reporting. Implementation can change authorized source and test targets; checks can produce actual `evidence/` logs. Neither action grants independent acceptance.

## Other installed documents

Paths below are relative to `docs/`. The installer fills missing selected starters, not their content or approvals. For the complete inventory see [target project structure](target-project-structure.md).

| Paths | Maintenance responsibility |
|---|---|
| `index.md`, `log.md` | Project maintainers keep navigation current. System Knowledge logs material knowledge changes when authorized. |
| `requirements/index.md`, `requirements/non-functional-requirements.md`, `requirements/features/` | Product Define routes and maintains applicable declarations within approved scope. Applying a verified delta requires separate authorization. |
| `project/repository-map.md`, `project/glossary.md`, `project/development-setup.md`, `project/tool-providers.md` | Project maintainers; discovery does not own every project document. |
| `product/business-rules.md` | Business owners and designated maintainers. |
| `architecture/deployment.md`, `design/overview.md`, `design/api-design.md`, `design/data-design.md` | Architecture and component owners. A work design does not replace these. |
| `engineering/conventions.md`, `engineering/code-design.md`, `engineering/testing.md`, `engineering/security.md`, `engineering/performance.md` | Engineering maintainers. A finding is not policy. |
| `delivery/release-process.md`, `operations/deployment-guide.md` | Delivery and operations owners. A readiness report does not rewrite the process. |

The project owns `AGENTS.md` and configuration guidance. The installer manages host skills and the shared runtime. A [traceability snapshot](../specs/engineering-traceability.md) is disposable and never an authoritative work record.
