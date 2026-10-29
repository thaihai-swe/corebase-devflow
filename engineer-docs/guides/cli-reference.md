> **Reference status:** This document preserves the previous design and workflow detail. The old context compiler and engineering harness are removed. Commands and machine-enforcement descriptions for those components are not current instructions. Provider catalogs and engineering methods remain part of the workflow. See [current documentation status](../README.md).

# CLI Reference — Implemented Entrypoints

**Command syntax**: `python -m specharness <action> [--root PROJECT] [flags]`  
(Or `./.devflow/devflow <action> [flags]` from an adopted target project).

---

## 1. Action Directory by Domain

### Project & Workspace Management
| Action | Description | Key Arguments |
|---|---|---|
| `init` | Initializes `.devflow/project.json` and basic workspace state | `--root PATH` |
| `workspace-plan` | Previews planned project scaffolding without mutating disk | `--root PATH` |
| `workspace-apply` | Generates standard scaffolds (`docs/00-project/`, `AGENTS.md`) | `--root PATH` |
| `workspace-validate` | Audits existing workspace files against required defaults | `--root PATH` |

### Tasks, Sources & Traceability
| Action | Description | Key Arguments |
|---|---|---|
| `task` | Registers a work item (`feature`, `step`, `milestone`, `release`) | `--id ID`, `--scope SCOPE`, `--prerequisite ID`, `--check NAME` |
| `source` | Registers an authoritative project source file with trust level | `--path RELPATH`, `--trust TRUST_CLASS`, `--required-for ID` |
| `link` | Creates a typed dependency edge (`depends_on`, `implements`, etc.) | `--parent ID`, `--child ID`, `--kind KIND` |
| `invalidate` | Traverses graph and marks all dependent work items stale | `--source PATH_OR_ID` |
| `acknowledge` | Acknowledges upstream change and clears task invalidation | `--id ID` |

### Context Compilation & Tracking
| Action | Description | Key Arguments |
|---|---|---|
| `compile` | Compiles registered sources within budget for an agent/skill | `--task ID`, `--skill SKILL`, `--budget SIZE`, `--budget-unit` (`bytes` or `characters`) |
| `context` | Returns raw assembled text payload | `--task ID`, `--skill SKILL`, `--budget SIZE`, `--budget-unit` (`bytes` or `characters`) |
| `context-explain` | Breaks down source scoring, sizes, and omission reasons | `--task ID`, `--skill SKILL`, `--budget SIZE`, `--budget-unit` (`bytes` or `characters`) |
| `delta` | Returns full context without a conversation; otherwise returns changed acknowledged sections | `--task ID`, `--skill SKILL`, `--conversation ID`, `--reset-context` |

### Workflow, Verification & Gates
| Action | Description | Key Arguments |
|---|---|---|
| `transition` | Advances task along the 12-stage lifecycle state machine | `--id ID`, `--to STATE`, `--actor ACTOR`, `--rationale TEXT` |
| `workflow-plan` | Returns a skill sequence for a workflow profile | `--workflow TYPE`, `--profile PROFILE`, `--id ID` |
| `run-check` | Executes command argv locally, capturing output and exit code | `--id ID`, `--check NAME`, `--timeout SEC`, `-- <command>` |
| `confirm-check` | Records manual review verification for a check | `--name NAME`, `--actor ACTOR`, `-- <command>` |
| `checks` | Lists registered checks and their execution configurations | `--root PATH` |
| `evidence` | Records check outcome and binds source revision digests | `--id ID`, `--check NAME`, `--status PASS/FAIL`, `--exit-code INT` |
| `gate` | Evaluates whether a work item satisfies all passing conditions | `--id ID` |
| `accept` | Transitions task directly to `ACCEPTED` after gate check passes | `--id ID` |
| `demo` | Executes scripted demonstration scenario with blocked checks | `--root PATH` |

### Skills Management & Lifecycle
| Action | Description | Key Arguments |
|---|---|---|
| `skill-begin` | Records the start of an AI skill invocation | `--skill SKILL`, `--id ID`, `--actor ACTOR` |
| `skill-finish` | Closes skill invocation, recording artifacts and status | `--invocation ID`, `--status STATUS`, `--artifact PATH` |

### Review & Assurance
| Action | Description | Key Arguments |
|---|---|---|
| `approve` | Records an explicit review statement for spec or design gates | `--id ID`, `--stage STAGE`, `--actor ACTOR`, `--role ROLE`, `--rationale TEXT` |
| `require-reviews` | Enforces required review stages on a task before advancement | `--id ID`, `--stage STAGE` |
| `audit` | Generates a project-wide compliance and gate-readiness report | `--root PATH` |
| `migration-scan` | Inventories known legacy and harness paths for manual migration review | `--root PATH` |

### Project Memory & Knowledge
| Action | Description | Key Arguments |
|---|---|---|
| `remember` | Stores a finding linked to a registered source file | `--key KEY`, `--source PATH`, `--finding TEXT`, `--actor ACTOR` |
| `recall` | Queries durable project memory entries by key | `--key KEY` |

