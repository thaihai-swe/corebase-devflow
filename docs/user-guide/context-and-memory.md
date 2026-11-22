# Context and memory — host-assisted practice

DevFlow can keep project/skill rules stable and retrieve task-specific content separately. It cannot reorder hidden host prompts, force cache hits or control compaction. Keep volatile task status and logs out of AGENTS.md and SKILL.md. A matching source digest does not prove the host still has its content; reload mandatory content when starting a new conversation. Never add unused instructions merely to reach a provider cache threshold.

The existing `context metrics` command accepts optional detailed host telemetry, with no new setup. Use normalized total input for `input_tokens`; supply `cached_tokens` for reads and disjoint `cache_write_tokens` only with `cache_accounting: "total-input"`. Optional host/provider IDs label observations. `accepted_tasks` separates caller-reported accepted work from completed work for actual cost accounting. Omitted data remains NOT_MEASURED, and supplied values remain unaudited. See [measurement semantics](../../shared/context-selection.md#measurement-and-normalized-cache-accounting) before mapping provider usage fields. No actual cache benefit is claimed by a fixture comparison.

Keep the complete project documentation kit, but retrieve only what applies. Start with instructions and, when needed, `docs/README.md` and the project profile. Bind relevant conventions, requirements, architecture and component designs to the current skill's input roles; use exact headings/IDs to exclude unrelated sections. `plan` blocks mandatory unstarted/empty documents. `sources` and `reference` retain status and blockers instead of claiming template completeness; bare unstarted sources omit guidance. Use explicit ranges or raw `inspect` to edit templates. No starter is approved merely because it exists. See [document applicability](../../shared/context-selection.md#documentation-routing-and-starter-applicability).

For explicit source-bound contexts, run the optional read-only helper through `./.corebase-devflow/bin/corebase-devflow context` from the project root; maintainers can run the same script from the kit checkout: `python3 tools/context_harness.py plan --project /path/to/project --skill devflow-engineering-design --work-id FEAT-001 --request /path/to/request.json`. The request JSON declares an `objective` and `bindings` keyed by input ID in the chosen skill contract; optional `scope_paths`, excluded candidates with reasons, and `semantic_tools_available` inform (but do not execute) scoped retrieval. Exit code 2 means source completeness is blocked, not failed execution. `symbol` inspects one scoped source; `inspect` returns a bounded numbered excerpt; `assure` structurally checks a plan; `resume` rechecks a prior JSON receipt; `handoff` validates a handoff/resumption; and `metrics` measures selected excerpts, with no automatic skill invocation.

A request for the selected design skill can look like this (paths must exist within the adopter project):

```json
{
  "objective": "Design FEAT-001",
  "bindings": {
    "work_requirements": {"paths": ["artifacts/FEAT-001-lifecycle/requirements.md"], "reason": "Governing scope"},
    "acceptance_criteria": {"paths": ["artifacts/FEAT-001-lifecycle/requirements.md"], "reason": "Governing acceptance criteria"},
    "architecture_constraints": {"applicable": false},
    "existing_code_and_tests": {"applicable": false}
  },
  "scope_paths": ["artifacts/FEAT-001-lifecycle/requirements.md"]
}
```

The program prints JSON without writing to the repository. Save a receipt explicitly only if useful inside an existing work artifact, and do not convert it into a new source of truth. For a stored JSON receipt, use `python3 tools/context_harness.py resume --project /path/to/project --record /path/to/receipt.json`; for a bounded source symbol lookup, use `python3 tools/context_harness.py symbol --project /path/to/project --file src/module.py --name function_name`. A text fallback does not establish semantic references. Example installed-project commands: `./.corebase-devflow/bin/corebase-devflow context inspect --project . --file src/module.py --start-line 1 --lines 20`, `./.corebase-devflow/bin/corebase-devflow context assure --project . --record /path/to/plan.json`, and `./.corebase-devflow/bin/corebase-devflow context handoff --project . --record /path/to/handoff.json`. Nonzero exit 2 means review is required; exit 1 indicates an invalid request or tool error. These helpers return JSON to stdout without writing records or creating a background process. Output redaction is best effort, and host-level secrets permissions are still essential. Benchmark comparisons use `tools/assess_quality.py --compare-context <fixture.json>` with declared full-document, progressive and scoped excerpt selections; no model-token savings claim follows from file-size reduction.


This kit does not compile or persist conversation context. The coding host supplies model context. The user invokes one skill explicitly; the skill reads its `references/contract.json` and follows [context selection](../../shared/context-selection.md): identify scope, resolve mandatory and applicable conditional inputs, inspect relevant code/tests, expand only for a specific dependency, and stop once sufficient context is available. Missing, stale or conflicting sources become blockers instead of guessed facts. The skill may suggest—but never invoke—the next stage.

For focused work, start with the selected work ID and its canonical task/requirement, then read only matching engineering conventions (`docs/project/engineering-conventions.md`) and bounded-domain terminology (`docs/project/glossary.md`), before opening adjacent code/tests. Verified technology-specific conventions must have a source. For implementation, record relevant code examples, prohibited changes and exact validation commands without claiming execution. On resumption, recheck source revisions and any dirty or unknown working-tree state. Optional `context_metrics` distinguishes selected excerpt bytes/chars from host telemetry tokens; absent telemetry means NOT_MEASURED, not zero.

Durable knowledge resides in project `docs/project/memory/` with timestamps, exact sources, review triggers and supersession. Evidence and decisions remain in canonical docs and `artifacts/`. Do not store secrets, transcript dumps or unsupported claims. Review changed sources before reusing older notes. The existing output/handoff should retain the work ID, source paths and revisions, unresolved decisions, execution evidence and next manual step. Optional embedded `devflow-context-json` blocks are checked by `.corebase-devflow/bin/corebase-devflow validate artifacts` after installation (or the kit-source copy for maintainers); no persistent conversation cache or context daemon is installed. All installed context helpers are read-only and follow the existing ownership manifest. For optional context metrics, submit a small JSON selection containing `excerpts` (`path`, `start_line`, `end_line`); real token values require explicitly supplied host telemetry, and local byte counts are never claimed to be model tokens.

## Task-aware progressive retrieval

Start with `context task --work-id FEAT-001 --task-id T001 --skill devflow-development-implement`. Then use `context plan` with explicit role bindings and optional exact reference selectors. Required engineering sources are retrieved immediately; use `context reference --file PATH --id AC-01` or `context symbol --file PATH --name Class.method --with-excerpt` for a focused expansion. Every expansion in a `context sources` request needs a reason.

For actual execution evidence, `context evidence --work-id FEAT-001 --task-id T001 --failed-only` returns summaries. Add `--check-id RUN-001 --start-line 1 --max-lines 25` to open a bounded diagnostic excerpt. Logs are not returned by default. Use `context resume --record RECEIPT` to recheck material fingerprints and selected canonical task state before reusing context.

All examples use the same existing launcher and explicit uv environment. JSON is compact by default; add `--human` to inspect it. Exit 0 means structural retrieval succeeded, exit 2 means partial/ambiguous/missing/stale/review-required context, and exit 1 means invalid input, unsafe paths or utility errors. Resolve continuations before claiming complete context. See the [three-level contract, limits, trust and metrics](../../shared/context-selection.md#three-retrieval-levels-within-the-eight-phases).

A task ID is not required for discovery, architecture, planning or existing bounded small-fix contexts.

For engineering stages with an existing work directory, `context assemble` supports both receipt-backed reuse (`--from-skill PRODUCING_SKILL`) and fresh input resolution (omit the flag). Explicitly resolve conditional roles. Use `reuse-auto` instead only when a reference plan is sufficient; do not run both by default. See [runtime interface](../reference/runtime-interface.md#bounded-context-assembly).

## Retrieve a definition or policy without writing a request file

For a single document, batch specific IDs via `context sources --file PATH --id REQ-001 --id AC-001 --compact`, or select a unique heading via `--heading`. For a shared rule, use `context sources --policy workflow-and-handoffs.md --heading 'Cross-skill context reuse boundary' --compact`. The output includes the original source path, digest and line coordinates. Inspect blockers, clipping and continuations; expand only when needed. These options are optional and do not replace the selected skill's required context or approval checks.
