# Code Design

<!-- devflow:starter -->

Record reusable implementation conventions and scoped exceptions with local examples. Link component-specific behavior to its design and system-wide decisions to the governing architecture record.

## Recommended practices

Start with the smallest design that satisfies the observable behavior. Introduce a shared abstraction when the callers share a reason to change, not merely similar syntax.

## Modularity and dependencies

Group related behavior with the data it protects. Expose the smallest useful interface. Keep dependency direction explicit and check for cycles. Prefer composition when behaviors vary independently; use inheritance only when callers can substitute the subtype safely.

## Interface design

Describe inputs, outputs, side effects, ownership and failure behavior. Identify consumers before changing defaults or removing fields. Treat a change in timing or error semantics as a potential compatibility change even when the signature stays the same.

## State and resources

Identify who can mutate state, which invariants must hold and when updates become visible. For shared state, examine concurrent writes and interrupted operations. Release acquired resources on every exit path.

## Design review

Can a caller recover from partial failure? Can the important behavior be tested without unrelated services? What existing callers need migration? Link local examples and approved exceptions by module.

## Error handling

Distinguish invalid input, conflicts, unavailable dependencies and unexpected faults. Define caller-visible outcomes without leaking sensitive details. Preserve diagnostic causes and release resources on failure. Bound retries and repeat only safe operations. For partial writes, establish the outcome and restore consistency before retrying. Link specific error contracts from the affected interface or component.
