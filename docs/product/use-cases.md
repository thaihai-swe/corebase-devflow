# Users and use cases

**Primary users:** software developers working through AI coding hosts; technical leads approving contracts; reviewers checking engineering evidence; kit maintainers maintaining skills and installation behavior.

| Use case | Entry | Expected deliverable | Acceptance boundary |
|---|---|---|---|
| Greenfield product | `devflow-product-init` → discover/define | Project foundations, scope, initial requirements | User confirms product choices |
| Known feature | `devflow-engineering-specify` | AC-linked feature through verification | Actual test evidence, human review |
| Milestone program | `devflow-planning-roadmap` → milestone | Ordered work with explicit dependencies | Optional milestone status depends on referenced work and integration evidence |
| Brownfield change | `devflow-product-discover` | Existing behavior/impact then scoped delivery | Regression and compatibility evidence |
| Targeted bug | Investigation and `devflow-engineering-tests` | Reproduction, regression test, fix | Previously failing case observed passing |
| Architecture change | `devflow-architecture-decision` | Decision and impacted contracts | Authorized change decision |
| Interrupted work | Inspect current revision and artifacts | Resume from earliest affected stage | Revalidate stale evidence |
| Kit maintenance | `devflow-system-maintain` | Kit diagnostics or targeted repair | Maintainer tests and review |

Representative project prompts are in [practical examples](../user-guide/practical-examples.md). These are examples, not evidence that an external project was executed.
