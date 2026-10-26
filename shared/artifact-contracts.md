# Artifact ownership and conventions

Skills write project-owned Markdown into the adopter's existing documentation hierarchy. Never overwrite a user document without reconciling its contents. Prefer existing paths and naming schemes; suggested defaults below.

| Artifact | Primary owner | Default location |
|---|---|---|
| Project profile | init | `docs/PROJECT_PROFILE.md` |
| Discovery report | discover | `docs/01-product/discovery.md` |
| Product vision/PRD/SRS baseline | product | `docs/01-product/`, `docs/02-requirements/` |
| System architecture | architecture | `docs/03-architecture/` |
| Milestone roadmap | roadmap | `docs/05-delivery/milestone-roadmap.md` |
| Milestone requirements and development steps | milestone | `docs/02-requirements/milestone-requirements/`, `docs/05-delivery/development-steps/` |
| Feature specification | specify | `docs/02-requirements/feature-specifications/<milestone>/` |
| Feature technical design | design | `docs/04-design/component-technical-designs/` |
| Test scenarios | tests | `docs/06-quality/test-cases/` |
| Engineering tasks | tasks | `docs/05-delivery/development-backlog/` |
| Code and implementation report | implement | existing source tree and step record |
| Verification evidence | verify | `docs/06-quality/verification/` |
| Release assessment | release | `docs/07-release-operations/` |
| Architecture decision | decision | `docs/03-architecture/architecture-decisions/` |
| Project knowledge | knowledge | `docs/knowledge/` (only if needed) |
| Skill maintenance report | maintain | skills package maintenance report |

Use frontmatter where supported: `id`, `title`, `status`, `owner`, `source_refs`, `depends_on`, `last_reviewed`. These are documentation metadata, not proof of runtime enforcement. Maintain links to existing canonical sources. A document can be DRAFT, IN_REVIEW, APPROVED, BLOCKED, STALE or SUPERSEDED; status must never be inferred as approved without a recorded decision. Do not create a second authoritative copy for convenience.
