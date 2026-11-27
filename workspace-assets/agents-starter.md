# Project Agent Instructions

Status: NOT_STARTED
Owner: project maintainers
Approval: NOT_APPROVED

## Project quick map

- **Stack & runtime:** UNKNOWN (update during `devflow-product-init`)
- **Build / lint / test commands:** UNKNOWN
- **Documentation index:** [docs/README.md](docs/README.md)
- **Project profile:** [docs/project/project-profile.md](docs/project/project-profile.md)
- **Work artifacts root:** `artifacts/{work-id-and-name}/`

## Engineering & DevFlow rules

- **Evidence first:** Inspect code, callers, and tests before editing. Never invent paths, APIs, approvals, or test outcomes. Mark missing facts `UNKNOWN` or `NOT_RUN`.
- **Minimal scoped edits:** Change only what the request authorizes. Preserve public contracts and existing user work. Run relevant checks and read actual output/exit codes before claiming completion.
- **Safety:** Require explicit user approval before destructive Git operations, large deletions, irreversible migrations, or production/security changes. Never expose secrets in logs or artifacts.
- **CoreBase DevFlow skills:** Each `devflow-*` skill requires a separate explicit user invocation (`$devflow-*` or `/devflow-*`). Follow `.corebase-devflow/shared/core-protocol.md` and the selected skill's `references/contract.json`. Do not auto-chain skills or treat `NOT_STARTED` starters as approved constraints.
- **Deterministic utilities:** Use `./.corebase-devflow/bin/corebase-devflow` for bounded retrieval (`context get` / `context assemble`), canonical task updates (`task`), and validation (`check --work-id ID`, `doctor`).
