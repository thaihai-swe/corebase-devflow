# Project Engineering Documentation

Status: NOT_STARTED
Owner: project documentation index
Source: Not yet established
Approval: NOT_APPROVED

## Purpose and maintenance

Navigate project-wide knowledge and current work without duplicating it. Project maintainers reconcile this index after initialization and when canonical paths change. Required: verify the paths below and identify current work. Conditional: record delivery plans and provider guides only when used. NOT_STARTED means the paths have not been reconciled; it does not prevent using this page as navigation or approve linked content. Record unknown paths as UNKNOWN and retain existing authoritative locations.

## Stable project knowledge (`docs/`)

| Area | Starting document | Role |
|---|---|---|
| Project | [Project profile](project/project-profile.md) | Identity, confirmed repository facts and context routing |
| Standards | [Engineering conventions](project/engineering-conventions.md), [code design](project/code-design.md) | Applicable shared standards and code-level principles |
| Terminology | [Glossary](project/glossary.md) | Definitions, scope and unresolved meanings |
| Optional tools | [Tool providers](project/tool-providers.md) | Disabled-by-default provider configuration and boundaries |
| Product | [Product definition](product/product-definition.md) | Product goals and scope |
| Requirements | [Software requirements](requirements/software-requirements.md) | Project-wide baseline when applicable; not a standalone feature prerequisite |
| Architecture | [Architecture overview](architecture/architecture-overview.md) | Shared system architecture, decisions and diagram references |
| Shared design | [Design overview](design/design-overview.md) | Enduring shared component designs |
| Delivery | [Milestone roadmap](delivery/milestone-roadmap.md) | Optional delivery goals and dependencies |

## Development artifacts (`../artifacts/`)

- A standalone feature, defect or enabler uses `../artifacts/{work-id-and-name}/requirements.md`. The explicitly invoked specify skill creates or reconciles work identity, scope, behavior and ACs from the user objective and applicable sources.
- Applicable design, test plan, canonical implementation-tasks.yaml (plan, execution and verification state), evidence and verification report live in the same work folder. Create them when needed, not as empty placeholders.
- IDs such as `FEAT-001`, `BUG-001` and `EN-001` do not depend on a milestone. Preserve established IDs, including existing `M*-F*` IDs.
- Optional `../artifacts/milestones/{milestone-id-and-name}/milestone-plan.md` references work IDs and canonical paths. Adding a milestone never moves work artifacts or changes their identity. Optional allocation and closure records live beside the plan.
- Release review uses `../artifacts/releases/{release-id-and-name}/release-readiness.md`, with or without milestones.

Current work references: UNKNOWN — Add links to actual work requirements and reports after creation. Do not create sample work folders or copy task state into this index. Detailed status remains in each canonical `implementation-tasks.yaml`.

## Selective reading and review

Use this index, `../AGENTS.md` and the project profile as lightweight routes. Select only applicable sources and named sections for the current task; do not read every starter by default. A file's existence does not make it applicable, complete or approved. Keep required unknowns visible as blockers; mark unused conditional documents with an applicability reason. Record review scope, sources/revisions and authorized decisions in their owning documents.

## Policy and ownership

- Projects own `docs/`, `artifacts/`, existing `milestones/` and application content. Reinstall/uninstall must not overwrite them.
- Each skill requires explicit manual invocation. Milestone planning is optional; testing, review and evidence obligations depend on the change risk, not its grouping.
- Existing requirements and design may be referenced rather than rewritten. Record why an inapplicable stage is omitted; missing mandatory evidence remains a blocker.
- Preserve existing root-level milestone trees, development steps and old artifact formats. Inventory IDs, content, approvals and conflicts before explicitly authorized migration; never merge or transfer approval silently.
- Planned tests and unknown or NOT_RUN checks are not PASS or approval. Follow evidence retention, security and `.gitignore` rules.
