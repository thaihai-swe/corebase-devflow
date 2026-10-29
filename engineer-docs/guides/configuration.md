> **Reference status:** This document preserves the previous design and workflow detail. The old context compiler and engineering harness are removed. Commands and machine-enforcement descriptions for those components are not current instructions. Provider catalogs and engineering methods remain part of the workflow. See [current documentation status](../README.md).

# Configuration Reference

CoreBase DevFlow stores local project state and configurations in JSON files under `.devflow/` and `shared/`.

---

## 1. Project Metadata (`.devflow/project.json`)

| Field | Managed Via | Purpose / Description |
|---|---|---|
| `schema` | `init` command | State schema version marker (currently `2`) |
| `tasks` | `task`, `transition`, `accept` | Registered tasks, states, scopes, prerequisites, checks, and acceptance status |
| `sources` | `source` command | Relative file paths, trust classification, SHA-256 digests, and task mappings |
| `evidence` | `run-check`, `evidence` | Executed check records, exit codes, output logs, durations, and source snapshots |
| `provider_checks` | `task --provider-check` | Provider actions that must pass before task acceptance; each run is recorded under that task's evidence |
| `links` | `link`, `invalidate` | Typed directed dependency edges (`depends_on`, `implements`, `verifies`, `derives_from`) |
| `approvals` | `approve` command | Source-scoped review records (stage, actor, role, rationale, source snapshot) |
| `workspace` | `workspace-apply` | Scaffold configuration tracking foundation documents |
| `artifacts` | `artifact-register` | Formally registered deliverables and their lifecycle status |

### Source Trust Classes
- `authoritative_project`: Official project requirements, architecture baselines, and specs.
- `trusted_configuration`: Repository configuration files (`pyproject.toml`, manifests).
- `source_code`: Application source code under development.
- `untrusted_external`: User chat notes, external downloads, and third-party inputs.

---

## 2. Tool Providers Registry (`shared/tool-providers-registry.json`)

Tool providers and MCP servers can be configured in `shared/tool-providers-registry.json` (or overridden locally in `.devflow/providers.json`):

```json
{
  "providers": [
    {
      "id": "open-code-review",
      "category": "review",
      "executable": "ocr",
      "description": "Deterministic code review and rule resolution",
      "guide": "docs/00-project/providers/open-code-review.md",
      "actions": {
        "run": ["ocr", "review", "--audience", "agent"]
      }
    },
    {
      "id": "codebase-memory-mcp",
      "category": "mcp",
      "executable": "codebase-memory-mcp",
      "description": "Model Context Protocol server for indexing repository symbols",
      "guide": "docs/00-project/providers/codebase-memory-mcp.md",
      "actions": {
        "index": ["codebase-memory-mcp", "index", "."]
      }
    }
  ]
}
```

- **Categories**: `review`, `code-intelligence`, `security-scan`, `mcp`.
- **Modes**: `required` makes a missing provider executable an error for a direct run; `optional` returns `DEFERRED`. A provider mode alone does not add a gate requirement. Declare a task requirement with `task --provider-check PROVIDER:ACTION`; `gate` then requires a passing task-scoped run. Without `--task`, `provider-run` keeps its direct-run behavior and does not record task evidence.

## Strict task and context records

Schema version remains 2. New task records have `acceptance_policy: strict_v1`, a profile, completed delivery stages, and stage input/output snapshots. Records without the policy retain legacy behavior. No automatic conversion occurs.

Confirmed checks contain exact argv, input patterns, and exclusion patterns. Provider checks carry their own task-scoped inputs. Evidence contains input and source snapshots, command configuration, a stable run ID, timestamp, and an optional diagnostic Git revision. `evidence_runs` retains history; `evidence` remains the latest lookup.

Artifact records can identify their work item separately from their artifact ID. Reviews contain source and artifact snapshots. `conversation_sessions` stores acknowledged section manifests, pending packs, and checkpoints. Legacy session records remain readable and are not reused as conversation acknowledgment. `traces` stores explicit source-linked definitions for advisory coverage. Knowledge records can declare tags and work items.

Register required project files with `source`; read other files through host tools. The compiler does not support project-specific selection overrides. Unknown project-state keys are preserved.
