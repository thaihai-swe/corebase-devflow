# Data and control flows

## Context flow

1. `init` creates `.specharness/project.json`.
2. `source` registers relative source path, trust class, content digest and required task IDs.
3. `compile` loads the selected task and skill, hashes sources and assembles mandatory then ranked optional inputs.
4. Result reports `READY` or `CONTEXT_INCOMPLETE`; chosen context must be consumed by the AI host explicitly.
5. `delta` compares selected context with the prior session snapshot; removed/changed source entries surface as deltas.

## Verification flow

1. Register a task and declared checks; optionally register prerequisite tasks and required reviews.
2. `run-check` runs a local command in the project and records result and source digests.
3. `gate` checks dependencies, evidence origin/verified bit, required reviews, stale sources and invalidation.
4. `transition` advances allowed states, with review and acceptance checks at key transitions.
5. Upstream change prompts an explicit `invalidate` to mark transitive dependents stale.

**Limitation:** successful test evidence is scoped to registered sources, not an authenticated Git commit or secure CI attestation.
