# Use cases

## UC-01 New project

Engineer defines product goals with `devflow-product-define`, establishes architecture, creates roadmap and milestone steps, then specifies, designs, tests, implements and verifies features. Many steps are currently procedural skill usage, not automated workflow creation.

## UC-02 Existing project change

Engineer runs discovery on repository and tests, registers relevant current source documents, creates a scoped task, compiles context, updates code under standard review and records verification evidence.

## UC-03 Start M04-S01

A project with an accepted M3 identifies its next development step `M04-S01`, registers authoritative M4 requirements and kernel contracts, compiles context for `devflow-engineering-specify`, and follows specification → design → tests → tasks → implementation → verification. The runtime does **not** prove that M3 truly completed unless an applicable accepted prerequisite is registered.

## UC-04 Change invalidation

When upstream source/requirements change, the developer invalidates affected work; the traceability graph propagates to dependent work. Changed sources require re-review and re-verification. Source modification by itself is not automatically a universal dependency scan.

## UC-05 Release review

Collect scope-specific acceptance results, evidence, documented exceptions, portability/security checks and sign-off. The provided CLI has no trustworthy automated production release attestation.
