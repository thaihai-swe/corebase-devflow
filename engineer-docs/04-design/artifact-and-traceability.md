# Artifact And Traceability — technical design

## Authoritative code

`engine.add_task/add_source/link/invalidate`

## Responsibilities and data flow

Tasks have scope, prerequisites and checks; sources record trust and digest; directed typed links connect artifacts and reject cycles; explicit invalidation propagates to reachable child nodes.

## Input/output and state considerations

The CLI calls Python functions directly, reads project-local state with `load(root)` and writes through the relevant module using `save(root)` where applicable. Source identifiers are repository-relative; actor names and skill IDs are strings. Detailed signatures and permitted values are authoritative in the modules listed above. **Do not invent additional API parameters or persistence guarantees.**

## Failure and security behavior

Public functions raise `ContractError` for invalid business inputs or return explicit blocked/incomplete statuses. External AI output is not inherently trusted or verified. The harness does not establish OS permissions or authenticate the model host.

## Current limitations and design follow-ups

Coverage completeness depends on manually registering all relevant edges/sources; no semantic discovery or canonical PRD parser.

## Acceptance tests to maintain

- Normal accepted input and result structure.
- Missing, invalid, malformed and stale inputs.
- Changed upstream source/contract and negative gate behavior.
- Concurrency or failure-injection scenario when this component mutates shared state.
- Security boundary, including a check that advisory skill content cannot authorize a privileged action.

See [source requirements](./../02-requirements/software-requirements.md) and [test plan](./../07-quality/testing-strategy.md).
