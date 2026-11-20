# devflow-engineering-tests — engineering procedure

## Required context and entry

The user must explicitly invoke `devflow-engineering-tests`. Read `references/contract.json`, resolve mandatory sources and conditional applicability, and record their authoritative paths and revisions. Apply relevant sections of `.corebase-devflow/shared/context-selection.md`; resolve partial retrieval and freshness blockers before completion claims. A missing, stale or contradictory mandatory source is a **BLOCKER**, not permission to invent it. Preserve the existing project’s IDs, file ownership and accepted decisions.

## Work method

1. Enumerate all current AC IDs and relevant design decisions; classify externally observable outcomes versus internal invariants.
2. Write positive, negative, boundary, authorization/security and recovery scenarios according to applicability; explain deliberate omissions.
3. For each scenario specify fixture/setup, exact action/input, deterministic expected outcome, cleanup and environment dependencies.
4. Define each expected outcome and meaningful assertion from AC, a trusted specification or independently derived example, not from the implementation under test. Avoid circular assertions, assertions that cannot detect the defect, and checks that only confirm execution. For a regression, plan a focused test that demonstrates the reported failure before the fix when practical; document when this is impractical.
5. Map scenario IDs to AC IDs and requirement IDs, checking for uncovered criteria and untestable ambiguity.
6. Distinguish unit, integration, contract, end-to-end and nonfunctional checks; include exact command when known, otherwise NOT_SPECIFIED.
7. Publish planned scenarios only with status NOT_RUN, ownership and downstream task implications; execution evidence belongs to implementation/verification.

- For each governing acceptance criterion, define a test oracle. Compare acceptance ID references using `corebase-devflow assurance consistency --work-id WORK_ID`; explain unresolved gaps rather than inventing executable evidence.

## Documentation ownership and applicability

Use applicable project testing and security conventions with work ACs and relevant design references. Keep planned tests under the canonical work folder; do not create duplicate project requirements or treat template guidance as an acceptance oracle.

## Decision rules and boundaries

- Do not claim tests executed or mark a planned scenario as passing. Do not prescribe weakening, removing or skipping existing tests to obtain a pass; surface conflicting or obsolete tests for review.
- Keep facts, proposals, checks and approval distinct. Inspect the repository before structural claims.
- Use bounded `corebase-devflow context` checks when needed. They cannot grant semantic approval or invoke skills. Unavailable checks are NOT_RUN.
- If evidence invalidates an accepted input, report its owner and impacted work IDs. Do not edit another skill's authoritative artifact.

## Output and handoff

Populate `templates/test-specification.md` at the contract’s `outputs[0].default_path` unless the project has an established canonical destination. Validate against `references/quality-checklist.md`, report gaps, and provide a compact handoff containing ID, exact source revisions, changed files, observed checks, blockers and suggested **manual** next skill.
