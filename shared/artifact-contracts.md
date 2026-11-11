# Target repository layout and artifact ownership contract

**Normative vNext:** Project → Milestone → Feature → Implementation Tasks → Verification. DevFlow installs host skills and one `.corebase-devflow/` managed runtime. The adopter owns all project documents, milestone/feature records, source and tests. The installer never overwrites project-owned contents.

## Two project-owned documentation areas

- **`docs/`: stable project knowledge.** Project profile, product definition, SRS, milestone requirement allocations, shared architecture/ADRs/component design, engineering standards and roadmap. This is the authoritative location for project-wide requirements and decisions.
- **`milestones/`: unified delivery records.** Milestone plan and closure evidence, and a canonical feature workspace at `milestones/{milestone-id-and-name}/features/{feature-id-and-name}/`. The `feature.md` record contains both planning-owned scope and specification-owned behavioral sections. Other engineering records live alongside it. No parallel active `development-steps/` or `artifacts/` tree is created.

## Ownership and default paths

| Record | Primary skill / owner | Default project location |
|---|---|---|
| Project profile and standards | `devflow-product-init` / project maintainers | `docs/00-project/` |
| Product discovery / definition | `devflow-product-discover` / `devflow-product-define` | `docs/01-product/` |
| Canonical project SRS | Authorized requirements owner | `docs/02-requirements/software-requirements.md` |
| Architecture / ADRs | Architecture skills | `docs/03-architecture/` |
| Shared component design index | Architecture/design maintainer | `docs/04-design/` |
| Milestone roadmap | `devflow-planning-roadmap` | `docs/05-delivery/milestone-roadmap.md` |
| Milestone requirements | `devflow-planning-milestone` | `docs/02-requirements/milestone-requirements/{milestone-id-and-name}.md` |
| Milestone plan | `devflow-planning-milestone` | `milestones/{milestone-id-and-name}/milestone-plan.md` |
| Feature identity, scope and allocation | `devflow-planning-milestone` | `milestones/{milestone-id-and-name}/features/{feature-id-and-name}/feature.md` (planning sections only) |
| Feature behavior and AC IDs | `devflow-engineering-specify` | **Same** `feature.md` (behavior sections only; preserve planning-owned sections) |
| Technical design | `devflow-engineering-design` | `{feature-root}/technical-design.md` |
| Planned tests | `devflow-engineering-tests` | `{feature-root}/test-specification.md` |
| Implementation tasks | `devflow-development-tasks` | `{feature-root}/implementation-tasks.md` |
| Executed implementation log | `devflow-development-implement` | `{feature-root}/implementation-record.md` |
| Feature verification | `devflow-quality-verify` | `{feature-root}/verification-report.md` |
| Milestone verification and release-readiness advice | `devflow-quality-release` | `milestones/{milestone-id-and-name}/milestone-verification.md` |
| Kit diagnostics (outside feature delivery) | `devflow-system-maintain` | `docs/00-project/maintenance/{work_id}.md` |
| Project memory | `devflow-system-knowledge` | `docs/00-project/memory/{work_id}.md` |

`{feature-root}` always means `milestones/{milestone-id-and-name}/features/{feature-id-and-name}`.

## Stable identifiers and work types

- Milestone IDs: `M0`, `M1`, etc. Feature work IDs: `M1-F01`, `M1-F02`, etc. Stable ID is independent of the human-readable slug. Never change an existing ID to reuse it.
- Each feature is a bounded, independently verifiable milestone deliverable, with `type: feature` by default. For non-product work, the **same feature workspace** may declare `type: enabler`, `type: defect` or `type: verification`; do not invent a separate development-step subsystem.
- One feature belongs to one accountable milestone. Split cross-milestone capabilities into independently verifiable slices; if a project must share a larger capability ID, reference a single project-level requirement/capability and keep milestone feature IDs distinct.
- `REQ-*` is authoritative in the SRS. `MR-*` allocates milestone requirements. `AC-*` is authored in `feature.md` behavioral sections. `TEST-*` is planned in `test-specification.md`, linked to ACs and task IDs. Implemented/executed evidence lives in its own records. Links are not copied specifications.
- Feature identity and plan are created during milestone planning; `devflow-engineering-specify` **updates the same file**, not a competing `feature-specification.md`. Each section is edited only by its owning skill or with explicit upstream change authorization.
- Do not create empty placeholder implementation files merely to satisfy a tree diagram. A non-feature technical enabler may mark behavior sections `NOT_APPLICABLE` with rationale and use applicable acceptance checks.

## Ownership, safety and migration

- Installer-managed: selected host's skills, contracts, runtime, manifest and utilities. Project-owned from creation: `docs/`, `milestones/`, `AGENTS.md` and application code/tests. Kit upgrade/uninstall must not overwrite them.
- Existing repositories may have `development-steps/`, `artifacts/`, `docs/05-delivery/development-steps/` and legacy feature specs. **Preserve them untouched.** Before adopting the new structure, inventory, map step→feature relationships, reconcile approvals, record old→new pointers and obtain authorization. Multiple steps may collapse into one feature, but must not be silently reinterpreted or duplicated.
- Never follow symlinks or unsafe paths in project validation. Keep immutable CI links or digests for large/sensitive evidence when project retention policy permits. A planned test is not an executed result. Unknown/NOT_RUN is not PASS or approval.
- Read [traceability](traceability-rules.md), [engineering integrity](engineering-integrity.md) and [manual workflow](workflow-and-handoffs.md) for cross-skill rules.
