---
type: DiscoveryReport
work_id: UNKNOWN
status: DRAFT
owner_skill: devflow-product-discover
sources: []
approval: NOT_APPROVED
---

# Discovery Report — [work ID]

## Discovery questions and boundaries
- Questions & stakeholders: UNKNOWN
- Evidence criteria: UNKNOWN

## Finding ledger
- For targeted reverse engineering, run `workflow inventory --module PATH` on the selected service. Trace one request from entry through domain decisions, data writes and outbound contracts to a test. Cite each edge and mark unresolved consumers UNKNOWN. Do not extrapolate beyond the inspected path.
- For practices discovery, compare instructions and CI with representative examples and counterexamples. Record disagreements and a proposed owner question separately from the system trace. Frequency is not approval.
| Finding ID | Observation / claim | Source + revision | Confidence (`OBSERVED\|INFERRED\|ASSUMED\|UNKNOWN`) | Observed vs. desired |
|---|---|---|---|---|

For targeted brownfield work, use separate finding rows for the behavior trace and for observed team practices. Cite the entry point, downstream consumer, test and any contrary example where applicable.

## Opportunities, constraints and open questions
| Item | Impact | Concrete evidence needed to resolve | Owner |
|---|---|---|---|

## Portable handoff
- Output status: PARTIAL | Evidence status: NOT_RUN | Blockers: NONE
- Suggested next manual skill: `devflow-product-define` or `devflow-engineering-specify`
