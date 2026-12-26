# Target repository layout and artifact ownership contract

CoreBase DevFlow separates stable project-owned knowledge (`docs/`), per-work records (`artifacts/`), and installer-managed kit files (`.corebase-devflow/` and `<host>/skills/`). Optional `.corebase-devflow/paths.json` overrides default `docs/` and `artifacts/` roots for monorepos.

## Ownership and default paths

| Artifact | Default path | Sole owner skill |
|---|---|---|
| OKF bundle index & changelog | `docs/index.md`, `docs/log.md` | project documentation index / maintainers |
| Project profile | `docs/project/project-profile.md` | `devflow-product-discover` |
| Discovery report | `docs/product/discovery.md` | `devflow-product-discover` |
| Product definition / SRS | `docs/product/product-definition.md`, `docs/requirements/functional-requirements.md` | `devflow-product-define` |
| System architecture | `docs/architecture/overview.md` | `devflow-architecture-design` |
| Architecture decision | `docs/architecture/decisions/{work_id}.md` | `devflow-architecture-decision` |
| Milestone roadmap | `docs/delivery/roadmap.md` | `devflow-planning-roadmap` |
| Milestone plan / allocation | `artifacts/milestones/{milestone-id-and-name}/milestone-plan.md` (+ optional `milestone-requirements.md`) | `devflow-planning-milestone` |
| Bug / incident investigation | `artifacts/work/{work-id-and-name}/investigation.md` (optional) | `devflow-engineering-investigate` |
| Work requirements | `artifacts/work/{work-id-and-name}/requirements.md` | `devflow-engineering-specify` |
| Technical design | `artifacts/work/{work-id-and-name}/technical-design.md` | `devflow-engineering-design` |
| Test specification | `artifacts/work/{work-id-and-name}/test-specification.md` | `devflow-engineering-tests` |
| Implementation task ledger | `artifacts/work/{work-id-and-name}/implementation-tasks.json` | Plan/specs: `devflow-development-tasks`; `tasks[].execution`: `devflow-development-implement`; `tasks[].verification`: `devflow-quality-verify` |
| Verification report | `artifacts/work/{work-id-and-name}/verification-report.md` | `devflow-quality-verify` |
| Release readiness / milestone verification | `artifacts/releases/{release-id-and-name}/release-readiness.md` (+ optional `artifacts/milestones/{milestone-id-and-name}/milestone-verification.md`) | `devflow-quality-release` |
| Knowledge record & index | `docs/knowledge/lessons/{work_id}.md`, `docs/knowledge/index.md` (legacy `INDEX.md` accepted) | `devflow-system-knowledge` |
| Skill diagnostics | `docs/project/maintenance/{work_id}/skill-diagnostics.md` | `devflow-system-maintain` |

## Stable identifiers and archival

- Installation initializes `work/`, `milestones/`, `releases/` and `archive/` under the artifact root. Only direct `work/{ID}-{slug}/` children are active. IDs are unique across work and archive. Stop on conflicts; never adopt, move or renumber noncanonical work automatically.
- Standalone work uses independent IDs (`FEAT-001`, `BUG-001`, `EN-001`) under `artifacts/work/{work-id-and-name}/`. Milestones are optional grouping references and never nest or rename work folders.
- Completed work may be archived to `artifacts/archive/{work-id-and-name}/` after `corebase-devflow workflow archive-check --work-id ID` confirms verification and approval readiness.

## Source-of-truth precedence and conflict handling

1. Explicitly authorized user request and host permissions (for actions).
2. Accepted requirements and ADRs (for intent and architectural constraints).
3. Observed source code and executed test evidence (for current implementation truth).
4. Derived handoffs, outlines, and caches (non-authoritative convenience only).

Starter files created by `install.sh` begin `NOT_STARTED` and `NOT_APPROVED`; presence of a starter never grants approval or applicability. When two sources conflict, record both paths and digests and report `BLOCKED` to the governing owner.

## Explicit stage applicability and living SRS deltas

