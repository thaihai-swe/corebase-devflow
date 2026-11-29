# devflow-product-init — engineering procedure

## Required context and entry

Run `corebase-devflow doctor` and read `references/contract.json`.

## Work method

1. Locate project root and classify it as greenfield, brownfield, or partly initialized strictly from observable files.
2. Inventory existing docs, code, test entry points, installed host skills, and `.corebase-devflow/` runtime/version; separate installer-managed files from project-owned files.
3. Compare observed paths against the expected adopter layout (and `.corebase-devflow/paths.json` if present); distinguish missing from intentionally absent items.
4. Record only evidenced languages, build/test commands, dependencies, and conventions; mark unavailable facts `UNKNOWN` and link each observation to its source path.
5. Check `docs/project/project-profile.md` and any existing project-owned equivalent; reconcile existing content before writing, never silently create a second profile.
6. Write the canonical project profile with repository map, current state, unresolved owners, and safe next options.

## Decision rules and boundaries

- Do not replace `install.sh`, reset project-owned starter edits, invent a technology stack, or write a PRD. Installer starters supply structure, not verified facts.

## Output and handoff

Populate `templates/project-profile.md` at `docs/project/project-profile.md` (or reconciled equivalent). Return the minimum portable handoff; suggest `devflow-product-discover` or `devflow-product-define` manually.

## Acceptance checklist

- [ ] Existing project documents and installer-managed files are clearly distinguished.
- [ ] Toolchain and stack claims cite observed files or commands; unknowns marked `UNKNOWN`.
- [ ] Existing project-owned profile reconciled without silent overwrite or duplication.
- [ ] Missing paths are reported rather than marked complete; complete Shared completion checks in `.corebase-devflow/shared/policies/core-protocol.md`.
