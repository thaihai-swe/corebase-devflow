# Runtime interfaces

Context command names, default bounds and existing fields remain unchanged. Internal task/evidence projections can share one validated selection within a plan; the evidence summary rechecks its YAML digest before reuse. No selection survives the invocation. Installed contracts are checked against each host's manifest digest and parsed from those same bounded bytes. Compatibility wrappers in `tools/` remain supported.

`context metrics` retains legacy `host_telemetry` requests. Optional fields are `provider_id`, `host_id`, `cache_accounting` (`total-input`), `cache_write_tokens` and `accepted_tasks`. Detailed requests add `host_reported_cache_write_tokens`, `host_reported_uncached_input_tokens`, `host_reported_cache_read_ratio`, `host_provider_id`, `host_id`, `cache_accounting`, `accepted_task_count` and `actual_cost_per_accepted_task` to the existing result. Missing values are NOT_MEASURED. Cached reads and disjoint writes cannot exceed normalized total input. Accepted count requires completed count and cannot exceed it. No provider pricing or live cache lookup occurs. See [accounting and trust](../../shared/context-selection.md#measurement-and-normalized-cache-accounting).

## Ownership

`runtime/tasks/` owns canonical task parsing, state transitions, migration and persistence. `runtime/context_harness/` owns source planning, selective retrieval, evidence projections and freshness. `runtime/validators/` owns artifact and skill-contract validation. `runtime/assurance/` owns read-only engineering diagnostics. `runtime/impact.py` owns read-only change assessment. `runtime/workflow.py` composes a read-only preflight without inventing a second task ledger. `runtime/quality.py` evaluates project gates and records authorized observed checks through the task runtime. `runtime/providers.py` retains explicitly trusted provider execution. `runtime/common.py` supplies shared identifier, lexical path, integer, check-outcome and bounded schema-subset validation.

Task parsing and semantic validation belong to `tasks/schema.py`; `tasks/store.py` owns locked, atomic persistence; `tasks/lifecycle.py` owns transitions and verification freshness. Context planning belongs to `context_harness/cli.py`; `context_sources.py` owns bounded source/reference inspection and `context_tasks.py` projects task and evidence state through those canonical owners. Task-specific freshness calls the lifecycle validator instead of maintaining another task ledger. Installation and managed-file integrity belong to `tools/install_skills.py`.

The dispatcher and installer use these exact runtime sources. The small `tools/` entry points preserve established maintainer commands and imports; they contain no runtime implementation. Other tools own installation, tests and offline evaluation; release packaging is outside the kit. No runtime command imports maintainer-only tools. Source and installed layouts agree. Dependencies are declared in `pyproject.toml`, locked in `uv.lock` and installed with uv into their respective `.venv` directories; third-party source is not bundled.

## Commands

Source launcher: `./runtime/bin/corebase-devflow`. Installed launcher: `./.corebase-devflow/bin/corebase-devflow`. Existing task, context, assurance, doctor and artifact commands retain their arguments. See [task commands](../../shared/task-workflow.md) and [context commands](../../shared/context-selection.md).

| Command group | Supported operations | Owner |
|---|---|---|
| `task` | show, list, validate, approve, start, progress, check, finish, block, verify, refresh, revise, migrate | `runtime/tasks/cli.py` |
| `context` | plan, task, sources, index, reference, evidence, inspect, symbol, assure, resume, handoff, metrics | `runtime/context_harness/context_commands.py` (compatibility entry: `cli.py`) |
| `impact` | analyze | `runtime/impact.py` |
| `workflow` | preflight | `runtime/workflow.py` |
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

### Workflow preflight (read-only)

```sh
./runtime/bin/corebase-devflow workflow preflight --project /path/to/project --work-id FEAT-001 --mode standard --human
./runtime/bin/corebase-devflow workflow preflight --project /path/to/project --work-id FEAT-001 --expected-sources docs/project/known-source-digests.json
./runtime/bin/corebase-devflow workflow preflight --project /path/to/project --work-id FEAT-001 --changed-file src/transactions.py
```

The optional digest file must be a JSON object mapping safe project-relative source paths to `sha256:<hex>` fingerprints recorded before the change. The command reports actual declared impact and outstanding uncertainty, but never updates task YAML or invokes skills. Missing workflow stages with a structurally valid omission are labeled `OMISSION_DECLARED_AS_CHECKED` and retain the declared reason and source references. Invalid or duplicate declarations are rejected atomically. Other missing stages remain unresolved; the canonical stage-applicability record and risk mode must be interpreted by an authorized reviewer. Exit 0 = structurally checked, exit 2 = review required, exit 1 = invalid input/error. No status implies tests executed, complete dependency discovery, engineering approval, or host permission enforcement.

## Context optimization commands

`context sources --request REQUEST.json` accepts an exact Markdown `heading` selector (instead of `reference`/`symbol`), and `limits.max_context_bytes` to bound selected excerpt payload. A PARTIAL response includes a selector offset and **does not** certify completeness. `max_response_bytes` independently bounds the whole response. `context index --request REQUEST.json [--write-cache]` reads a JSON request with `{"paths":["docs/architecture/architecture-overview.md"]}`; it indexes only explicitly named Markdown/Python files. The optional derived cache is stored under `.corebase-devflow/cache/context-index-v1.json`, outside managed manifest-owned runtime files. It is safe to discard and never serves as an authority or replacement for live fingerprints. CLI request values are **paths to JSON files**, not inline JSON strings.

Examples:

```sh
printf '%s\n' '{"paths":["docs/architecture/architecture-overview.md"]}' > /tmp/devflow-index-request.json
./.corebase-devflow/bin/corebase-devflow context index --project . --request /tmp/devflow-index-request.json --write-cache
printf '%s\n' '{"sources":[{"path":"docs/architecture/architecture-overview.md","heading":"Overview","reason":"selected design section"}],"limits":{"max_context_bytes":8192}}' > /tmp/devflow-sources-request.json
./.corebase-devflow/bin/corebase-devflow context sources --project . --request /tmp/devflow-sources-request.json
```

A heading must actually exist and be unique in the chosen file; otherwise the result indicates missing or ambiguous context. Tests: `python runtime/test_context_workflow.py -q`. Prompt-caching and cross-skill context reuse remain separate, host-dependent design topics.


### Automatic derived handoffs (context harness)

After a selected skill writes its output artifact, the host may run:

```bash
corebase-devflow context handoff-create --project . --work-id FEAT-001 --skill devflow-engineering-specify
```

Optionally `--artifact ARTIFACT_PATH` selects a contract-owned output; `--source-plan FILE` imports a previously generated context plan's material source references; `--no-write` emits the receipt without persisting it. Receipts are derived, non-authoritative files in `.corebase-devflow/cache/handoffs/`. They contain observed file identities, never inferred acceptance or approval.

For a manually invoked next skill:

```bash
corebase-devflow context reuse-auto --project . --work-id FEAT-001 \
  --skill devflow-engineering-design --from-skill devflow-engineering-specify \
  --not-applicable architecture_constraints --not-applicable existing_code_and_tests
```

`--source ROLE=PATH` explicitly binds an additional current source; `--host-context-asserted` records an unverified same-conversation assertion (does not suppress required retrieval). The command does not load complete sources, invoke the skill, or interact with provider prompt caches. Missing/changed inputs require resolution.


`corebase-devflow context prompt-layout --project . --work-id FEAT-001 --skill devflow-engineering-design` emits a provider-neutral recommended ordering for stable host/project/current-skill instructions and dynamic work context; it never calls a model API or asserts a cache hit.

## Workflow route, living requirements preview and convergence

| Command | Inputs | Result |
|---|---|---|
| `workflow route` | `--profile quick|standard|high-risk|full`; repeatable `--risk security|sensitive-data|migration|public-interface|production` | Suggested manual skill route, declared-risk escalation and guardrails |
| `workflow delta-preview` | `--project . --work-id WORK_ID`; optional `--expected-target sha256:...` | `NOT_DECLARED`, `PREVIEW_ONLY`, `STALE_BASE`, `REVIEW_REQUIRED`, or `MATCHES_PREVIEW_AS_CHECKED`; exact unified diff and target fingerprint when previewed |
| `workflow converge` | `--project . --work-id WORK_ID` | Combined validator, consistency and delta status; `STRUCTURALLY_CHECKED` or `REVIEW_REQUIRED` |

All are read-only. `--human` indents JSON. Exit 0 means the selected operation succeeded structurally (including preview-only or no optional delta); exit 2 requests review for stale/incomplete declared records; exit 1 reports invalid input or another handled error. No test execution or human approval is inferred. The delta preview uses the default SRS path, exact simple declarations, LF line endings and an observed base fingerprint. Custom SRS layouts remain manual.

## Bounded context assembly

```bash
corebase-devflow context assemble --project . --work-id FEAT-001 \
  --skill devflow-engineering-design --from-skill devflow-engineering-specify \
  --heading 'work_requirements=Behavioral specification' \
  --heading 'acceptance_criteria=Behavioral specification' \
  --source architecture_constraints=docs/architecture/architecture-overview.md \
  --max-context-bytes 8192
```

With `--from-skill`, the example requires an actual receipt. Omit that flag on `assemble` or `reuse-auto` to resolve the current contract without a receipt; required known artifact roles are freshly read, and conditional/optional roles must be explicitly bound or excluded as applicable. Named missing or invalid receipts remain errors. Both modes require the named headings and sources, and resolution of remaining conditional roles (use explicit `--source ROLE=PATH` or, only when justified, `--not-applicable ROLE`). Repeat `--source` for multiple paths. `--reference ROLE=ID` and `--symbol ROLE=NAME` are alternatives to `--heading ROLE=TITLE`; select at most one kind per role. `--max-lines`, `--max-sources` and `--max-response-bytes` use existing bounded retrieval limits. Results contain the reuse plan, retrieved excerpts, deduplicated selectors, continuation/failure details and `semantic_sufficiency: NOT_EVALUATED`. Review source changes and partial/missing details and use `context sources` or the existing explicit plan to expand. A host-context assertion is unverified and cannot suppress source checks. The assembly excludes prior skill instructions but does not remove earlier messages from the host's context or guarantee caching. `--objective` on `reuse-auto` or `assemble` accounts for an explicitly provided current user intent; it is not approval or task authorization. When an applicable input is the canonical implementation task YAML, use `--task-id TASK_ID` to retrieve the existing bounded task projection, not a raw YAML excerpt. Without selection, the assembly reports review required. Inspect task projection blockers and freshness, and use existing authorization and lifecycle operations separately.

## Direct source selection and compact responses

```sh
corebase-devflow context sources --file artifacts/FEAT-001-example/requirements.md --id REQ-001 --id AC-001 --compact
corebase-devflow context sources --file src/transactions.py --symbol TransactionService.query --compact
corebase-devflow context sources --policy workflow-and-handoffs.md --heading 'Cross-skill context reuse boundary' --compact
corebase-devflow context assemble --project . --work-id FEAT-001 --skill devflow-engineering-design --compact
```

`context sources` accepts either `--request` or direct selection: exactly one of `--file` (project-relative) and `--policy` (a shared Markdown filename), plus one or more `--id`, `--heading` or `--symbol` selectors (`--symbol` requires `--file`). Direct selectors use the existing bounded retrieval implementation, including ambiguity, placeholder, redaction and aggregate-budget checks. Policy results identify `source_scope: KIT_SHARED_POLICY`; their paths are relative to the kit root, not the adopter project root. The named definition must exist and be unique. Partial or clipped output remains incomplete.

`--compact` is opt-in for `assemble`, `sources`, `reference`, `task`, `evidence`, `inspect`, and `symbol`. A compact response carries `excerpt_line_encoding: number-text-pairs-v1`; numbered `lines` arrays use `[line_number, text]` pairs instead of `{ "line": n, "text": "..." }`. Empty arrays and other fields retain their meaning. The output is still JSON; consumers expecting the old format must omit the flag or expand these pairs. No status, source digest, blocker, or continuation is dropped. The response byte limit applies to the resulting serialization. A response that exceeds it still returns the existing incomplete continuation response. Excerpt-byte metrics refer to the original excerpt serialization, not compact transport bytes.

`context prompt-layout` retains its v1 `ordered_layers` and `references` fields. The instruction layer additionally exposes ordered `prefix_segments` (`PROJECT`, `CURRENT_SKILL`) for cache-friendly composition. These contain only reference metadata, not prior skill instructions or provider cache keys. Missing selected-skill entry or contract is an error.

Prompt-layout also emits `shared_policy_references` (stable workflow/context policy metadata) and `context_budget` (byte-based retrieval defaults and skill-entry target). These fields are advisory to host prompt construction; package validation enforces the skill entry target. Required evidence cannot be dropped to meet a budget.

## Runtime entry-point consolidation (maintainer contract)

The legacy Python entry points under `tools/` remain public compatibility interfaces. Seven thin wrappers (`check_contracts.py`, `context_harness.py`, `context_sources.py`, `context_tasks.py`, `engineering_assurance.py`, `providers.py`, and `validate_artifacts.py`) delegate through a single local `tools/_runtime_entry.py` loader to implementations in `runtime/`. Do not move implementation logic back into wrappers. Keep wrapper filenames, callable exports, and documented CLI options stable; regression tests cover import and CLI help behavior. The loader uses only Python's standard library and does not invoke an agent or change project artifacts.

## Maintainer utility boundaries

The runtime CLI is the stable public entry point; the seven compatibility wrappers in `tools/` delegate to runtime owners rather than containing separate business logic. The installer is the only owner of the installed file-ownership registry (`.corebase-devflow/manifest.json`). This **necessary safety record** is distinct from the removed release-archive checksum sidecar. Project documentation, task YAML, quality evidence and approvals are never installer-manifest entries.

Maintainer-only checks are `tools/check_contracts.py`, `tools/assess_quality.py`, and the `runtime/test_*.py` suite. The optional `tools/evaluate_pilot.py` accepts externally recorded observations; it does not launch coding hosts. Source ZIP building and archive-manifest issuance are deliberately **outside the kit**; maintainers may use their own version-control or distribution pipeline. No runtime command depends on a release ZIP builder.

The launcher dispatches to existing task, context, impact, workflow, quality, provider, validation, assurance and doctor modules. Public command names remain unchanged. Runtime component dependencies are one-directional where practical: CLI composition may call canonical task and validation owners, while artifact/task owners must not persist derived context projections. Shared invariants belong to `runtime/common.py`; domain-specific policy remains with its domain owner. Avoid adding a duplicate task ledger, a second JSON/YAML parser, or a separate workflow daemon.

Offline benchmarks (`tools/assess_quality.py --benchmark-feature` and `--benchmark-transport`) check fixed local fixtures and subprocess overhead, not actual host token usage. Before asserting AI quality, token/cost or latency improvement, compare real host runs using the recorded pilot observation schema and independent outcome review. Deployment authorization and security decisions remain human/host responsibilities.


## Runtime ownership and CLI boundary

`runtime/context_harness/context_commands.py` owns argument parsing and command
selection for the context CLI. `runtime/context_harness/cli.py` owns the existing
context orchestration functions and retains a backward-compatible `main(argv=None)`
entry point. `context_sources.py` owns source selection and read limits;
`context_tasks.py` owns task-context projection. Domain code must not import
command parser state or infer authority from a CLI flag.

JSON retrieval metadata in the optional context index is parsed using the shared
bounded, duplicate-key-rejecting JSON object reader. The cache remains disposable
and non-authoritative; invalid content is ignored and recomputed.
