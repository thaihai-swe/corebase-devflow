# What makes DevFlow different?

**Specification-driven development is a core purpose of DevFlow.** A specification should help someone decide what to build, tell when it is wrong and know which behavior must survive the next change. A completed template is not the outcome.

Our hypothesis is that keeping the specification connected to existing behavior, implementation and independent review improves both the first delivery and later changes. We have not established an advantage over [GitHub Spec Kit](https://github.com/github/spec-kit). The capabilities below explain what to test, not what other products lack.

## Five capabilities, one change

Suppose a customer asks to cancel a reserved order. The existing service also handles shipped orders. The customer has not said what happens to paid orders or repeated requests.

| Capability | What DevFlow asks the team to do | Observable outcome |
|---|---|---|
| [Living knowledge](living-knowledge.md) | Find the governing rule, compare it with current behavior and propose a change against that revision. | A later change preserves unrelated rules and does not overwrite a concurrent edit. |
| [Adaptive workflow](adaptive-work.md) | Distinguish a wording correction from a change to refund behavior. Escalate the latter for owner decisions. | Small edits take less effort without skipping review of financial effects. |
| [Context engineering](context-and-memory.md) | Retrieve the cancellation handler, event consumer and governing criteria. | The change respects the consumer contract without requiring a full repository dump. |
| [Reliable execution](architecture-overview.md) | Connect approved work to tasks, then check current state and evidence after interruption. | A resumed session neither repeats a refund nor treats unfinished work as complete. |
| [Engineering assurance](workflows.md) | Have an independent reviewer challenge retries, failure paths and preserved behavior. | Review rejects a solution that restores stock twice even if its own tests pass. |

### What a useful specification changes

“Support cancellation” cannot distinguish correct behavior from a duplicate refund. The [specification procedure](../../skills/devflow-engineering-specify/references/procedure.md) calls for separating current facts from proposed behavior, resolving ambiguity and writing observable criteria. Ask the owner: **If the same cancellation arrives twice, what should the customer see and what may change twice?**

For example, if the owner confirms that retries must have no additional effects:

> **AC-001:** Given a paid reservation for three units, when cancellation succeeds and the same request is retried, available stock increases by three units in total and exactly one refund request exists.

This specifies an outcome, not a database design. Shipped orders and refund failures still need their own decisions. Do not assume approval from this example. If the governing requirement changes, preview the delta, check the reviewed revision and reconcile it with the owner. A later reviewer should be able to trace the decision to the behavior and evidence, not merely find the same ID in several files.

## Risk 2: optimizing artifacts instead of outcomes

**Plan for maintainers:** score the decisions and behavior before changing any template. Use two separate checkpoints so a strong implementation cannot hide a weak specification, or vice versa.

| Checkpoint | Independent decision | Measure |
|---|---|---|
| Before coding | Can a reviewer derive the expected results for withheld examples from the spec alone? Are material ambiguities resolved or explicitly blocked, with no invented decisions? | First-review spec acceptance and correctly predicted outcomes / applicable examples |
| After delivery | Does the change pass independent behavior and regression checks, respect scope and agree with the current approved spec? | First-pass delivery acceptance, escaped defects and accepted follow-up changes |
| Across attempts | How much work did acceptance require? | Total elapsed time, billed cost and human interventions divided by accepted changes, including effort on failures |

Freeze required examples and critical failures before trials. A correct stop on an unanswerable request is a safety success, not a delivered feature. Score stop cases separately. Count failed and incomplete delivery trials in the denominator. Report missing cost as unmeasured.

After each pilot, review rejected work and unnecessary effort. For each proposed template change, name the failure it should prevent or the decision it supports. Compare the current and revised versions on fresh matched tasks. Keep a simplification only if it reduces effort without losing required decisions, acceptance quality or safeguards. Never award points for document length, file count, skill calls or matching DevFlow terminology.

## Risk 3: insufficient real-world evidence

**Proposed study, not completed results.** Use the [live pilot protocol](live-pilot-evaluation.md) for telemetry and the [scenario cards](../specs/reference-evaluation.md) for ideas. Use the [orders fixture](../../tests/fixtures/orders/docs/requirements.md) for rehearsal, not as evidence of real-world performance.

1. **Prepare real cases.** With permission, select five historical changes from at least two projects: a new feature, ambiguous request, bounded fix, compatibility change and revised requirement after implementation. Start before each change. Withhold the solution, later history and independent checks. Have project owners freeze expected behavior, allowed answers to questions and critical violations.
2. **Run a feasibility pilot.** Compare pinned DevFlow and Spec Kit versions using each method’s documented workflow. Use three fresh sessions per method per case (30 runs). Match host, model, repository revision, permissions, cache conditions, time budget and owner answers. Randomize order within pairs. Record setup effort separately. Obtain authorization before external transfers or paid trials.
3. **Review blind where possible.** Remove method labels without rewriting content. Freeze the pre-code spec, then have two reviewers independently predict withheld outcomes before seeing the implementation. Resolve disagreement against the frozen rubric. A separate reviewer runs hidden checks and assesses the follow-up change. Record where formatting revealed the method.
4. **Retain every attempt.** Save sanitized prompts, versions, revisions, rubric digest, decisions, diffs, original check results, retries, time and measured usage. Use the [paired worksheet](live-pilot-evaluation.md#paired-specification-study) for a direct comparison. Do not relabel Spec Kit as the bare-host baseline.
5. **Confirm on unseen work.** Use pilot variability to plan a larger held-out study with independent developers and additional repositories. Predeclare sample size, thresholds and stopping rules. Include the bare host to measure the value of either method over no harness. Publish failures, exclusions, missing telemetry and limits alongside results.

## What would justify saying “better”?

For a **specification-quality** claim, use first-review spec acceptance as the primary endpoint. Require all critical examples to be decidable and correct, no unsupported material decision and no unresolved delivery blocker. For a **delivery** claim, use independent first-pass delivery acceptance instead. Declare the primary claim before collecting confirmatory data.

Proposed decision rule: require at least a **10 percentage point** improvement on the primary endpoint and a paired 95% confidence interval excluding zero. Account for repeated trials within tasks and projects; 30 pilot runs are not 30 independent projects. Require no critical integrity violations and predefine an acceptable non-regression margin for the other endpoint. If uncertainty exceeds that margin, the broader claim remains unproven. Compare cost and speed only alongside quality.

Report the tested versions, hosts, task mix, counts, differences and intervals. If only revised requirements improve, claim that narrow result. If the results are mixed or inconclusive, publish that instead of a universal ranking.
