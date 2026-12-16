# Current skill catalogue

DevFlow provides 16 Markdown skills. Skills are the primary interface for engineering work—each skill invokes the internal `./.corebase-devflow/bin/corebase-devflow` runtime on the user's behalf to assemble bounded context, store task state, and evaluate configured gates. The host supplies model access and tools for each explicit skill invocation.

## Delivery workflow

For standalone work, use the relevant skills in this order:

`devflow-engineering-specify` → `devflow-engineering-design` → `devflow-engineering-tests` → `devflow-development-tasks` → `devflow-development-implement` → `devflow-quality-verify`.

Every skill requires a separate explicit user invocation. The order is a risk-based guide, not a scheduler or a mandatory waterfall. Start at a later skill when its prerequisites already exist. Review each artifact and handoff before continuing. See [workflow and handoffs](../../shared/policies/workflow-and-handoffs.md) and [artifact ownership](../../shared/policies/artifact-contracts.md).

## Skills

| Skill | Use it to | Main output |
|---|---|---|
| [devflow-product-discover](../../skills/devflow-product-discover/SKILL.md) | Orient in a repository, reconcile project foundations, and inspect code, tests, config, and docs | Project profile and/or source-linked discovery report |
| [devflow-product-define](../../skills/devflow-product-define/SKILL.md) | Define product goals, scope, users, and requirements | Product definition with links to canonical requirements |
| [devflow-architecture-design](../../skills/devflow-architecture-design/SKILL.md) | Describe system boundaries, components, and data flows | Architecture overview |
| [devflow-architecture-decision](../../skills/devflow-architecture-decision/SKILL.md) | Compare options and record an architecture decision | Decision record |
| [devflow-planning-roadmap](../../skills/devflow-planning-roadmap/SKILL.md) | Sequence outcomes into milestones | Roadmap |
| [devflow-planning-milestone](../../skills/devflow-planning-milestone/SKILL.md) | Coordinate independent work paths and dependencies | Optional milestone plan and scoped requirements |
| [devflow-engineering-investigate](../../skills/devflow-engineering-investigate/SKILL.md) | Reproduce unknown bugs/incidents, test hypotheses, and isolate root cause without editing code | Investigation report (`investigation.md`) and diagnostic logs under `evidence/` |
| [devflow-engineering-specify](../../skills/devflow-engineering-specify/SKILL.md) | Define behavior, boundaries, and acceptance criteria | Standalone requirements.md |
| [devflow-engineering-design](../../skills/devflow-engineering-design/SKILL.md) | Design implementation contracts and component changes | Technical design |
| [devflow-engineering-tests](../../skills/devflow-engineering-tests/SKILL.md) | Plan tests for requirements and design | Test specification; this is a plan, not execution evidence |
| [devflow-development-tasks](../../skills/devflow-development-tasks/SKILL.md) | Break approved work into ordered implementation tasks | Implementation task plan |
| [devflow-development-implement](../../skills/devflow-development-implement/SKILL.md) | Implement code and record actual commands and results | Code changes and JSON ledger execution fields (or bounded small-fix evidence) |
| [devflow-quality-verify](../../skills/devflow-quality-verify/SKILL.md) | Review specification correctness and engineering correctness separately | Verification report and recommendation |
| [devflow-quality-release](../../skills/devflow-quality-release/SKILL.md) | Assess release evidence, compatibility, and open risks | Release-readiness assessment |
| [devflow-system-knowledge](../../skills/devflow-system-knowledge/SKILL.md) | Store durable, source-linked project findings | Project knowledge record |
| [devflow-system-maintain](../../skills/devflow-system-maintain/SKILL.md) | Review skill-package consistency and report findings | Kit diagnostics and optional repair guidance; not application maintenance |

## Project entry paths

- **New project:** product-discover → product-define → architecture-design as needed. Add roadmap and milestone planning only when useful.
- **Existing project:** product-discover → specify → design → tests → tasks → implement → verify.
- **Quick bounded fix (`quick`):** specify (with stage omissions) → implement → verify.
- **Unknown bug / incident (`debug`):** engineering-investigate → specify → implement → verify.
- **Known feature (`standard`):** specify → design → tests → tasks → implement → verify.
- **High-risk change (`high-risk`):** specify → design (+ architecture-decision as needed) → tests → tasks → implement → verify → quality-release.
- **Release assessment:** quality-verify → quality-release.

Use the full `devflow-` skill name in the host. Discovery and slash-command behavior depend on the host. Supporting skills—architecture-decision, system-knowledge, and system-maintain—can be used when needed.

## Handoffs and evidence

Each handoff should name the work item, source paths and revisions, output paths, decisions, assumptions, blockers, required approvals, and next skill. Use existing project paths where possible. Suggested default ownership is in [artifact-contracts.md](../../shared/policies/artifact-contracts.md).

Record actual commands, environment, result, and evidence. A planned check is not a test result. A generated report is not an approval. The project CI and authorized reviewers control acceptance. See [approvals and evidence](../../shared/policies/approvals-and-done.md#approvals-and-evidence-based-gates).

## Change impact

When a source changes, inspect the diff, compare affected artifacts with their sources (`impact analyze` and `task refresh`), identify downstream requirements, designs, tasks, and checks, and mark affected work as stale or needing review. Rerun relevant checks through the host or CI and record who reviewed the updated evidence. Staleness detection runs deterministically on demand when invoked; there is no background invalidation daemon.
