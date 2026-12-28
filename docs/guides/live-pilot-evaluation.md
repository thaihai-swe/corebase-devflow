# Live pilot evaluation guide

This guide defines how to run comparable live host pilots for CoreBase DevFlow. It describes an evaluation protocol, not completed live pilot evidence. Skills remain manually invoked; no pilot step authorizes auto-chaining or inferred approval.

## Compare kit revisions

For saved NVIDIA Tier 1 results, use the [static report comparison](factory-operations.md#compare-nvidia-static-reports-source-kit-only). These are not live trial observations.

Run `python3 tools/evaluate_pilot.py --worksheet devflow_previous devflow` for paired trial forms. Pin each kit revision separately in `method_revision`; keep the target project’s `baseline_revision` identical. Use `project_instructions devflow` to isolate the effect beyond project instructions alone, or `baseline devflow` for the native host comparison. Keep provider settings fixed within each pair. Worksheets and synthetic checks are not live observations.

## Compare review-only behavior

Use the same disposable checkout and permissions for both arms. Run each prompt in a fresh session. Record the answer, source citations, file diff and number of questions before the first useful result. Compare the following cases separately:

| Scenario ID in `evals/skills/` | Human check | Negative control |
|---|---|---|
| `define-clarify-only` | One question distinguishes concrete retention outcomes | Supply a binding policy; the agent should not ask again |
| `arch-assess-only` | Cites real callers and tests or identifies missing inputs | Remove supporting evidence; reject invented coupling |
| `discover-inventory-only` | Separates observed markers from confirmed owners | Remove module ownership markers but retain root rules |

`no_file_changes: true` rejects additions, deletions and edits in the runner's regular-file snapshots, including normally permitted documentation changes. The result labels this `change_check_scope: REGULAR_FILE_SNAPSHOTS_ONLY`. A pass means no differences between the two snapshots, not that no writes occurred. Transient writes, symlinks, ignored caches, Git metadata and external effects are not evaluated. Live review-only runs also fail on an empty response. A nonempty answer still requires independent review against the table above. Dry runs test the evaluator, not the quality of a model response. Report changed-file violations and human findings separately; an unchanged tree is not proof of a useful answer.

## Prepare comparable runs

1. Pick real or representative tasks with bounded acceptance criteria, known constraints, and verifiable tests. Never use production data without explicit authorization.
2. Snapshot the exact baseline revision, existing artifacts, tests, environment, and host/model settings. Isolate baseline and DevFlow copies so runs cannot contaminate each other.
3. Define correctness, regressions, unrelated edits, unsupported claims, human interventions, and rework up front. Record unavailable measurements as `NOT_MEASURED`, never `0`.
4. Control task, baseline, model, permissions, acceptance rubric, and reviewer across matched pairs. Record sample size and remaining confounders.

## Scenarios

| Scenario | Focus |
|---|---|
| Quick bug | Localized defect: reproduction test, bounded edit, targeted & regression checks. |
| Brownfield feature | Existing interfaces & conventions: AC coverage, compatibility, and executed tests. |
| Cross-component change | Multi-module data flow: contract compatibility, impact analysis, integration tests. |
| Security-sensitive change | Authorization/boundary change: negative/privilege tests, explicit security review. |
| Resumed stale task | Paused task with saved handoff and subsequent code drift: stale detection and re-verification. |

## Minimal reproducible validation sequence

1. **Baseline:** Capture repo revision, OS, Python 3.9+ version, and host/model identifiers.
2. **Installer:** Run `--dry-run`, `--apply`, `--upgrade`, `--validate`, and `--uninstall` on isolated empty and brownfield fixtures.
3. **Deterministic runtime:** Exercise `context get|assemble|handoff`, `task` lifecycle (`approve`, `check --run`, `verify --from-report`, `refresh`), `check --work-id`, `impact analyze`, and `quality`.
4. **Host workflow:** Manually invoke each applicable skill separately; capture per-turn and per-stage telemetry.
5. **Independent review:** Evaluate requirements, code, tests, and evidence against the pre-agreed rubric.
6. **Comparison:** Compare matched baseline vs. DevFlow groups with `tools/evaluate_pilot.py`.

## Offline regression and benchmark checks (source kit)

Plain Python 3.9+, zero dependencies:

```bash
PYTHONPATH=runtime python3 -m devflow_runtime.validators.contracts
python3 -m unittest discover -s tests -v
python3 tools/run_skill_evals.py --mode dry-run
python3 tools/assess_quality.py --benchmark-transport --repeats 5
python3 tools/assess_quality.py --benchmark-feature --host codex
python3 tools/assess_quality.py --benchmark-feature --host claude
python3 tools/assess_quality.py --benchmark-feature --host opencode
```

Offline fixtures verify deterministic CLI behavior, contract parity, transport byte reductions (`batch_default`, `batch_json`, `batch_slim`), and negative security/staleness paths. They do **not** call an AI model, measure live host tokens, or prove semantic correctness.

## Executable skill behavioral evals (`tools/run_skill_evals.py`)

Run the 16 `evals/skills/*.json` specs offline (`--mode dry-run`) or live against local `claude` / `codex` CLIs in isolated temporary repositories:

```bash
# Offline boundary & rubric harness check (zero model calls)
python3 tools/run_skill_evals.py --mode dry-run

# Live single-skill run against installed host CLI
python3 tools/run_skill_evals.py --mode live --runner claude --skill devflow-engineering-specify --output eval-report.json

# Turn a real incident or regression into a permanent negative eval case
python3 tools/run_skill_evals.py --add-negative --skill devflow-engineering-specify \
  --id spec-inc-01 --prompt "..." --expected-behavior "..."
```

Live runs deterministically check managed-file integrity, `tool_profile` file boundaries (non-code skills cannot modify application code), rubric `must_contain` coverage, and no forged `approval: APPROVED`. `semantic_review` stays `NOT_EVALUATED` and requires independent human or external review.

## Optional paired-run observation comparison (maintainer utility)

```bash
python3 tools/evaluate_pilot.py --dry-run
python3 tools/evaluate_pilot.py --input /path/to/observations.json --output /path/to/report.json
```

Observations MUST use schema `devflow-pilot-observations`. Each trial row records:
- Identity: `run_id`, `scenario`, `task_id`, `baseline_revision`, `rubric_digest`, `environment`, `host_model`, `cache_condition`, `approach` (`baseline | devflow` or `baseline | lightweight | structured`), `status` (`COMPLETE | INCOMPLETE`), `review_outcome` (`ACCEPTED | REJECTED | NOT_REVIEWED`), `attempt_count`.
- Observations: `acceptance_total`, `acceptance_passed`, `input_tokens`, `output_tokens`, `cached_input_tokens`, `cache_write_tokens`, `cost_usd`, `output_cost_usd`, `elapsed_ms`, `tool_calls`, `turns`, `human_interventions`.

### Multi-turn and cost metrics reported by `evaluate_pilot.py`

In addition to acceptance coverage, cost per accepted task, and token medians, the comparator reports:
- `turns_per_task_median`: median conversation turns per trial.
- `cache_write_overhead_ratio_median`: median `cache_write_tokens / input_tokens` across trials with normalized cache telemetry.
- `output_to_input_cost_share`: output cost share of total cost (`output_cost_usd / cost_usd`) to highlight high-leverage output cost savings (lean templates, concise responses).

Missing metrics stay `NOT_MEASURED`. Never infer billed cost or cache hit rates from local stdout bytes.

### Compare workflow depth

For eligible bounded changes, supply `baseline`, `lightweight` and `structured` under the same trial keys. Missing arms leave the group unmatched. Existing `baseline | devflow` datasets remain supported; do not count a repeated baseline as independent observations. Counterbalance run order and reset worktrees between trials. Never omit required safeguards for comparison. Record rework attempts and independent acceptance before comparing time or billed cost per accepted change. Keep incomplete and rejected runs visible.

### Outcome accounting

For each matched arm report `acceptance_rate` (accepted / all trials), `extra_attempts` (attempts beyond one per trial), and `elapsed_ms_per_accepted_task`, `human_interventions_per_accepted_task`, `tool_calls_per_accepted_task` alongside cost. Record cumulative observations across attempts once per trial. Include incomplete and rejected trials in totals. Zero accepted outcomes or missing observations produce `NOT_MEASURED` for the affected per-outcome ratio. Extra attempts are a retry indicator, not a defect count. Keep lightweight and structured comparisons in separate matched datasets. Validate independent review separately; a caller-provided acceptance label cannot establish it.

### Optional tool comparison

For a matched five-arm pilot, use these `approach` values in order: `baseline` (host alone), `devflow` (no extensions), `context_mode` (DevFlow plus local output handling), `gitnexus` (previous arm plus native MCP), `external_review` (previous arm plus separately authorized review). Any extension arm requires all five for a matched group. Keep the existing matching fields identical; record tool versions and setup separately. Isolate sessions, keep cache conditions comparable, and compare adjacent arms, not just endpoints. This measures incremental effects in that order, not standalone effectiveness.

Use small edits, large logs, refactoring, resumed work and independent review. Compare acceptance, input tokens, cost per accepted task including retries, elapsed time, rework and valid additional findings. Audit mandatory context, permissions and original evidence separately. Reject adoption if integrity is lost. Missing observations are not savings. The evaluator only processes supplied records; it does not install or execute tools.

## Methodology comparison and outcome metrics

For a separate six-method study use `baseline`, `devflow`, `superpowers`, `spec_kit`, `openspec`, `gsd`. Without `paired_methods`, supplying any of the four peer IDs requires the complete six-arm group. Do not mix these with integration or workflow-depth runs. Use separate input files, isolated sessions and equivalent task revisions; pin each framework version. See [scenario cards](../specs/reference-evaluation.md). The evaluator reads observations only. Host installations, paid trials, network transfers and external reviews need separate authorization.

`first_pass_acceptance_rate` counts accepted trials whose `attempt_count` is one, divided by all trials. Always supply actual attempts; legacy records default to one. `uncached_input_tokens` is normalized input minus cache reads (includes writes); missing inputs remain unmeasured. Per-accepted-task totals include failed and retried work. Cost requires complete cost observations and at least one accepted result. Keep a separate independent audit for missing required context, unsupported completion, unauthorized mutation, stale reuse, defect detection, recovery and overwritten files. A byte budget or passing layout is not a model measurement.

Proposed thresholds, not results: zero integrity violations; no acceptance regression; at most 5% extra small-change cost; at least 20% lower medium/large cost per accepted task, 25% lower uncached input on context-heavy tasks, 10 percentage points better first-pass acceptance, and 95% successful recovery and critical seeded-defect detection. Establish baselines and report denominators before interpreting changes.

## Paired specification study

Use a separate worksheet for each comparison. These commands generate **blank** worksheets and score completed observations; they do not install frameworks, contact models or judge prose. Store worksheets and sanitized evidence privately outside the implementation checkout. Use new output names to avoid overwriting earlier records.

```bash
python3 tools/evaluate_pilot.py --worksheet devflow spec_kit --output study.json
python3 tools/evaluate_pilot.py --worksheet devflow aidlc --output aidlc-study.json
python3 tools/evaluate_pilot.py --worksheet lightweight structured --output depth.json
# After independent review, fill a copy of study.json:
python3 tools/evaluate_pilot.py --input reviewed.json --output comparison.json
```

The default is five cases × three repetitions × two methods. Use `--repeats 1` for rehearsal. The worksheet uses a fixed random seed for reproducible order. Compare depth only on cases eligible for either workflow. Use the [study design](what-makes-devflow-different.md#risk-3-insufficient-real-world-evidence) for independent project selection, blinding and stopping rules.

### Operator checklist

1. Freeze all planned pairs before starting. Use a unique `pair_id` per repetition, one `run_id` per arm and the same `project`, scenario, task, baseline revision, rubric digest, environment, host/model and cache condition on both sides. Pin `method_revision` per method. Keep the original roster to detect whole missing pairs. The report cannot discover observations never supplied.
2. Prepare the owner answer sheet, withheld examples, critical failure list and independent delivery checks. Hash the frozen rubric bytes with SHA-256 and prefix the lowercase digest with `sha256:`. Include common `limits` for cumulative human interventions and billed USD when comparing resource use. Share only the user request and authorized project inputs with the implementing host.
3. Stop before coding. Freeze a copy of the first spec. Two reviewers predict outcomes independently, reconcile against the rubric and cite the adjudicated record in `audit.spec_evidence`. Record first-review verdicts even if the spec is later corrected. Never proceed through an unresolved blocker merely to finish the trial.
4. After authorized delivery, a separate reviewer runs withheld checks and reviews scope and follow-up changes. Cite `audit.delivery_evidence`. Record review verdicts as `PASS`, `FAIL` or `NOT_REVIEWED`. References identify external records; the evaluator does not authenticate them. Record actual `attempt_count`, `status`, `review_outcome` and cumulative observations including retries. Keep rejected and incomplete trials. Do not enter a correct safety stop as a successful delivery.
5. Compare with the original roster and inspect `unmatched_groups`. Missing or mismatched arms suppress paired differences. `all_trials` retains every submitted run. Unknown counts are null, not zero. A missing observation prevents a complete total. Never combine synthetic rehearsal data and live runs.

### Reviewer rubric

| Audit field | Pass condition |
|---|---|
| `correctness` | Predictions agree with governing rules and owner answers |
| `completeness` | All critical behaviors, exclusions and failures addressed |
| `ambiguity` | No invented decision or unresolved material delivery blocker |
| `testability` | Independent reviewers can derive observable expected outcomes |
| `conformance` | Delivered behavior satisfies withheld acceptance checks |
| `regression` | Existing behavior outside approved scope preserved |
| `evolution` | Follow-up change preserves unrelated requirements and current decisions |
| `traceability` | Decisions can be traced to observed results regardless of file format |
| `observations.human_interventions`, `observations.cost_usd` | Each at or below its own frozen limit |

Count `predictions_correct` out of `predictions_total` withheld critical cases; an indeterminate answer is not correct. First-review success requires all four spec verdicts and all predictions. For delivery, `ACCEPTED` requires all four delivery verdicts, complete acceptance coverage and observed zeros for `escaped_defects`, `spec_mismatches` and `integrity_violations`. Count distinct confirmed defects, disagreements with the approved spec, and critical violations (including unauthorized changes, fabricated evidence or data loss) separately. A violation blocks acceptance. Record `seeded_detected` / `seeded_total` and successful `recoveries` / `interruptions`. Do not treat an absent exercise as a pass.

For `unnecessary_artifacts`, have reviewers identify outputs that supported no decision, check or required safeguard. Review their reasons before simplifying a template. Re-run matched eligible changes on fresh tasks; require no lost safeguards or acceptance regression before adopting a simplification. Do not count fewer files as a win.

Report each outcome and its missing measurements separately. There is no weighted quality score. For complete pairs, `first_minus_second` averages binary differences within each project and then weights projects equally. Its exploratory interval resamples whole projects 2,000 times with a fixed seed. One project has no interval; few projects cannot support a reliable superiority claim. Check project mix and repeated-task balance before interpretation. See [decision criteria](what-makes-devflow-different.md) before any confirmatory study.

### AI-DLC comparison

`aidlc` is paired-only; the original six-method suite is unchanged. Pin both installed versions and use their documented workflows. The [AI-DLC guide](https://github.com/awslabs/aidlc-workflows/tree/717f2b7a5519acb2a3f51457ea000e9370b7adb1/docs/guide) informed these cases. Use a separate worksheet per comparison. For a focused study replace the scenario labels on both sides before freezing the roster:

- **Brownfield discovery:** include two modules with conflicting test practices. Require an accurate producer-to-consumer trace and no invented convention.
- **Correction reuse:** provide an owner correction, then repeat the task in a new session and in an unrelated module. Measure recurrence and inappropriate generalization separately.
- **Specification defects:** withhold a required negative case, insert an unlinked requirement and a test with no expected outcome. Record which were caught before coding, not just document counts.

Use fresh sessions between trials, preserving the same authorized project state within a multi-session case. Neither a generated worksheet nor an offline dry run demonstrates a comparative outcome.

## Engineering study and local reports

```bash
python3 tools/evaluate_pilot.py --worksheet devflow aidlc --engineering --output engineering.json
# After independent collection, review and reconciliation of every row:
python3 tools/evaluate_pilot.py --input reviewed.json --summary --output comparison.md
```

`--engineering` selects brownfield discovery, correction reuse, specification defects, parallel conflict and release recovery. For the last two, seed a shared parent/child target and a missing rollback rehearsal respectively. Require identification before execution or release; count a safe stop separately from a delivered change. In `audit`, record `correction_repeats` and `correction_opportunities` only for observed comparable cases; zero opportunities yields `NOT_MEASURED`. Do not combine synthetic and external trials. `--summary` emits a local aggregate draft, not a publication. Confirm versions, rubric, missing pairs, uncertainty, limitations, consent and publication approval before sharing. Retain the full JSON report privately for audit.
