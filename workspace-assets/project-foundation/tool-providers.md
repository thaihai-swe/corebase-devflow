---
providers:
  context-optimization:
    active: none
    mode: optional
  code-intelligence:
    active: none
    mode: optional
  code-review:
    active: none
    mode: optional
---

# Optional engineering tools

Status: NOT_STARTED
Owner: project maintainers
Approval: NOT_APPROVED

## Purpose and maintenance

Project maintainers review selections and record a decision before activation or changes. Start with native tools. Pick at most one provider per purpose only when needed. Replace `none` under the relevant category with the exact ID. Selection does not install software, authorize commands, enable plugins or establish readiness.

| Purpose | ID | Boundary |
|---|---|---|
| `context-optimization` | `context-mode` | Local host plugin for bulky output. Verify hooks, permissions, storage and isolation in the host. No DevFlow action or hosted Gateway. |
| `code-intelligence` | `gitnexus` | Explicit graph queries; check index freshness and confirm results against source. |
| `code-review` | `open-code-review` | Advisory review only. Authorize model-backed actions separately. |

Use `corebase-devflow providers list --preferred` and `providers check --provider ID` from the project root. `available` means executable on PATH, not functional integration. Before a CLI run review the project registry and arguments, obtain permission and explicitly acknowledge `--trust-project-registry`. There is no sandbox. With `--work-id`, cite the returned redacted evidence path and digest. Missing CLI executables return `DEFERRED` in `optional` mode or `BLOCKED` in `required` mode on run. Host readiness is checked separately. Never replace original checks, exit codes, approvals or evidence with summaries.

Use project-native commands for lint, format and tests. Older projects may retain `review` instead of `code-review` (never both), `code-intelligence: ruff` or `mcp: codebase-memory-mcp` selections. No migration is automatic.

## Before activation

Record version, scope, verified commands, permissions, network and retention boundaries, credential references (never secrets), failure handling and rollback. Revert `active` to `none` to deselect; independently disable any host hooks and manage retained indexes in the host.
