# Product scope and boundaries

**Audience:** Product owners, maintainers and adopting engineering teams. **Authority:** Product scope; specific obligations are in [requirements](../02-requirements/product-requirements.md).

## Included

The kit distributes sixteen Markdown skills, each with a procedure, checklist, and template. Shared engineering contracts define project artifact ownership, handoff metadata, source selection, identifiers, change impact, and evidence. An optional Python 3.9+ standard-library installer installs those skills and creates missing project foundations; checks validate package structure and optional generated artifact shape. Optional provider integrations are disabled by default.

## Excluded

DevFlow is not a separate AI runtime, model router, scheduler, workflow daemon, subagent engine, project task database, context compactor, sandbox, managed approval service, deployment platform, or autonomous release controller. Host and CI enforce permission and execution; authorized humans decide approvals. The kit does not provide automatic stale-artifact propagation or guarantee third-party provider compatibility.

## Ownership boundary

- **Kit-owned:** `skills/`, `shared/`, installer tools, and their checksummed copies within the host directory.
- **Project-owned:** application source, tests, `docs/`, `artifacts/`, review decisions, CI configuration, and installer-created starter files.
- **External:** host model, context, shell/file permissions, Git, CI, and external provider services.

New capabilities must have a user need, an accountable contract and measurable acceptance criteria before the catalog expands.