### Installation & Host Management
| Action | Description | Key Arguments |
|---|---|---|
| `host-plan` | Previews planned skill installation path for a target host root | `--host HOST_ROOT` (default: `.agents`) |
| `install-plan` | Plans skill installation and manifest checksums | `--host HOST_ROOT` |
| `install-apply` | Copies skills and shared guidance to target host directory | `--host HOST_ROOT` |
| `install-validate` | Validates installed skill files against checksum manifest | `--host HOST_ROOT` |
| `install-uninstall` | Removes unchanged managed files; preserves files changed since install | `--host HOST_ROOT` |

### Artifact Governance
| Action | Description | Key Arguments |
|---|---|---|
| `artifact-register`| Registers a project artifact under management | `--id ID`, `--kind KIND`, `--parent ID`, `--status STATUS` |
| `artifact-show` | Displays metadata and file location for an artifact | `--id ID` |
| `artifact-status` | Updates tracking status of an existing artifact | `--id ID`, `--status STATUS` |

### Tool Providers & MCP Registry
| Action | Description | Key Arguments |
|---|---|---|
| `provider-list` | Discovers registered tool providers and MCP servers | `--root PATH` |
| `provider-check` | Verifies that a provider binary is installed and executable | `--provider ID` |
| `provider-run` | Executes a provider action; with `--task`, records task evidence | `--provider ID`, `--action ACTION`, optional `--task ID`, `-- <extra_args>` |

---

## 2. Command Examples

These are individual examples, not a complete delivery script. Referenced files and artifact registrations must exist. Strict work also requires the six-stage workflow below. Input patterns must match the target project.

```bash
# Initialize a new harness project
python -m specharness init --root /tmp/my-project

# Create and register an authoritative requirement source
mkdir -p /tmp/my-project/docs
printf '# Requirements\n' > /tmp/my-project/docs/requirements.md
python -m specharness source --root /tmp/my-project --path docs/requirements.md --trust authoritative_project --required-for FEAT-001

# Register a feature task with declared local and provider checks
python -m specharness task --root /tmp/my-project --id FEAT-001 --scope feature --check unit_tests --provider-check open-code-review:run

# Compile context for devflow-engineering-specify
python -m specharness compile --root /tmp/my-project --task FEAT-001 --skill devflow-engineering-specify --budget 25000

# Run a local automated test and capture evidence
python -m specharness confirm-check --root /tmp/my-project --name unit_tests --actor alice --input 'src/**/*.py' --input 'tests/**/*.py' -- pytest tests/unit
python -m specharness run-check --root /tmp/my-project --id FEAT-001 --check unit_tests -- pytest tests/unit

# Record a specification review approval
python -m specharness approve --root /tmp/my-project --id FEAT-001 --stage spec --artifact SPEC-001 --actor alice --role reviewer --rationale "Acceptance criteria verified"

# Run and record the declared provider check
python -m specharness provider-run --root /tmp/my-project --provider open-code-review --action run --task FEAT-001

# Evaluate verification gate
python -m specharness gate --root /tmp/my-project --id FEAT-001

# Inspect registered tool providers
python -m specharness provider-list --root /tmp/my-project
python -m specharness provider-check --root /tmp/my-project --provider open-code-review
```

## Strict runtime additions

See the [complete workflow](runtime-workflow.md) and shared runtime contract (`../../shared/runtime-contract.md`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`).

| Interface | Added arguments or behavior |
|---|---|
| `task` | New tasks use strict_v1; standard or comprehensive profile; six mandatory stages |
| `confirm-check` | Repeatable `--input` and `--exclude-input`, before `-- COMMAND` |
| `provider-inputs` | `--id`, `--provider`, `--action`, repeatable `--input` and `--exclude-input` |
| `artifact-register` | `--work-item` and optional `--path`; artifact ID remains unique |
| `approve` | Repeatable `--artifact`; strict spec/design reviews require their artifact |
| `skill-begin` | `--conversation`, `--reset-context`, `--intent`, `--budget`, `--budget-unit`, `--profile` |
| `skill-finish` | `--handoff`; READY validates outputs and advances the applicable strict stage |
| Context commands | `--budget-unit` (`bytes` or `characters`), `--intent`, `--conversation`, `--reset-context`; explain is read-only |
| `context-ack` | `--task`, `--conversation`, `--pack`; only acknowledge received content |
| `session-status` | `--task`, `--conversation` |
| `session-checkpoint` | `--task`, `--conversation`, `--objective`, `--progress`, repeatable `--blocker` and `--decision`, `--next-action` |
| `remember` | Repeatable `--tag` and `--work-item` |
| `trace-register` | `--id`, `--kind`, `--work-item`, `--source`, `--anchor`, optional `--check` |
| `coverage` | `--id`, `--format json|markdown`; findings remain advisory |

Old budget defaults remain: context uses 15,000 bytes; compile, explain, delta, and skill entry use 20,000 bytes. Legacy `budget_chars`, `used_chars`, and `size_chars` fields are deprecated compatibility fields. Use explicit byte and character fields.
