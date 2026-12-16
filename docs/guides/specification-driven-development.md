# Specification-driven development

A request starts a conversation. A specification lets another engineer tell whether the change worked without asking the author what they meant. Keep it next to the code and revisit it when behavior changes.

## Start with a review, not a blank document

Select `devflow-engineering-specify` in an installed project and try:

> Specify paid order cancellation against the current policy. Show the source, requirement, acceptance criterion and planned test together. Ask me the highest-impact open question first. Do not implement.

Review `check --work-id FEAT-001 --spec` with the actual ID. Its `specification` map separates uncovered requirements and open decisions from planned coverage. For example, a reviewer might see:

| Requirement | Criterion | Observable result | Planned test |
|---|---|---|---|
| REQ-1 | AC-1 | Cancelling three items twice restores three units once | TEST-1 |
| REQ-1 | AC-2 | Event failure preserves all four tables | Not planned |

Ask another reviewer to predict stock and refund counts **before** seeing the proposed test. If the owner says “one refund per order” but the criterion allows one per request, resolve the disagreement before planning. The checker verifies links, not the meaning of those statements. A missing test plan is normal during drafting; a plan that skips AC-2 needs review.

Use [engineering status](reliable-execution.md#engineering-status) after planning to see which criteria still lack tasks or current evidence.

## From intent to a testable decision

“Cancel a paid order” leaves retries, stock and partial failure unresolved. In the [orders exercise](first-workflow.md), read the current policy before proposing a new one. Distinguish a refund **request** from money actually returned. Ask the owner about missing rules, such as the cancellation window. Never derive an approval from existing code.

| Scope | Question | Example |
|---|---|---|
| Product | What must remain true? | A shipped order cannot be cancelled. |
| Work | What changes in this delivery? | A retry must not duplicate effects. |
| Acceptance | What can an observer measure? | Two cancellations of a paid three-item reservation restore three units, create one refund request and emit one event in total. |
| Failure | What must not survive? | Failed event insertion leaves the reservation, stock and refund records unchanged. |
| Quality | What is the limit and how is it measured? | For a latency requirement, agree on percentile, load, environment and threshold before claiming readiness. |

## Plan before implementation

1. Use `devflow-engineering-specify` to connect each requirement to its source, criteria and unresolved decisions. Check for missing links and contradictions. A structural check cannot decide whether a business rule is fair.
2. For interface changes name the producer, consumers, compatibility expectation and rollback path. Use `devflow-engineering-design` when those choices require design. A schema change is not just a local edit.
3. Ask `devflow-engineering-tests` for independent observations. Snapshot counts before the first call, after it and after retry. A test of only the final response would miss a duplicate event.
4. Group changes by independently verifiable delivery units. Link tasks to criteria, tests, targets and prerequisites. Two tasks editing the same transaction boundary need coordination. Review the plan before authorizing implementation.
5. Implement only the selected task. Compare original command output and the diff with the criteria. Review the specification and the implementation separately. Each skill is a separate decision, not an automatic pipeline.

## When the policy changes

Suppose the owner now permits a return after shipping. Is a return a new operation or a cancellation? Preserve the existing prohibition until resolved. Record the reviewed before/after rule, affected consumers and unknown dependencies. Revisit tests, tasks and earlier passes that relied on it. Keep unaffected constraints such as retry safety explicit.

Close the loop by reconciling accepted behavior with the product document. Keep work-specific decisions in the work record and mark superseded guidance. See [living knowledge](living-knowledge.md), [reliable execution](reliable-execution.md) and [assurance](engineering-assurance.md).

## Follow the evidence

```text
Source → requirement → acceptance criterion
                         ├─ independent test → observed result
                         └─ reviewed task → changed revision
Compare result and revision against the original criterion.
```

[Related diagrams and sources](../visualizations/README.md#06-artifacts-and-traceability)
