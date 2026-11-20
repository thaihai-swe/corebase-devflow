# devflow-engineering-design — quality checklist

## Stage-specific acceptance

- [ ] Interfaces include concrete inputs, outputs, errors and compatibility constraints.
- [ ] Design-to-AC mapping covers all in-scope behavior or identifies blockers.
- [ ] Existing source signatures are verified rather than assumed.
- [ ] Negative/recovery/security cases have test seams or explicit applicability decisions.

## Shared integrity and review

- [ ] Complete all five “Shared completion checks” in `.corebase-devflow/shared/engineering-integrity.md` for this invocation. Retrieve that section; open other policy sections only when needed.
