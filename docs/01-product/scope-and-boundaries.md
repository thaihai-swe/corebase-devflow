# Scope and boundaries

## Included in current candidate

- Sixteen skill packages with local references, example handoffs and templates.
- Task and source registration, context readiness, heuristic optional context ranking, and context deltas.
- Local task lifecycle and guarded approval-stage transitions.
- Graph links, cycle rejection and transitive invalidation.
- Local check execution with captured output and source digest comparisons.
- Non-authenticated, source-scoped reviewer records and an audit report.
- Persistent knowledge entries tied to named source files.
- Conservative manifest-driven skill file installation.

## Not included as production functionality

- A model execution loop, universal tool policy sandbox, authentication or authenticated approval identity.
- Verified Claude/Codex/Cursor host adapters or remote CI attestations.
- Full repository revision attestation, code provenance guarantees, cross-platform concurrency, remote coordination or rollback of arbitrary adopter modifications.
- Complete product/step/milestone automatic lifecycle synthesis from PRDs.

## Ownership boundaries

The **host** controls model invocation, shell permissions and developer authorization. The **project repository** owns code and authoritative engineering documentation. The **harness** owns local task/context/evidence bookkeeping only within its declared execution boundary. Skills are instructions rather than trusted executable policies.
