# Project Engineering Documentation

Status: NOT_STARTED — project-owned navigation starter, not approved specification.

## Stable project knowledge (`docs/`)

| Area | Starting document | Role |
|---|---|---|
| Project | `project/project-profile.md` | Verified context, conventions and glossary |
| Product | `product/product-definition.md` | Project goals and scope |
| Requirements | `requirements/software-requirements.md` | Project-wide baseline when applicable; not a standalone feature prerequisite |
| Architecture | `architecture/architecture-overview.md` | Shared system architecture and decisions |
| Shared design | `design/design-overview.md` | Enduring shared component designs |
| Delivery | `delivery/milestone-roadmap.md` | Optional milestone roadmap |

## Development artifacts (`../artifacts/`)

- A standalone feature, defect or enabler uses `../artifacts/{work-id-and-name}/requirements.md`. The explicitly invoked specify skill creates or reconciles work identity, scope, behavior and ACs from the user objective and applicable sources.
- Applicable design, test plan, task breakdown, implementation record and verification report live in the same work folder. Create them when needed, not as empty placeholders.
- IDs such as `FEAT-001`, `BUG-001` and `EN-001` do not depend on a milestone. Preserve established IDs, including existing `M*-F*` IDs.
- Optional `../artifacts/milestones/{milestone-id-and-name}/milestone-plan.md` references work IDs and canonical paths. Adding a milestone never moves work artifacts or changes their identity. Optional allocation and closure records live beside the plan.
- Release review uses `../artifacts/releases/{release-id-and-name}/release-readiness.md`, with or without milestones.

## Policy and ownership

- Projects own `docs/`, `artifacts/`, existing `milestones/` and application content. Reinstall/uninstall must not overwrite them.
- Each skill requires explicit manual invocation. Milestone planning is optional; testing, review and evidence obligations depend on the change risk, not its grouping.
- Existing requirements and design may be referenced rather than rewritten. Record why an inapplicable stage is omitted; missing mandatory evidence remains a blocker.
- Preserve existing root-level milestone trees, development steps and old artifact formats. Inventory IDs, content, approvals and conflicts before explicitly authorized migration; never merge or transfer approval silently.
- Planned tests and unknown or NOT_RUN checks are not PASS or approval. Follow evidence retention, security and `.gitignore` rules.
