# Choose the next DevFlow skill

Start by inspecting the current source tree and `artifacts/{work-id-and-name}/` before writing new artifacts. Choose quick fix, standard change or high-risk change by actual scope and risk using the [mode criteria and evidence](../workflows/workflow-overview.md#choose-a-risk-based-mode). Use the shortest route that still meets security, approval and evidence requirements. Escalate to a safer mode when risk or scope grows; the mode does not invoke skills or waive gates.

| Intent | Begin with | Follow through | Stop if |
|---|---|---|---|
| New product | `devflow-product-init` | discover, define, architecture, plan | Product scope is unknown |
| New feature | `devflow-engineering-specify` | design, tests, tasks, implement, verify | Requirements or approval are missing |
| Small bug | `devflow-engineering-tests` | regression test, implement, verify | Root cause unknown; expand investigation first |
| Architecture decision | `devflow-architecture-decision` | change-impact update, design, targeted verification | Decision authority is unresolved |
| Existing system exploration | `devflow-system-knowledge` | choose feature/bug route | Source revision unknown |
| Milestone | `devflow-planning-milestone` | standalone work cycles and integration verification | Dependencies unresolved |
| Release | `devflow-quality-verify` | `devflow-quality-release` | Security/critical tests are not PASS |
| Maintain the DevFlow kit itself | `devflow-system-maintain` | package tests, review, release evidence | Maintainer approval absent |

## Resume after interruption

1. Read existing canonical work artifacts, repository Git revision, tasks, and last evidence.
2. Reconcile actual changed files and pending decisions; do not recreate existing approved outputs.
3. Mark affected prior test evidence STALE when upstream requirements or code have changed.
4. Continue with the earliest impacted stage only and state missing inputs instead of guessing.
5. End each stage with work ID, output paths, source refs, test/evidence states, reviewer, blockers and the next stage's entry conditions.

Every skill requires a separate explicit user invocation. A small workflow can reuse an existing design and specification, but never skip applicable security, approval, or verification checks. For new standalone work, specify creates requirements.md first. Read an existing applicable project SRS; do not invent an SRS, roadmap, or milestone as a prerequisite. Milestone membership does not determine work IDs or folders.
