# Glossary

| Term | Meaning |
|---|---|
| Skill | A host-consumed Markdown instruction bundle with one scoped responsibility |
| Host | External AI coding product that supplies model/context/files/tools/permissions |
| Shared contract | Common, normative naming/evidence/handoff rule for DevFlow skills |
| Adopter project | Repository where skills are installed and project artifacts are generated |
| Managed asset | Installed kit skill/shared file tracked by SHA-256 ownership manifest |
| Scaffold | Missing project-owned starter file created without overwriting existing content |
| Artifact | Durable project work product with an identifiable owner and source references |
| Work ID | Stable identifier connecting requirements, scenarios, tasks and evidence; independent of milestone membership (for example FEAT-001, BUG-001, EN-001); preserve existing IDs |
| Milestone | Optional coordination record that references standalone work paths and dependencies without owning their folders |
| Release readiness | Independent assessment of intended release scope, not milestone completion or approval |
| Acceptance criterion (AC) | Observable required behavior for the work item |
| Test scenario | Planned positive/negative case; not executed evidence |
| Evidence | Observed command/CI result with source revision and reproducible reference |
| Handoff | Recorded inputs, outputs, state, blockers and next skill |
| Stale | Evidence or artifact requires reassessment after its source changed |
| Reviewer approval | Authorized decision made outside DevFlow skill text |

State dimensions and compatibility aliases are defined once in [engineering integrity](../../shared/engineering-integrity.md) and [task workflow](../../shared/task-workflow.md). Document progress, implementation progress, verification, source freshness, executed checks and human approval are separate. REVIEWED does not establish acceptance, and STALE does not mean SUPERSEDED.
