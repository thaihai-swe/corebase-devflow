# Target repository layout and artifact ownership contract

**Normative:** Work requirements → design → tests → implementation tasks → implementation → verification. Milestones and releases group work; neither is a prerequisite for standalone work. DevFlow installs host skills and one `.corebase-devflow/` managed runtime. The adopter owns project documents, artifacts, source and tests. The installer never overwrites project-owned contents.

## Two project-owned documentation areas

- **`docs/`: stable project knowledge.** Project profile, product definition, project SRS when applicable, shared architecture/ADRs, engineering standards and roadmap. Project-wide requirements and decisions remain authoritative here.
- **`artifacts/`: work and delivery records.** Each work item has one canonical workspace at `artifacts/{work-id-and-name}/`. Optional milestone records live under `artifacts/milestones/`; release records live under `artifacts/releases/`. Milestone allocations do not belong in `docs/`.

## Ownership and default paths

| Record | Primary skill / owner | Default project location |
|---|---|---|
| Project profile and standards | `devflow-product-init` / project maintainers | `docs/project/` |
| Product discovery / definition | `devflow-product-discover` / `devflow-product-define` | `docs/product/` |
| Canonical project SRS, when applicable | Authorized requirements owner | `docs/requirements/software-requirements.md` |
| Architecture / ADRs | Architecture skills | `docs/architecture/` |
| Shared component design index | Architecture/design maintainer | `docs/design/` |
| Milestone roadmap | `devflow-planning-roadmap` | `docs/delivery/milestone-roadmap.md` |
| Optional milestone plan | `devflow-planning-milestone` | `artifacts/milestones/{milestone-id-and-name}/milestone-plan.md` |
| Optional local milestone requirement allocations | `devflow-planning-milestone` | `artifacts/milestones/{milestone-id-and-name}/milestone-requirements.md` |
| Work identity, scope, FR/NFR and AC IDs | `devflow-engineering-specify` | `{work-root}/requirements.md` |
| Technical design | `devflow-engineering-design` | `{work-root}/technical-design.md` |
| Planned tests | `devflow-engineering-tests` | `{work-root}/test-specification.md` |
| Implementation tasks | `devflow-development-tasks` | `{work-root}/implementation-tasks.md` |
| Executed implementation log | `devflow-development-implement` | `{work-root}/implementation-record.md` |
| Work verification | `devflow-quality-verify` | `{work-root}/verification-report.md` |
| Release-readiness advice | `devflow-quality-release` | `artifacts/releases/{release-id-and-name}/release-readiness.md` |
| Conditional milestone closure evidence/update | `devflow-quality-release` | `artifacts/milestones/{milestone-id-and-name}/milestone-verification.md` |
| Kit diagnostics (outside work delivery) | `devflow-system-maintain` | `docs/project/maintenance/{work_id}/skill-diagnostics.md` |
| Project memory | `devflow-system-knowledge` | `docs/project/memory/{work_id}.md` |

`{work-root}` means `artifacts/{work-id-and-name}`. Create only records needed by the explicitly invoked skill. Contract output `necessity` defaults to required when absent; `conditional` outputs require a nonempty `condition`. Record applicability; do not fabricate inapplicable outputs.

## Stable identifiers and optional grouping

- New work IDs are independent of milestones: `FEAT-001` for feature work, `BUG-001` for defects, and `EN-001` for enablers. Allocate unused IDs in each project-wide prefix namespace; preserve every existing canonical ID, including `M1-F01` and step IDs. Slug or milestone changes must not renumber work.
- All work types use the same workspace and lifecycle. A milestone may reference multiple work IDs and canonical paths; a work item may remain standalone or be referenced by multiple milestones without copying its requirements.
- `devflow-engineering-specify` can create standalone `requirements.md` from an explicit user objective. Applicable project requirements constrain it; a missing milestone, roadmap or inapplicable project SRS does not block entry. Record why parent requirements are not applicable; do not invent them.
- The milestone planner owns plans and optional local allocations only. It may propose future work allocation in its plan but MUST NOT create or own work requirements, reserve approved scope by writing placeholder work files, or silently change existing work scope.
- `REQ-*` remains authoritative in its governing source when applicable. Optional `MR-*` records allocation only. Work acceptance `AC-*` maps to planned `TEST-*`, implementation `TASK-*` and actual evidence. Links are not copied specifications.
- Release readiness is independent of milestone closure. Create or update the separate milestone verification record only when the selected release scope includes a named milestone closure assessment and its plan and integration evidence are available. Neither record grants approval.

## Ownership, safety and migration

- Installer-managed: selected host's skills, contracts, runtime, manifest and utilities. Project-owned: `docs/`, `artifacts/`, existing `milestones/`, `AGENTS.md` and application code/tests. Upgrade/uninstall must not overwrite them.
- Preserve existing canonical paths and IDs until migration is explicitly authorized. Inventory legacy milestone feature directories, `feature.md`, development steps and prior artifacts; reconcile scope, ownership, approvals and old→new pointers. Do not silently move, duplicate, renumber or reinterpret records. New default work requirements use `requirements.md`.
- Never follow symlinks or unsafe paths in validation. Preserve immutable CI links or digests when policy permits. A planned test is not an executed result. UNKNOWN/NOT_RUN is not PASS or approval.
- Read [traceability](traceability-rules.md), [engineering integrity](engineering-integrity.md) and [manual workflow](workflow-and-handoffs.md) for cross-skill rules.

## Explicit stage applicability

For a lightweight route, requirements.md may contain one fenced `devflow-stage-applicability-json` object. Keys are omitted planning filenames (`technical-design.md`, `test-specification.md`, `implementation-tasks.md`). Each value requires a nonempty `reason` and `source_refs`, a nonempty list of existing project-relative files containing the reused decisions. The validator suppresses missing-file warnings only for valid declarations. It rejects unsafe or missing sources. Requirements, implementation evidence and verification cannot be omitted through this mechanism. Existing documents remain subject to normal checks. This declaration establishes structure, not semantic adequacy or approval.

```devflow-stage-applicability-json
{
  "technical-design.md": {
    "reason": "Existing interface decisions remain applicable to this bounded fix.",
    "source_refs": ["docs/architecture/architecture-overview.md"]
  }
}
```
