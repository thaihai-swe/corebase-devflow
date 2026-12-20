# Evaluate engineering outcomes

**Study design, not comparative results.** The question is whether a developer gets more correct behavior with less rework, not how many files the agent produces.

## Benchmark catalog

| Exercise | Evidence | Cannot establish |
|---|---|---|
| [Retry workshop](../guides/workshop.md) | How to distinguish outcomes in a specification | General performance on unseen tasks |
| `python3 tools/assess_quality.py` | Requirements mapping and package structure | Completeness of product behavior |
| `python3 tools/context_cost.py --help` | Available context measurement options | Provider billing from bytes alone |
| [Reference scenarios](../specs/reference-evaluation.md) | Expected observations for representative changes | Live agent behavior |
| [Paired pilots](../guides/live-pilot-evaluation.md) | Observed results for the tested versions and tasks | Superiority across all projects |

## Review the specification before code

Freeze the first draft. Give a second reviewer only the request, authoritative sources and specification. Can they predict the successful outcome, rejected input, retry and failure behavior? Can they identify conflicting requirements, affected consumers and an independent observation for every criterion? Mark gaps with source references. For instance, “refund succeeds” cannot distinguish one refund from two. Do not credit a later code repair to the original draft.

## Compare with other workflows

For each comparison with GitHub Spec Kit, AWS AI-DLC or an unassisted baseline, record the exact tool versions and follow each supported workflow. Match repository revision, prompt, host, model, permissions, budget and reviewer. Rotate run order, isolate workspaces and keep hidden checks out of the prompt. Where hosts cannot be matched, report that difference separately.

Choose a primary outcome before running: for example, the fraction of changes passing all required hidden checks on the first review without regression. Also record clarification rounds, review minutes, rework and interventions. Compare matched tasks only; show unmatched attempts and failures separately. A speed improvement accompanied by more regressions is not an unqualified win.

## Publish a result

Follow the [operator protocol](../guides/live-pilot-evaluation.md). Include task selection, sample size, versioned inputs, per-pair outcomes, missing measurements, independent reviewer notes, redacted evidence and limitations. Separate public rehearsals from unseen work. Report ties and losses. Publish a bounded claim only after reviewing the underlying records.