- **Stage omission:** For quick or bounded work omitting design, test-spec, or task-ledger stages, record a `devflow-stage-applicability-json` block in `requirements.md` using `corebase-devflow workflow set-omission --work-id ID --stage NAME --reason TEXT --source-ref PATH`.
- **Living SRS delta:** Proposed updates to an applicable SRS document are declared inline in `requirements.md` using `devflow-requirement-delta-json` (`corebase-devflow workflow set-delta`), supporting ID-anchored multi-line blocks (`operation: add | modify | remove`, `requirement_id`, `before`, `after`, `reason`, `affected_refs`; top-level `base_digest` and optional project-relative `target` for one modular requirements file). Preview non-destructively via `corebase-devflow workflow delta-preview --work-id ID`; only `devflow-product-define` reconciles the canonical SRS after verification.
- **Required headings:** Canonical stage headings are defined once in `shared/schemas/artifact-headings.json` and checked by `corebase-devflow check`.

## Traceability rules

Explicit user objective → work requirements in `artifacts/work/{work-id-and-name}/requirements.md` → acceptance criterion `AC-*` → planned `TEST-*` → implementation `T*` → executed evidence → verification decision. Link governing `REQ-*` when applicable; document why parent links are not applicable for standalone work. Optional milestone allocations (`MR-*` when used) reference independent work IDs and canonical paths, not copied work requirements. Release readiness aggregates selected work and integration evidence; milestone closure is a separate conditional assessment.

Preserve stable IDs, source paths and revisions. An identifier mention alone proves neither a validated link nor execution. Engineering-specify owns work requirements; the milestone planner owns only its plan and optional local allocations. All work types share this lifecycle. Existing accepted project records can satisfy scoped task/design/test roles without fabricated files.

## Identifier and linkage rules

Use stable IDs, not slugs or filenames, as primary references. New work examples: `FEAT-001`, `BUG-001`, `EN-001`. Other examples: `M1`, `M1-MR-001`, `REQ-001`, `AC-001`, `TEST-001`, `T001`, `ADR-004`, `NFR-005`, `GOAL-001`.

- New work IDs are independent of milestones. Allocate unused IDs in each project-wide FEAT/BUG/EN namespace for features, defects and enablers. Each uses the same work-item structure at `artifacts/work/{work-id-and-name}/`; slug or allocation changes do not change the ID.
- Preserve every existing canonical ID, including `M1-F01`, `M*-S*` and existing `FEAT-*`. Do not demote existing IDs to aliases, silently renumber approved references or reinterpret scope during migration. Record aliases/pointers only through explicit authorized reconciliation.
- Project-wide `REQ-*` stays in its authoritative governing source when applicable. Optional local milestone `MR-*` records allocate scope by work ID/path; they do not author work requirements. Standalone work links to its explicit objective and explains inapplicable parent requirement links.
- Work FR/NFR and `AC-*` are authored in `requirements.md` by engineering-specify. Link ACs to planned `TEST-*`, implementation `T*` and actual evidence with revisions. AC/test/task IDs are unique within the work item; qualify cross-work references with the work ID and path.
- Requirements, work items and milestones can have many-to-many links. Do not assume one-to-one cardinality or require milestone membership. Distinguish proposals, approval and measured facts.

## Kit compatibility

The kit has one release version. Use stable format names and validate record structure. Preserve existing project records, including historical format markers. Do not infer compatibility or approval from the kit version.

**Upgrade safety:** Run `install.sh --target PATH --host HOST --upgrade` to update managed files atomically while preserving project-owned `docs/`, `artifacts/`, `.corebase-devflow/config/`, and `.corebase-devflow/paths.json`.

## Evidence naming convention

Store raw execution receipts under `artifacts/work/{work-id-and-name}/evidence/` using predictable filenames so verification and `check --work-id` remain auditable:
- `test-<TEST-ID>.log` — test execution logs cited by `verification-report.md`
- `check-<TASK-ID>.log` — task check receipts captured via `task check --run`
- Retain historical external review receipts as evidence; new checks use the project’s normal evidence path.
- `auth-<skill>-<tag>.json` — explicit authorization receipts created by `task authorize`

Every local `evidence/` file cited by a `PASS` row in `verification-report.md` MUST exist and be non-empty.
