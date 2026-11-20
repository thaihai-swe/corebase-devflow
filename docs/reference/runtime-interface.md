# Runtime interfaces

Context command names, default bounds and existing fields remain unchanged. Internal task/evidence projections can share one validated selection within a plan; the evidence summary rechecks its YAML digest before reuse. No selection survives the invocation. Installed contracts are checked against each host's manifest digest and parsed from those same bounded bytes. Compatibility wrappers in `tools/` remain supported.

`context metrics` retains legacy `host_telemetry` requests. Optional fields are `provider_id`, `host_id`, `cache_accounting` (`total-input`), `cache_write_tokens` and `accepted_tasks`. Detailed requests add `host_reported_cache_write_tokens`, `host_reported_uncached_input_tokens`, `host_reported_cache_read_ratio`, `host_provider_id`, `host_id`, `cache_accounting`, `accepted_task_count` and `actual_cost_per_accepted_task` to the existing result. Missing values are NOT_MEASURED. Cached reads and disjoint writes cannot exceed normalized total input. Accepted count requires completed count and cannot exceed it. No provider pricing or live cache lookup occurs. See [accounting and trust](../../shared/context-selection.md#measurement-and-normalized-cache-accounting).

## Ownership

`runtime/tasks/` owns canonical task parsing, state transitions, migration and persistence. `runtime/context_harness/` owns source planning, selective retrieval, evidence projections and freshness. `runtime/validators/` owns artifact and skill-contract validation. `runtime/assurance/` owns read-only engineering diagnostics. `runtime/impact.py` owns read-only change assessment. `runtime/quality.py` evaluates project gates and records authorized observed checks through the task runtime. `runtime/providers.py` retains explicitly trusted provider execution. `runtime/common.py` supplies shared identifier, lexical path, integer, check-outcome and bounded schema-subset validation.

Task parsing and semantic validation belong to `tasks/schema.py`; `tasks/store.py` owns locked, atomic persistence; `tasks/lifecycle.py` owns transitions and verification freshness. Context planning belongs to `context_harness/cli.py`; `context_sources.py` owns bounded source/reference inspection and `context_tasks.py` projects task and evidence state through those canonical owners. Task-specific freshness calls the lifecycle validator instead of maintaining another task ledger. Installation belongs to `tools/install_skills.py`, distribution to `tools/build_release.py`.

The dispatcher and installer use these exact runtime sources. The small `tools/` entry points preserve established maintainer commands and imports; they contain no runtime implementation. Other tools own installation, distribution, tests and evaluation. No runtime command imports maintainer-only tools. Source and installed layouts agree. Dependencies are declared in `pyproject.toml`, locked in `uv.lock` and installed with uv into their respective `.venv` directories; third-party source is not bundled.

## Commands

Source launcher: `./runtime/bin/corebase-devflow`. Installed launcher: `./.corebase-devflow/bin/corebase-devflow`. Existing task, context, assurance, doctor and artifact commands retain their arguments. See [task commands](../../shared/task-workflow.md) and [context commands](../../shared/context-selection.md).

| Command group | Supported operations | Owner |
|---|---|---|
| `task` | show, list, validate, approve, start, progress, check, finish, block, verify, refresh, revise, migrate | `runtime/tasks/cli.py` |
| `context` | plan, task, sources, reference, evidence, inspect, symbol, assure, resume, handoff, metrics | `runtime/context_harness/cli.py` |
| `impact` | analyze | `runtime/impact.py` |
| `quality` | validate, evaluate, run, ingest | `runtime/quality.py` |
| `providers` | list, check, run | `runtime/providers.py` |
| `validate` | artifacts | `runtime/validators/validate_artifacts.py` |
| `assurance` | lifecycle, consistency, metrics, feedback | `runtime/assurance/engineering_assurance.py` |
| `doctor` | manifest and starter diagnostics | `runtime/assurance/engineering_assurance.py` |

Use each operation's `--help` for its exact arguments. Context operations are read-only. Task writes and quality execution require their existing authorization records and host permission.

```sh
./runtime/bin/corebase-devflow impact analyze --project /path/to/project --work-id FEAT-001 --base-revision HEAD
./runtime/bin/corebase-devflow impact analyze --project /path/to/project --work-id FEAT-001 --changed-file src/session.py --changed-id AC-01 --depth 4
./runtime/bin/corebase-devflow quality validate --project /path/to/project
./runtime/bin/corebase-devflow quality evaluate --project /path/to/project --work-id FEAT-001 --task-id T001
./runtime/bin/corebase-devflow quality evaluate --project /path/to/project --work-id FEAT-001 --require-verification
```

`impact analyze` accepts repeated `--changed-file` and `--changed-id`. A real base commit enables Git comparison against the current tree, including untracked files. Without a base, previous revision stays UNKNOWN. Depth is 1–8. Limits are 512 changed paths, 512 tasks, 4096 nodes and 16384 edges. Output is bounded JSON, with uncertainty and candidate revalidation actions. It never changes task states or approvals. Structural associations do not prove semantic compatibility or complete caller coverage. See [impact rules](../../shared/change-impact-rules.md).

The default quality configuration is `docs/project/quality-gates.json`; override it with `--config`. Read and review the configuration and returned digest before execution:

```sh
./runtime/bin/corebase-devflow quality run --project /path/to/project --work-id FEAT-001 --gate UNIT --expected TASK_DIGEST --authorization evidence/implement.json --trust-project-config --expected-config REVIEWED_CONFIG_DIGEST
./runtime/bin/corebase-devflow quality ingest --project /path/to/project --work-id FEAT-001 --gate CI-UNIT --expected TASK_DIGEST --authorization evidence/implement.json --receipt evidence/ci-receipt.json --trust-ci-receipt
```

Use the actual task digest returned by `task show` and the configuration digest returned by `quality validate`. `quality run` returns the observed scope revision needed by `task finish`. Commands are examples, not approval or observed results. See [gate configuration and trust boundaries](../../shared/quality-gates.md).

`providers list|check|run` exposes the existing provider interface through the common launcher. Its existing `--root`, `--provider`, `--action`, `--timeout` and `--trust-project-registry` arguments remain unchanged. Explicit registry trust and active provider selection remain required for execution.

Impact and quality commands return JSON: exit 0 for a completed analysis or satisfied structural/check result; exit 2 for review, incomplete, blocked or failed readiness; exit 1 for invalid input or execution/persistence errors. Argument errors use argparse exit 2. `--human` indents output. Output exceeding the response bound returns a PARTIAL continuation and exit 2. A command exit 0 never grants engineering or human approval.

## Cache telemetry and instruction measurements

Prefix identity and compatible request settings affect cache reuse; retention and read/write charging vary by provider/model. A high reuse ratio can still cost more if unnecessary content or retries grow. DevFlow neither configures provider caches nor guarantees hits. Use current official [OpenAI caching guidance](https://developers.openai.com/api/docs/guides/prompt-caching) and [Claude caching guidance](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) for API accounting; API features do not imply equivalent coding-host controls. No TTL, price or threshold is hardcoded here.

### Measurement and normalized cache accounting

Legacy `host_telemetry` fields remain supported. Optional `provider_id`, `host_id`, `cache_accounting: "total-input"`, `cache_write_tokens` and `accepted_tasks` extend the existing `context metrics` request. No new command or telemetry store exists. `input_tokens` is the normalized total input count; `cached_tokens` counts cache reads. Supply disjoint writes only after reviewing the provider's usage semantics. Claude's API reports ordinary input, cache reads and cache creation separately; normalize their sum to total input. Do not assume a provider's write counter is disjoint from other counters without verification.

With explicit total-input accounting and both cache counters, uncached input is total minus reads minus writes. Missing counters stay NOT_MEASURED. Read ratio is cached reads / total input when both exist and total is positive; it is not a measured cache-miss rate. Detailed output appears only when an extension field is supplied, preserving legacy metric payloads. All supplied telemetry remains HOST_REPORTED_UNAUDITED. Estimated tokens, inconsistent totals and invalid costs are rejected.

`actual_cost_per_completed_task` keeps its existing meaning. Cost per accepted task requires actual cost, currency, completed count and a positive explicitly supplied accepted count no greater than completed count. Use a consistent scope including the model/tool costs relevant to the comparison. No cost is inferred from tokens, bytes or a cache ratio. Acceptance counts are caller declarations, not independent verification or approval.

The existing progressive benchmark also reports available instruction-file bytes and three synthetic repeated-invocation comparisons: unchanged instructions/task, changed task only, and changed reusable instructions. These compare file identities, not provider cache hits. Its eight retrieval cases retain required-oracle checks. Runtime timing, file reads, tool calls, retries, accepted live tasks and actual costs require separate observations on the same sources/configuration. File bytes are not billed tokens; judge total task cost and missed requirements as well as payload size.
