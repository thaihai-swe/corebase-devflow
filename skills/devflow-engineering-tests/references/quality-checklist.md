# devflow-engineering-tests — quality checklist

## Stage-specific acceptance

- [ ] Every applicable AC has at least one scenario or a documented gap.
- [ ] Scenarios specify setup, action, expected oracle and cleanup.
- [ ] Negative, boundary, security and recovery applicability is evaluated.
- [ ] Planned tests remain NOT_RUN and are not mistaken for actual execution.
- [ ] Expected outcomes are independent of implementation and assertions can detect the relevant defect; regression-red is planned when practical.
- [ ] No test is weakened, removed or skipped merely to obtain a pass; conflicts are visible for review.

## Shared integrity and review

- [ ] Complete all five “Shared completion checks” in `.corebase-devflow/shared/engineering-integrity.md` for this invocation. Retrieve that section; open other policy sections only when needed.
