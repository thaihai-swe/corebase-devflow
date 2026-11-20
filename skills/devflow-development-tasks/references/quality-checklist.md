# devflow-development-tasks — quality checklist

## Stage-specific acceptance

- [ ] Each task has an outcome, source scope, dependencies and measurable completion evidence.
- [ ] Task IDs map to applicable AC and test IDs without inventing parent milestones.
- [ ] Task dependency order is acyclic or explicitly blocked.
- [ ] Unapproved design changes and missing preconditions remain visible.
- [ ] Each task's execution contract covers objective/AC, intended paths and preservation/exclusions, governing context, validation with expected results, and stop conditions for unauthorized scope, security, data or permission changes.

## Shared integrity and review

- [ ] Complete all five “Shared completion checks” in `.corebase-devflow/shared/engineering-integrity.md` for this invocation. Retrieve that section; open other policy sections only when needed.

- [ ] YAML schema version 2 validates; IDs are unique and dependencies exist without cycles.
- [ ] Authorized plan revisions preserve execution history and unrelated progress; approval is not inferred.
