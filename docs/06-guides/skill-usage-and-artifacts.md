# Skill Usage and Artifact Ownership — All Sixteen Skills

**Use this guide for developer-facing read/write/handoff documentation.** There is no separate Skill Input/Output Contracts runtime task. Current path mapping is in `specharness/artifacts.py` for registered artifact kinds; other outputs below are recommended paths until registered.

| Skill | Reads (project material) | Creates / updates (canonical owned artifact) | Common handoff |
|---|---|---|---|
| `devflow-product-init` | Repository, manifest, project metadata; own references/templates | Docs scaffolds, `AGENTS.md`, `.specharness/project.json` and workspace inventory | Discover / Specify |
| `devflow-product-discover` | Code, docs, tests, change history | Discovery findings under docs | Define / Specify |
| `devflow-product-define` | Discovery, product context, stakeholders | Product definition, requirements | Architecture / Specify |
| `devflow-architecture-design` | Requirements, existing architecture, ADRs | Architecture overview, component boundaries, Mermaid sources | Roadmap / Design |
| `devflow-architecture-decision` | Relevant architecture, alternatives, constraints | Proposed/accepted ADR through authorized review | Design / Architecture |
| `devflow-planning-roadmap` | Product requirements, architecture, dependencies | Roadmap and milestone dependencies | Milestone / Specify |
| `devflow-planning-milestone` | Roadmap, requirements, relevant design | Milestone requirements, development-step plan | Specify |
| `devflow-engineering-specify` | User's feature idea, code, applicable requirements/architecture, optional milestone | Feature specification (`FEAT-*` or milestone-linked) | Design |
| `devflow-engineering-design` | Feature specification, architecture, ADRs, code | Technical design | Tests |
| `devflow-engineering-tests` | Acceptance criteria, feature specification and design | Test specification and traceability | Tasks |
| `devflow-development-tasks` | Design, tests, codebase | Implementation task plan | Implement |
| `devflow-development-implement` | Approved tasks/design, current code, tests | Source changes, tests, executed evidence | Verify |
| `devflow-quality-verify` | Requirements, code, executed evidence, trace links | Verification findings/report | Next step / Release |
| `devflow-quality-release` | Verified release scope, compatibility and operations | Release readiness and decision recommendation | Release operator |
| `devflow-system-knowledge` | Approved decisions, source-grounded findings | Knowledge entries with provenance | Relevant skill |
| `devflow-system-maintain` | DevFlow packages, config, templates, diagnostics | Maintenance findings and repair recommendations | Maintainer |

Each skill loads its own `SKILL.md` first, then selectively loads `references/`, `templates/` and `examples/`. Templates are not authoritative until populated, validated and reviewed. Never overwrite a developer-owned source without authorization. The table describes intended product behavior; only parts of artifact creation/routing are automated by the current CLI.
