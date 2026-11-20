# devflow-system-maintain — engineering procedure

## Required context and entry

The user must explicitly invoke `devflow-system-maintain`. Read `references/contract.json`, resolve mandatory sources and conditional applicability, and record their authoritative paths and revisions. Apply relevant sections of `.corebase-devflow/shared/context-selection.md`; resolve partial retrieval and freshness blockers before completion claims. A missing, stale or contradictory mandatory source is a **BLOCKER**, not permission to invent it. Preserve the existing project’s IDs, file ownership and accepted decisions.

## Work method

1. Classify scope as installed-project diagnostics or source-kit maintenance; identify which files are installer-managed and which are project-owned.
2. Read the central manifest, skill contract(s), shared rules, relevant installer source and current test tooling; do not assume missing legacy policy files should be restored.
3. Reproduce the reported fault non-destructively, recording exact command/environment and the observed condition without using fabricated PASS claims.
4. For source-kit changes, modify canonical source once and rerun contract, runtime and packaging checks; avoid per-skill copies of shared Python logic.
5. For installed-project diagnostics, report changes needed upstream rather than editing managed files directly and breaking checksums.
6. Assess migration, backward compatibility, multi-host ownership and uninstall conflicts; preserve existing user changes and deleted files.
7. Produce diagnostics distinguishing confirmed defects, suspected causes, rejected hypotheses, safe fixes and unavailable validation; no app-code work.

- For an installed project, run `corebase-devflow doctor` as an optional read-only preflight. Inspect reported manifest drift and starter status without modifying project-owned documents or invoking additional skills.

- When user-supplied retrospective evidence is available, validate optional source-backed feedback with `corebase-devflow assurance feedback --record FILE`; do not store feedback automatically or assume the recommended change is approved.

## Documentation ownership and applicability

Check foundation mappings, template quality, canonical document ownership and selective retrieval during source-kit maintenance. Diagnose alternate layouts before initialization; preserve project-owned files and explicit --no-init semantics. Missing or unfinished starters are gaps, not permission to reset documentation.

## Decision rules and boundaries

- Do not modify the adopter application or treat installed runtime files as editable source-kit authority.
- Keep facts, proposals, checks and approval distinct. Inspect the repository before structural claims.
- Use bounded `corebase-devflow context` checks when needed. They cannot grant semantic approval or invoke skills. Unavailable checks are NOT_RUN.
- If evidence invalidates an accepted input, report its owner and impacted work IDs. Do not edit another skill's authoritative artifact.

## Output and handoff

Populate `templates/skill-diagnostics.md` at the contract’s `outputs[0].default_path` unless the project has an established canonical destination. Validate against `references/quality-checklist.md`, report gaps, and provide a compact handoff containing ID, exact source revisions, changed files, observed checks, blockers and suggested **manual** next skill.
