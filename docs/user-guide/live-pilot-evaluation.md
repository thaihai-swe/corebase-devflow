# Live pilot evaluation guide

This guide describes a proposed evaluation, not completed pilots or evidence that a workflow improves outcomes. Use a safe, authorized project and its existing review and security rules. The existing 16 skills remain separately invoked by the user; no pilot instruction authorizes automatic chaining, new permissions, or inferred approval. Keep standalone work artifact-first: use existing valid work inputs or invoke specification for new work as applicable. Create stage records only when applicable; this guide requires no new artifact or placeholder.

## Prepare comparable runs

1. Select real or representative tasks with an owner, bounded acceptance criteria, known constraints, and a way to verify results. Agree on the expected risk mode and required approvals before the run. Do not use production data or systems without explicit authorization.
2. Record the same baseline snapshot for each comparison of a task: source revision, relevant existing artifacts, tests, dependencies, environment, and known failures. Use isolated copies of that snapshot and equivalent task instructions and access. Preserve the baseline and do not let one run's changes or evidence influence another.
3. Decide in advance what counts as correct, a regression, an unrelated edit, an unsupported claim, an intervention, and rework. Use the same checks and review standards for each run. Record unavailable measurements as unknown, not zero.
4. If comparing workflow approaches, control relevant differences such as task, baseline, environment, permissions, acceptance criteria, reviewer, and available tools. Record model and configuration when known. Repeat across tasks or runs when practical; note sample size and remaining differences. A single uncontrolled observation cannot establish causation.
5. Obtain explicit invocation for each selected skill. During an authorized implementation skill, the agent may perform a normal test-and-correct loop within that skill's scope and permissions. A handoff is a recommendation, not authorization to invoke another skill. Escalate when scope, risk, or required approval changes.

## Scenarios

Choose tasks that fit the project; these examples are evaluation prompts, not prescribed results. Select the shortest safe mode using the [workflow overview](../workflows/workflow-overview.md), and raise the mode when inspection reveals greater risk.

| Scenario | Example and evidence to inspect |
|---|---|
| Small bug | Fix a localized calculation error with clear expected behavior. Inspect reproduction, targeted test results, and affected regression checks. Escalate if the cause or impact is broader than expected. |
| Standalone feature | Add a bounded user-visible capability using existing interfaces. Check acceptance criteria, applicable work records, implemented behavior, and relevant tests. |
| Cross-component change | Change a data flow across two components. Check interface compatibility, integration and regression evidence, and whether dependencies and affected owners were considered. |
| Security-sensitive change | Change an authorization check in an isolated approved environment. Inspect negative and privilege-boundary tests and required security review. Do not weaken controls or treat a recommendation as approval. Stop for missing authorization or required review. |
| Resumed task | Resume a paused work item from existing artifacts and source revision. Check current state, stale or conflicting evidence, outstanding decisions, and scope before continuing. Do not infer a prior approval or rerun a completed stage without need. |

## Observe and assess

For each run, keep observations in existing project records or an optional comparison note, according to project policy. Do not create a new mandatory record. Capture the task and baseline, selected mode and rationale, explicit invocations, source revisions, commands and actual results, reviewer decisions, limitations, and links to existing evidence. Distinguish planned checks from executed checks and missing or stale evidence from a pass.

| Measure | Practical method |
|---|---|
| Correctness | Map acceptance criteria to observed behavior and executed checks. Record unmet or unverified criteria. |
| Regressions | Compare applicable test results with the baseline; inspect newly introduced failures and changed behavior. Separate pre-existing failures. |
| Unrelated edits | Review the final diff against the authorized scope; list changes that do not support it. |
| Unsupported claims | Compare statements about behavior, tests, approvals, and completion against current evidence. Count or list claims that lack support. |
| Human interventions | Record each intervention and its reason, distinguishing required manual skill invocations and approval gates from corrections or unplanned assistance. |
| Rework | Record corrections or repeated work after an output was initially presented or reviewed, with the reason and affected scope. |
| Time and model usage | Report elapsed time, tokens, or cost only when reliably measured with a stated method and boundaries. Otherwise mark unknown; do not estimate from impressions. |

Review results against the same criteria, including failures and limitations, rather than choosing a preferred outcome. Report raw observations and differences with sample size and known confounders. Do not claim a workflow caused a difference without a controlled comparison sufficient to support that claim. A test pass or evaluation recommendation is not release or security approval; authorized people make those decisions. No pilot is asserted to have been executed by this guide.


Use recorded project work and host observations to assess retrieval quality, acceptance coverage, rework and cost. The kit does not infer these outcomes from synthetic fixtures.
