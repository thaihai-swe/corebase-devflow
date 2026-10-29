# CoreBase DevFlow — Current architecture

**Status:** CURRENT.

## Components and trust boundaries
1. **Host (external):** model, context budget, filesystem tools, shell permissions, chat state, optional MCP integration. It does not inherit permission from a skill.
2. **Skill catalog:** 16 `skills/devflow-*/SKILL.md` instructions and stage-specific `references/` and `templates/`. Each skill reads project sources progressively and writes only its owned work product.
3. **Shared contracts:** `shared/` defines naming, source lineage, review states, acceptance evidence and handoff format. Rules are advisory until verified through project tooling and authorized review.
4. **Installer:** `install.sh` delegates to `tools/install_skills.py`; creates package-owned host files plus non-overwriting project scaffolds. The `<host>/.devflow-skills.json` manifest tracks *installed kit assets only*.
5. **Validation tools:** `tools/check_contracts.py` checks distributed files; `tools/validate_artifacts.py` checks metadata and references in generated artifacts when invoked. Neither executes application tests nor grants approval.
6. **Optional providers:** `tools/providers.py` works from an explicit local registry. Provider availability and permission are separate from correctness and trust.
7. **Adopter repository:** canonical `docs/`, `artifacts/`, source tree, test suite, Git and CI are project-owned. The kit does not implement a task DB, context compiler or scheduler.

## Ownership model
| Asset | Owner | On install | On uninstall |
|---|---|---|---|
| `<host>/skills/`, `<host>/shared/` | Package | Managed with SHA-256 manifest | Remove only unchanged owned files; conflicts block |
| `<host>/.devflow-skills.json` | Package | Generated | Removed on uninstall |
| `docs/`, `artifacts/`, `AGENTS.md` | Project | Create missing scaffolds only | Preserved |
| Source code/tests and CI | Project | Not touched | Not touched |

## Data and sequence
Selected user goal → host loads a skill and required project sources → skill produces or updates a project-owned document/code within authorized scope → host runs checks with permissions → reviewer evaluates evidence → next skill invoked explicitly by user/host. The kit never advances a persisted engine state automatically.

## Failure cases and recovery
- Missing source: mark unknown or BLOCKED; do not invent.
- Untrusted or contradictory sources: prefer user-approved canonical project documents, flag conflicts and ask for resolution when material.
- Upstream change: follow [`change-impact-rules`](../../shared/change-impact-rules.md); evidence remains historical but is not current until revalidated.
- Installer conflicts: abort before writes; back up package-managed updates; reject symlink escape and unsafe host path components.
- Host unavailable: documentation can be prepared, but execution/verification must remain NOT_RUN.

## Diagrams
See current Mermaid sources under [`diagrams/`](diagrams/) and [technical design](../design/subsystem-designs.md).
