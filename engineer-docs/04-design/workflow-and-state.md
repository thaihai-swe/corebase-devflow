# Workflow And State — technical design

## Authoritative code

`workflow.py, governance.py and engine.gate/accept`

## Responsibilities and data flow

State model SELECTED → SPECIFYING → SPEC_REVIEW → SPEC_APPROVED → DESIGNING → DESIGN_REVIEW → DESIGN_APPROVED → TEST_PLANNED → TASKS_READY → IMPLEMENTING → VERIFYING → ACCEPTED, with BLOCKED branches; recorded reviews gate spec/design.

## Input/output and state considerations

The CLI calls Python functions directly, reads project-local state with `load(root)` and writes through the relevant module using `save(root)` where applicable. Source identifiers are repository-relative; actor names and skill IDs are strings. Detailed signatures and permitted values are authoritative in the modules listed above. **Do not invent additional API parameters or persistence guarantees.**

## Failure and security behavior

Public functions raise `ContractError` for invalid business inputs or return explicit blocked/incomplete statuses. External AI output is not inherently trusted or verified. The harness does not establish OS permissions or authenticate the model host.

## Current limitations and design follow-ups

engine.accept can set ACCEPTED directly after gate PASS; therefore one cannot claim an unbypassable state-machine-only acceptance path. Gate and workflow entrypoints need reconciling for production.

## Acceptance tests to maintain

- Normal accepted input and result structure.
- Missing, invalid, malformed and stale inputs.
- Changed upstream source/contract and negative gate behavior.
- Concurrency or failure-injection scenario when this component mutates shared state.
- Security boundary, including a check that advisory skill content cannot authorize a privileged action.

See [source requirements](./../02-requirements/software-requirements.md) and [test plan](./../07-quality/testing-strategy.md).
