# Project Engineering Documentation

Status: NOT_STARTED — project-owned navigation starter, not approved specification.

## Authoritative project knowledge (`docs/`)

| Area | Canonical starting document | Primary role |
|---|---|---|
| Project | `00-project/project-profile.md` | Verified repository context, conventions, glossary and optional memory |
| Product | `01-product/product-definition.md` | Goals, capabilities, scope and exclusions |
| Requirements | `02-requirements/software-requirements.md` | Stable project REQ IDs and canonical requirements |
| Architecture | `03-architecture/architecture-overview.md` | Shared architecture, decisions, source diagrams |
| Shared design | `04-design/design-overview.md` | Shared component design index |
| Delivery | `05-delivery/milestone-roadmap.md` | Milestone sequence and external dependencies |

## Milestone-owned work (`../milestones/`)

- Each planned milestone gets `../milestones/{milestone-id-and-name}/milestone-plan.md`.
- Each feature or non-feature milestone deliverable gets one `../milestones/{milestone-id-and-name}/features/{feature-id-and-name}/feature.md`.
- The planner owns the feature identity/scope/allocation. The specify skill owns `## Behavioral specification` inside **that same feature.md**. Never generate a competing standalone specification.
- Applicable feature-specific engineering records live next to feature.md: `technical-design.md`, `test-specification.md`, `implementation-tasks.md`, `implementation-record.md`, `verification-report.md` and authorized `evidence/`.
- `../milestones/{milestone-id-and-name}/milestone-verification.md` aggregates per-feature verification and cross-feature integration evidence for milestone closure; a feature PASS alone does not close the milestone.

## Policy and ownership

- Projects own their `docs/` and `milestones/` content. Kit reinstall/uninstall must not overwrite it.
- DevFlow does not restructure the project's actual application source and tests.
- Use stable milestone `M*`, feature `M*-F*`, requirement `REQ-*`, acceptance `AC-*`, test `TEST-*` and task `TASK-*` IDs.
- `type` may be `feature` (default), `enabler`, `defect` or `verification` without introducing a separate development-step hierarchy.
- Legacy `development-steps/` and `artifacts/` remain untouched until an explicitly authorized, documented migration. No silent merge of old steps with feature IDs.
- Unknown facts, planned tests and unexecuted checks are NEVER proof of acceptance. Follow the project's evidence, security, retention and `.gitignore` rules.
