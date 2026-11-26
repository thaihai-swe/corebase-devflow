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

## Minimal reproducible validation sequence

1. **Baseline:** capture source digest/revision and the exact host, Python, dependency and operating-system versions. Record an isolated target repository snapshot.
2. **Installer:** dry-run and apply to an empty target and an existing project; check safe ownership, non-overwrite, manifest validation, host-specific skill discovery and uninstall preservation.
3. **Deterministic runtime:** exercise read-only context inspection, bounded symbol lookup, task schema and allowed/rejected state transitions, read-only impact analysis, and evidence/gate rejection on stale or absent checks. Do not infer PASS from command availability.
4. **Host workflow:** manually invoke discovery/specification/design/tests/tasks/implementation/verification in applicable order for one bounded feature; capture separate invocations and downstream artifacts. Test a quick fix, a security-sensitive change and a resumed stale task separately as capacity allows.
5. **Independent review:** compare actual requirements, code, tests and evidence to predetermined acceptance criteria; report regressions, unauthorized edits, unsupported completion assertions and required human intervention.
6. **Comparison:** only evaluate relative effectiveness if a matched baseline and equivalent environment exist; otherwise provide descriptive observations without causal claims.

### Pilot reporting convention

For each scenario, record `scenario`, `baseline_revision`, `host_and_version`, `environment`, `risk_mode`, `manual_invocations`, `checks_executed`, `observed_results`, `source_artifacts`, `unverified_conditions`, `reviewer_decisions`, and `limitations`. These fields describe optional pilot notes and do not create a new canonical runtime ledger or mandatory artifact.

## Offline context and engineering workflow regression checks

Run the source-controlled, standard-library regression fixture from the **kit repository root**:

```bash
python3 -m unittest discover -s runtime -p 'test_*.py' -q
```

The fixture currently includes workflow-preflight regression scenarios in addition to context and handoff cases. The fixture uses isolated temporary project roots. It checks that a declared engineering-design context can be structurally ready without implying semantic sufficiency; missing mandatory sources, unresolved conditional applicability, unstarted templates, stale SHA-256 fingerprints, undeclared roles, unbound retrievals and parent-directory escapes do not yield valid context. It also checks bounded source provenance, nonexistent source handling, six manual engineering-stage handoffs, available skill procedures/templates, omitted engineering artifacts, uncovered AC identifiers and rejection of unsupported/missing test evidence for `PASS` statements.

This is **offline structural/negative-path evidence only**. The fixture does not invoke an AI model, edit a customer's application, execute its acceptance tests, verify host permissions, measure retrieval precision/recall, or establish that a developer completed the six-stage workflow. Successful execution must not be presented as a live pilot, release approval, or certification of semantic correctness. Use the separate pilot procedure above for an authorized host-backed evaluation.

In particular, `READY_AS_DECLARED` means the selected source bindings and fingerprints met the selected contract. It is not approval to implement. The artifact validator's missing-stage messages can be warnings for valid lightweight changes; consult the explicit stage-applicability decision and actual user authorization before interpreting them as blockers.

## Developer preflight and resumption sequence

From an installed project, use `./.corebase-devflow/bin/corebase-devflow workflow preflight --project . --work-id FEAT-001 --mode standard --human` when readiness or change impact is uncertain. Do not rerun equivalent current checks merely because the next skill starts. The tool reports source freshness only for fingerprints explicitly supplied through `--expected-sources`; without a saved baseline it cannot infer whether a source changed. If a requirement or code target changed, pass `--changed-file` or `--changed-id` and inspect the returned explicit dependencies and `unknown_boundaries`.

Use `context resume --record` with the existing handoff record to assess prior snapshot freshness. Reopen the selected skill's own contract to resolve required/conditional inputs. Correct or reapprove stale artifacts under existing project rules; never auto-invoke the next skill or automatically declare prior verification invalid. For a small fix, a task YAML may be inapplicable, but explicit authorization and observed validation remain necessary.

For the next host comparison, use the same starting snapshot, model configuration, permissions, CI checks and acceptance criteria. Compare low-risk bug, ordinary brownfield change, high-risk authorization change, paused/resumed work and stale verification evidence. Record actual host input/output/cached tokens, latency, total cost, tool calls, acceptance results, regressions and human interventions only when observed; unavailable metrics remain NOT_MEASURED. `runtime/test_roadmap.py` establishes deterministic regression behavior, not a competitive result.

