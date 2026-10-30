# Context and memory — host-assisted practice

For explicit source-bound contexts, run the optional read-only helper from the kit checkout: `python3 tools/context_harness.py plan --project /path/to/project --skill devflow-engineering-design --work-id FEAT-001 --request /path/to/request.json`. The request JSON declares an `objective` and `bindings` keyed by input ID in the chosen skill contract; optional `scope_paths`, excluded candidates with reasons, and `semantic_tools_available` inform (but do not execute) scoped retrieval. Exit code 2 means source completeness is blocked, not failed execution. `symbol` inspects one scoped source and `resume` rechecks a prior JSON receipt with no automatic skill invocation.

A request for the selected design skill can look like this (paths must exist within the adopter project):

```json
{
  "objective": "Design FEAT-001",
  "bindings": {
    "feature_specification": {"paths": ["artifacts/FEAT-001/feature-specification.md"], "reason": "Governing scope"},
    "acceptance_criteria": {"paths": ["artifacts/FEAT-001/feature-specification.md"], "reason": "Governing acceptance criteria"},
    "architecture_constraints": {"applicable": false},
    "existing_code_and_tests": {"applicable": false}
  },
  "scope_paths": ["artifacts/FEAT-001/feature-specification.md"]
}
```

The program prints JSON without writing to the repository. Save a receipt explicitly only if useful inside an existing work artifact, and do not convert it into a new source of truth. For a stored JSON receipt, use `python3 tools/context_harness.py resume --project /path/to/project --record /path/to/receipt.json`; for a bounded source symbol lookup, use `python3 tools/context_harness.py symbol --project /path/to/project --file src/module.py --name function_name`. A text fallback does not establish semantic references. Benchmark comparisons use `tools/assess_quality.py --compare-context <fixture.json>` with declared full-document, progressive and scoped excerpt selections; no model-token savings claim follows from file-size reduction.


This kit does not compile or persist conversation context. The coding host supplies model context. The user invokes one skill explicitly; the skill reads its `references/contract.json` and follows [context selection](../../shared/context-selection.md): identify scope, resolve mandatory and applicable conditional inputs, inspect relevant code/tests, expand only for a specific dependency, and stop once sufficient context is available. Missing, stale or conflicting sources become blockers instead of guessed facts. The skill may suggest—but never invoke—the next stage.

For focused work, start with the selected work ID and its canonical task/requirement, then read only matching engineering conventions (`docs/00-project/engineering-conventions.md`) and bounded-domain terminology (`docs/00-project/glossary.md`), before opening adjacent code/tests. Verified technology-specific conventions must have a source. For implementation, record relevant code examples, prohibited changes and exact validation commands without claiming execution. On resumption, recheck source revisions and any dirty or unknown working-tree state. Optional `context_metrics` distinguishes selected excerpt bytes/chars from host telemetry tokens; absent telemetry means NOT_MEASURED, not zero. The maintainer's controlled benchmark can be run with `python tools/assess_quality.py --benchmark <fixture.json>` and does not prove model savings.

Durable knowledge resides in project `docs/00-project/memory/` with timestamps, exact sources, review triggers and supersession. Evidence and decisions remain in canonical docs and `artifacts/`. Do not store secrets, transcript dumps or unsupported claims. Review changed sources before reusing older notes. The existing output/handoff should retain the work ID, source paths and revisions, unresolved decisions, execution evidence and next manual step. Optional embedded `devflow-context-json` blocks are checked by `tools/validate_artifacts.py` from the kit source; no persistent conversation cache or context daemon is installed.
