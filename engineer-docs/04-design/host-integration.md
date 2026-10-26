# Host Integration — technical design

## Authoritative code

`host.py, registry.py and skill_installer.py`

## Responsibilities and data flow

Provides predicted skill directory paths for codex/claude/cursor and a portable file copier with ownership manifest and dry-run.

## Input/output and state considerations

The CLI calls Python functions directly, reads project-local state with `load(root)` and writes through the relevant module using `save(root)` where applicable. Source identifiers are repository-relative; actor names and skill IDs are strings. Detailed signatures and permitted values are authoritative in the modules listed above. **Do not invent additional API parameters or persistence guarantees.**

## Failure and security behavior

Public functions raise `ContractError` for invalid business inputs or return explicit blocked/incomplete statuses. External AI output is not inherently trusted or verified. The harness does not establish OS permissions or authenticate the model host.

## Current limitations and design follow-ups

host.plan returns ADAPTER_PLAN_ONLY; no live agent invocation, authentication or real host tests.

## Acceptance tests to maintain

- Normal accepted input and result structure.
- Missing, invalid, malformed and stale inputs.
- Changed upstream source/contract and negative gate behavior.
- Concurrency or failure-injection scenario when this component mutates shared state.
- Security boundary, including a check that advisory skill content cannot authorize a privileged action.

See [source requirements](./../02-requirements/software-requirements.md) and [test plan](./../07-quality/testing-strategy.md).
