---
status: NOT_STARTED
owner: project documentation index
source_refs: []
approval: NOT_APPROVED
---

# Project Engineering Documentation

## Purpose and maintenance

Navigate project-wide knowledge and current work without duplicating it. Project maintainers reconcile this index after initialization and when canonical paths change. Required: verify the paths below and identify current work. Conditional: record delivery plans and provider guides only when used. NOT_STARTED means the paths have not been reconciled; it does not prevent using this page as navigation or approve linked content. Record unknown paths as UNKNOWN and retain existing authoritative locations.

## Stable project knowledge (`docs/`)

| Area | Starting document | Role |
|---|---|---|
| OKF bundle index | [Knowledge index](index.md) | Root OKF v0.3 progressive-disclosure catalog (`okf_version: "0.3"`) |
| Knowledge changelog | [Changelog](log.md) | Chronological high-level updates to project documentation (`log.md`) |
| Project | [Project profile](project/project-profile.md) | Identity, confirmed repository facts and context routing |
| Standards & code design | [Conventions](project/conventions.md) | Applicable engineering standards, module boundaries and code-design principles |
| Terminology | [Glossary](project/glossary.md) | Definitions, scope and unresolved meanings |
| Product | [Product definition](product/product-definition.md) | Product goals and scope |
| Requirements | [Software requirements](product/requirements.md) | Project-wide baseline when applicable; not a standalone feature prerequisite |
| Architecture & shared design | [Architecture overview](architecture/overview.md) | Shared system architecture, component design index, decisions and diagram references |

Machine-readable harness configuration lives under `../.corebase-devflow/config/` (`tool-providers.md`, optional `quality-gates.json`). Optional on-demand domain/architecture extensions are created only when needed: `docs/product/domain-model.md` (business rules & invariants), `docs/architecture/security.md` (threat model & compliance), `docs/architecture/data-model.md` (schemas & migrations), `docs/architecture/api.md` (public API & integration contracts), and `docs/delivery/milestone-roadmap.md`.

## DevFlow skills and internal CLI

- **Skills (user interface):** Users only invoke `devflow-*` skills manually (`$devflow-*` in Codex or `/devflow-*` in Claude Code), governed by `../.corebase-devflow/shared/policies/core-protocol.md`.
- **Internal CLI (agent-run backend):** Skills and the agent invoke `./.corebase-devflow/bin/corebase-devflow` on the user's behalf (`context`, `task`, `check --work-id|--docs`, `workflow status|next|init-work`, `impact`, `quality`, `providers`, `doctor`, `lifecycle`)—end-users do not run CLI commands manually.

## Development artifacts (`../artifacts/`)

- Active standalone features, defects and enablers live under `../artifacts/work/{work-id-and-name}/requirements.md`. The explicitly invoked specify skill creates or reconciles work identity, scope, behavior and ACs from the user objective and applicable sources.
- Applicable design, test plan, canonical `implementation-tasks.json` (plan, execution and verification state), evidence and verification report live in the same work folder. Create them when needed, not as empty placeholders.
- IDs such as `FEAT-001`, `BUG-001` and `EN-001` do not depend on a milestone. Preserve established IDs, including existing `M*-F*` IDs.
- Optional `../artifacts/milestones/{milestone-id-and-name}/milestone-plan.md` references work IDs and canonical paths. Adding a milestone never moves work artifacts or changes their identity.
- Release review uses `../artifacts/releases/{release-id-and-name}/release-readiness.md`, with or without milestones.
- Completed work items archive to `../artifacts/archive/{work-id-and-name}/` after `workflow archive-check` and owner approval.

Current work references: UNKNOWN — Add links to actual work requirements and reports after creation. Do not create sample work folders or copy task state into this index. Detailed status remains in each canonical `implementation-tasks.json`.

## Selective reading and review

Use this index, `../AGENTS.md` and the project profile as lightweight routes. Select only applicable sources and named sections for the current task; do not read every starter by default. A file's existence does not make it applicable, complete or approved. Keep required unknowns visible as blockers; mark unused conditional documents with an applicability reason. Record review scope, sources/revisions and authorized decisions in their owning documents.

## Policy and ownership

- Projects own `docs/`, `artifacts/`, `.corebase-devflow/config/`, existing `milestones/` and application content. Reinstall/uninstall must not overwrite them.
- Each skill requires explicit manual invocation. Milestone planning is optional; testing, review and evidence obligations depend on the change risk, not its grouping.
- Existing requirements and design may be referenced rather than rewritten. Record why an inapplicable stage is omitted; missing mandatory evidence remains a blocker.
- Planned tests and unknown or NOT_RUN checks are not PASS or approval. Follow evidence retention, security and `.gitignore` rules.