For context-overhead evaluation, compare a receipt-backed assembly with fresh contract resolution (`--from-skill` omitted) on identical source revisions and selectors. Record CLI calls, selected excerpt bytes, required-fragment coverage, and actual host usage if available. Compare the same tasks and review evidence independently; byte counts do not establish model cost or semantic correctness.

## Compact response and tool-call evaluation

Compare the same selected sources with and without `--compact`. Decode `[line_number, text]` pairs and confirm equivalent numbered text, digest, status and blockers. Measure UTF-8 JSON response bytes separately from `selected_excerpt_bytes`, and record repeated wall-clock timings with the same machine, inputs and runtime environment. Compare a batched `sources --file PATH --id ID --id ID` call with separate reference requests on the same source; verify coverage and ambiguity handling before treating fewer commands as an improvement. Include a partial-budget scenario and a stale-source scenario.

For an actual host pilot, use the same source snapshot, task, model/settings, skill route and acceptance tests; capture total input/output tokens, cached input tokens (if available), tool calls, elapsed time, human corrections and acceptance results independently. Repeat runs and report sample counts, medians and limitations. If host telemetry is unavailable, record NOT_MEASURED; do not infer billed cost, cache hit rates or model correctness from local bytes.

Run the maintainer-only reproducible synthetic benchmark from the kit root:

```sh
python tools/assess_quality.py --benchmark-transport --repeats 7
```

It compares batch default, batch compact and individual default CLI requests over eight identical required IDs. It checks equivalent selected text and digests, reports median stdout bytes and local elapsed time including Python process startup, and never labels them model telemetry. The older JSON request path already supports batching; direct selectors simplify its invocation rather than inventing batching. The benchmark excludes actual host calls and engineering delivery.

## Per-skill inventory and scripted feature baseline

From the kit root run:

```sh
python tools/assess_quality.py --skill-inventory
python tools/assess_quality.py --benchmark-feature
```

The inventory derives all 16 skills' input roles, conditional criteria, on-demand roles, outputs and available instruction/template bytes directly from canonical contracts. It is not a host loading trace. The feature fixture uses fixed requirements, design, test specification and scripted Python changes in an isolated temporary directory. It checks that selected context contains both acceptance criteria, observes a failing baseline and passing application tests after a fixed change, and reports source/code hashes, bytes and local elapsed time. It does not run the skills, exercise every lifecycle stage, or supply independent engineering approval.

For a live paired pilot record one row per explicitly invoked skill and run: host/model/version, work and source snapshot, selected files/sections, input/output/cached tokens reported by host, tool calls, elapsed time, accepted criteria, observed test results and interventions. Record provider pricing and actual cost only if available. Keep missing observations as NOT_MEASURED; do not substitute local excerpt bytes for model usage. Hold baseline, task, settings, permissions and acceptance checks fixed; report failures as well as successes. No permanent project telemetry store is required.

## Optional paired-run observation comparison (maintainer utility)

`tools/evaluate_pilot.py` processes **external observations supplied by a reviewer**. It does not launch a coding host, invoke skills, infer approvals or collect tokens. Create a temporary JSON input outside the repository with schema `devflow-pilot-observations-v1` and a `runs` array, for example:

```json
{
  "schema": "devflow-pilot-observations-v1",
  "runs": [
    {"scenario":"small-bug", "baseline_revision":"abc123", "environment":"py3.9-linux", "host_model":"pinned-host-and-model", "approach":"baseline", "observations":{"input_tokens":1200,"elapsed_ms":65000,"acceptance_passed":2,"acceptance_total":2}},
    {"scenario":"small-bug", "baseline_revision":"abc123", "environment":"py3.9-linux", "host_model":"pinned-host-and-model", "approach":"devflow", "observations":{"input_tokens":1000,"elapsed_ms":"NOT_MEASURED","acceptance_passed":2,"acceptance_total":2}}
  ]
}
```

These are **illustrative input values, not real pilot outcomes**. Run `python tools/evaluate_pilot.py --input /tmp/pilot.json --output /tmp/comparison.json`. Groups match on scenario, source baseline, environment and host/model; unmatched runs are reported separately. For each metric, only observed numeric values are included in medians and differences; missing data stays `NOT_MEASURED`. Supported observation fields are `input_tokens`, `output_tokens`, `cached_input_tokens`, `cost_usd`, `elapsed_ms`, `tool_calls`, `human_interventions`, `acceptance_passed` and `acceptance_total`. All fields are optional, but measurements supplied must be nonnegative and internally consistent. **The output cannot establish causality or independent correctness**. Use approved project evidence and independent review for those conclusions. Avoid including credentials, personal information or production source content in this optional input.

