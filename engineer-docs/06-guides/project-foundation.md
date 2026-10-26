# Project Foundation Defaults

A default install with `--host` creates project-owned starter standards in `docs/00-project/`. The source of truth for these defaults is `workspace-assets/project-foundation/`; installed runtime bundles the same assets.

| File | Purpose |
| --- | --- |
| `project-context.md` | Verified repository orientation; not a second PRD |
| `glossary.md` | Project vocabulary; domain packs optional |
| `code-design.md` | Coding and design standards for developers and AI |
| `engineering-conventions.md` | Confirmed project-specific commands, versions and exceptions |

`AGENTS.md` references the project foundation. Existing target documents and `AGENTS.md` remain adopter-owned and are never overwritten by subsequent installations. The product-init skill reviews or reconciles rather than being required for scaffolding.

For direct feature-first entry, the context compiler uses applicable foundation documents as optional context and does not require a PRD, roadmap or milestone. Domain knowledge goes under `docs/00-project/domains/<domain>/` only when needed and should link to the main glossary.

Skill-specific artifact templates remain in owning skills; the harness does not install a duplicate template catalog.
