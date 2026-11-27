# Target repository layout and artifact ownership contract

CoreBase DevFlow separates stable project-owned knowledge (`docs/`), per-work records (`artifacts/`), and installer-managed kit files (`.corebase-devflow/` and `<host>/skills/`). Optional `.corebase-devflow/paths.json` overrides default `docs/` and `artifacts/` roots for monorepos.

## Ownership and default paths

| Artifact | Default path | Sole owner skill |
|---|---|---|
| Project profile | `docs/project/project-profile.md` | `devflow-product-init` |
| Discovery report | `docs/product/discovery.md` | `devflow-product-discover` |
| Product definition / SRS | `docs/product/product-definition.md`, `docs/requirements/software-requirements.md` | `devflow-product-define` |
| System architecture | `docs/architecture/architecture-overview.md` | `devflow-architecture-design` |
| Architecture decision | `docs/architecture/decisions/{work_id}.md` | `devflow-architecture-decision` |
| Milestone roadmap | `docs/delivery/milestone-roadmap.md` | `devflow-planning-roadmap` |
| Milestone plan / allocation | `artifacts/milestones/{milestone-id-and-name}/milestone-plan.md` (+ optional `milestone-requirements.md`) | `devflow-planning-milestone` |
| Work requirements | `artifacts/{work-id-and-name}/requirements.md` | `devflow-engineering-specify` |
| Technical design | `artifacts/{work-id-and-name}/technical-design.md` | `devflow-engineering-design` |
| Test specification | `artifacts/{work-id-and-name}/test-specification.md` | `devflow-engineering-tests` |
| Implementation task ledger | `artifacts/{work-id-and-name}/implementation-tasks.json` | Plan/specs: `devflow-development-tasks`; `tasks[].execution`: `devflow-development-implement`; `tasks[].verification`: `devflow-quality-verify` |
| Verification report | `artifacts/{work-id-and-name}/verification-report.md` | `devflow-quality-verify` |
| Release readiness / milestone verification | `artifacts/releases/{release-id-and-name}/release-readiness.md` (+ optional `milestone-verification.md`) | `devflow-quality-release` |
| Knowledge record | `docs/project/memory/{work_id}.md` | `devflow-system-knowledge` |
| Skill diagnostics | `docs/project/maintenance/{work_id}/skill-diagnostics.md` | `devflow-system-maintain` |

## Stable identifiers and archival

- Standalone work uses independent IDs (`FEAT-001`, `BUG-001`, `EN-001`) under `artifacts/{work-id-and-name}/`. Milestones are optional grouping references and never nest or rename work folders.
- Completed work may be archived to `artifacts/archive/{work-id-and-name}/` after `corebase-devflow workflow archive-check --work-id ID` confirms verification and approval readiness.

## Source-of-truth precedence and conflict handling

1. Explicitly authorized user request and host permissions (for actions).
2. Accepted requirements and ADRs (for intent and architectural constraints).
3. Observed source code and executed test evidence (for current implementation truth).
4. Derived handoffs, outlines, and caches (non-authoritative convenience only).

Starter files created by `install.sh` begin `NOT_STARTED` and `NOT_APPROVED`; presence of a starter never grants approval or applicability. When two sources conflict, record both paths and digests and report `BLOCKED` to the governing owner.

## Explicit stage applicability and living SRS deltas

- **Stage omission:** For quick or bounded work omitting design, test-spec, or task-ledger stages, record a `devflow-stage-applicability-json` block in `requirements.md` using `corebase-devflow workflow set-omission --work-id ID --stage NAME --reason TEXT --source-ref PATH`.
- **Living SRS delta:** Proposed updates to `docs/requirements/software-requirements.md` are declared inline in `requirements.md` using `devflow-requirement-delta-json` (`corebase-devflow workflow set-delta`), supporting ID-anchored multi-line blocks (`operation: add | modify | remove`, `req_id`, `base_sha256`, `replacement`). Preview non-destructively via `corebase-devflow workflow delta-preview --work-id ID`; only `devflow-product-define` reconciles the canonical SRS after verification.
- **Required headings:** Canonical stage headings are defined once in `shared/artifact-headings.json` and checked by `corebase-devflow check`.
