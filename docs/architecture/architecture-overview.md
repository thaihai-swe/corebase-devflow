# CoreBase DevFlow — Current architecture

**Status:** CURRENT.

## Components and trust boundaries
1. **Host (external):** model, context budget, filesystem tools, shell permissions, chat state, optional MCP integration. It does not inherit permission from a skill.
2. **Skill catalog:** 16 explicitly user-invoked `skills/devflow-*/SKILL.md` instructions and stage-specific `references/` and `templates/`. Each skill has `references/contract.json` (inputs, progressive context, stage-owned outputs and manual next-step suggestions), reads project sources selectively and writes only its owned work product.
3. **Shared contracts:** `shared/` defines naming, source lineage, input/context rules, source authority vs instruction trust, review states, acceptance evidence and resumption-ready handoffs. Rules are advisory until verified through project tooling and authorized review.
4. **Installer:** `install.sh` delegates to `tools/install_skills.py`; creates package-owned host files plus non-overwriting project scaffolds. The `.corebase-devflow/manifest.json` manifest tracks *installed kit assets only*.
5. **Validation runtime:** `runtime/validators/check_contracts.py` checks distributed files; `runtime/validators/validate_artifacts.py` checks metadata and references in generated artifacts when invoked. Neither executes application tests nor grants approval.
6. **Optional providers:** `runtime/providers.py` works from an explicit local registry; `tools/providers.py` is a compatibility entry point. Provider availability and permission are separate from correctness and trust.
7. **Adopter repository:** canonical `docs/`, `artifacts/`, source tree, test suite, Git and CI are project-owned. The kit does not implement a task DB, context compiler or scheduler.
8. **Deterministic utilities:** `runtime/tasks/` owns canonical YAML task state. `runtime/context_harness/` provides three-level retrieval and freshness checks. Separate impact, quality and assurance modules inspect declared relationships and observed evidence. The [runtime reference](../reference/runtime-interface.md) defines module ownership and public interfaces; these utilities never invoke skills or grant human approval.

The project documentation/template kit connects these components. Eleven source templates under `workspace-assets/project-foundation/` provide stable project foundations. The fixed mapping in `runtime/common.py` aligns installer output, template validation and lifecycle diagnostics. Project-owned indexes route applicable knowledge to the Context Harness without making every document mandatory. No document database, extra task ledger or persistent context store is introduced.

## Ownership model
| Asset | Owner | On install | On uninstall |
|---|---|---|---|
| `<host>/skills/`, `.corebase-devflow/` | Package | Managed with SHA-256 manifest | Remove only unchanged owned files; conflicts block |
| `.corebase-devflow/manifest.json` | Package | Generated | Removed only when the last managed host is uninstalled |
| `docs/`, `artifacts/`, `AGENTS.md` | Project | Create missing scaffolds only | Preserved |
| Source code/tests and CI | Project | Not touched | Not touched |

## Data and sequence
User explicitly invokes one selected skill → host reads that skill's contract and required project sources, expanding on demand → skill produces or updates its owned project artifact within authorized scope → host runs permitted checks → reviewer evaluates actual evidence → user separately invokes any subsequent skill. The kit never advances a persisted engine state automatically.

## Failure cases and recovery
- Missing, stale or conflicting required/conditional source: record authority and revision uncertainty; mark UNKNOWN or BLOCKED, never fabricate completion.
- Untrusted or contradictory sources: prefer user-approved canonical project documents, flag conflicts and ask for resolution when material.
- Upstream change: follow [`change-impact-rules`](../../shared/change-impact-rules.md); evidence remains historical but is not current until revalidated.
- Installer conflicts: abort before writes; preserve modified or unowned files; reject symlink escape and unsafe host path components.
- Host unavailable: documentation can be prepared, but execution/verification must remain NOT_RUN.

## Diagrams
See the [component diagram](diagrams/component-architecture.source.md), [host boundary](diagrams/host-harness-boundary.source.md), [context flow](diagrams/context-evidence-flow.source.md) and [technical design](../design/skill-system-design.md).
