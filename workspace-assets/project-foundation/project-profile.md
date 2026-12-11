---
type: ProjectProfile
status: NOT_STARTED
owner: devflow-product-discover
sources: []
approval: NOT_APPROVED
---

# Project Profile

## Purpose and maintenance

Keep a concise project identity and route readers to the current canonical sources. Detailed product needs, requirements, architecture and work state belong in their respective documents, not this profile.

## Project identity and scope (required)

- Project name: UNKNOWN
- Purpose and intended users: UNKNOWN
- Scope summary and exclusions: UNKNOWN
- Greenfield or brownfield basis: UNKNOWN

## Repository and entry points (required)

- Stack & runtime: UNKNOWN (update during `devflow-product-discover`)
- Build / lint / test commands: UNKNOWN

Record observed paths and commands; do not impose a source layout. A recorded command is not permission to execute it or a configured quality gate.

| Concern | Observed path or command | Source / revision | Confirmed or unknown |
|---|---|---|---|

Include source-code roots, test locations, build/test entry points, supported language versions and dependencies. Leave unobserved facts UNKNOWN; separate commands found in configuration from commands actually executed.

## Canonical project document index (required)

The paths below are defaults, not evidence that the documents apply or are complete. Reconcile established project equivalents before selecting authority; never silently duplicate, move or merge them.

| Concern | Canonical default | State |
|---|---|---|
| Navigation | `docs/README.md` | NOT_STARTED |
| Standards & code design | `docs/project/conventions.md` | NOT_STARTED |
| Terminology | `docs/project/glossary.md` | NOT_STARTED |
| Product | `docs/product/product-definition.md` | NOT_STARTED |
| Project requirements | `docs/product/requirements.md` | NOT_STARTED |
| Domain model & business rules | `docs/product/domain-model.md` | Created on demand |
| Architecture & shared design | `docs/architecture/overview.md` | NOT_STARTED |
| Security & threat model | `docs/architecture/security.md` | Created on demand |
| Data model & schemas | `docs/architecture/data-model.md` | Created on demand |
| Public API & integrations | `docs/architecture/api.md` | Created on demand |
| Harness configuration | `.corebase-devflow/config/tool-providers.md` | NOT_STARTED |
| Quality gates | `.corebase-devflow/config/quality-gates.json` | Created on demand |
| Optional delivery roadmap | `docs/delivery/milestone-roadmap.md` | Created on demand |
| Active development work | `artifacts/work/{work-id-and-name}/requirements.md` | Created on demand |

## Confirmed facts and unknowns (required)

| Fact or unresolved question | Source / revision | Confidence or status | Owner / next check |
|---|---|---|---|

## Review and freshness (required)

- Inspected paths and revision: UNKNOWN
- Actual checks and evidence: NOT_RUN
- Review decision and authority: NOT_APPROVED
- Recheck when repository entry points or canonical documentation paths change.
