# Artifact ownership and conventions

Skills write project-owned Markdown into the adopter's existing documentation hierarchy. Never overwrite a user document without reconciling its contents. Prefer existing paths and naming schemes; suggested defaults below.

| Artifact | Primary owner | Default location |
|---|---|---|
| Project profile | init | `docs/00-project/project-profile.md` |
| Discovery report | discover | `docs/01-product/discovery.md` |
| Product definition (links to the canonical SRS when present) | product | `docs/01-product/product-definition.md` |
| System architecture | architecture | `docs/03-architecture/architecture-overview.md` |
| Milestone roadmap | roadmap | `docs/05-delivery/milestone-roadmap.md` |
| Milestone requirements and development steps | milestone | `docs/02-requirements/milestone-requirements/`; `docs/05-delivery/development-steps/{milestone-name}/{development-step-name}.md` |
| Feature specification | specify | `artifacts/{feature-or-step-id}/feature-specification.md` |
| Feature technical design | design | `artifacts/{feature-or-step-id}/technical-design.md` |
| Test scenarios | tests | `artifacts/{feature-or-step-id}/test-specification.md` |
| Engineering tasks | tasks | `artifacts/{feature-or-step-id}/implementation-tasks.md` |
| Code and implementation report | implement | existing source tree and `artifacts/{feature-or-step-id}/implementation-record.md` |
| Verification evidence | verify | `artifacts/{feature-or-step-id}/verification-report.md` |
| Release readiness assessment (advisory; never approval) | release | `artifacts/{work-id}/release-readiness.md` |
| Architecture decision | decision | `docs/03-architecture/decisions/` |
| Project knowledge | knowledge | `docs/00-project/memory/` (only if needed) |
| Skill diagnostics (kit-only) | maintain | `artifacts/{work-id}/skill-diagnostics.md` |

Use minimal frontmatter when supported: `work_id`, `id`, `title`, `status`, `owner`, `source_refs`, `depends_on`, `last_reviewed`. Do not fabricate values; use `UNKNOWN` or `NOT_RUN` when applicable. These are documentation metadata, not enforced permissions or approvals. Maintain links to existing canonical sources. A document can be DRAFT, IN_REVIEW, APPROVED, BLOCKED, STALE or SUPERSEDED; status must never be inferred as approved without a recorded decision. Do not create a second authoritative copy for convenience.

## Planning terminology and artifact hierarchy

- **Milestone**: a delivery outcome or capability group, e.g. `M01-core-task-management`. It is optional for standalone features.
- **Development step**: a bounded, sequenced engineering deliverable *within* a milestone, e.g. `M01-S01-task-records`; save its plan to `docs/05-delivery/development-steps/M01-core-task-management/M01-S01-task-records.md`.
- **Backlog**: the ordered or prioritized *implementation tasks* to complete the selected feature or step. It is not another milestone or development step. Save task plans to `artifacts/M01-S01-task-records/implementation-tasks.md` (or `artifacts/FEAT-001/implementation-tasks.md`).
- Engineering-specify, engineering-design, engineering-tests, development-tasks, and development-implement own artifacts rooted under `artifacts/{feature-or-step-id}/`. Source code remains in the project's established source tree.
- Do not create `DOCUMENTATION_MANIFEST.md`. Project navigation belongs in `docs/README.md`; record artifact status in the canonical documents.

## Persistence, evidence and ownership boundaries
- `docs/`: developer-owned, durable project documents, including memory in `docs/00-project/memory/`; `code-design.md` belongs at project level.
- `artifacts/{id}/`: developer-owned, durable feature or step specifications, designs, tasks, implementation records and verification reports; `evidence/` contains actual execution artifacts or persistent references.
- The kit installs a lightweight read-only utility launcher, not a task database, conversation cache, or skill execution engine. The host manages context and command execution.
- The installer records each host’s owned skills and a single shared `.corebase-devflow/` utility runtime in `.corebase-devflow/manifest.json`. Scaffolds are project-owned. Conflicts block upgrades and uninstall; never overwrite modified or unowned files.
- Planned scenarios live in canonical `artifacts/{id}/test-specification.md`, with real execution evidence in `artifacts/{id}/evidence/` and summary in `verification-report.md`.

For canonical cross-skill ID, evidence, change-impact and resume rules, see [engineering integrity](engineering-integrity.md).
