# Data Design

<!-- devflow:starter -->

Link schema and migration sources. Explain transaction boundaries, retention and consistency.

## Data lifecycle

Trace each data class from collection through storage, access and deletion. Identify authoritative records, derived copies, identifiers and applicable retention decisions.

## Integrity and consistency

State which invariants must survive concurrent updates and partial failures. Describe transaction boundaries and how readers recognize incomplete or stale data.

## Migration review

Check compatibility during rollout, reconciliation of existing records, validation of transformed data and recovery options. Flag irreversible steps before execution.
