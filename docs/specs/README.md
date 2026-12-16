# Maintaining CoreBase DevFlow

Use the [repository layout & glossary](../reference/repository-layout.md) to locate the runtime, installable skills, shared policies/schemas, and adopter starter files. Use the [documentation authority map](../README.md#authority-map-and-reconciliation-rules) to find the owner of the behavior you are changing.

| Area | Entry point |
|---|---|
| Product intent and required behavior | [Product & requirements specification](product-and-requirements.md) and [traceability matrix](requirements-traceability.json) |
| Harness and host boundaries | [Architecture specification](architecture.md) |
| Skill definitions, workflow, context, installation & validation design | [System design specification](system-design.md) and [shared task protocol](../../shared/policies/task-workflow.md) |
| Adopter project layout & artifacts | [Artifacts & adopter layout](../reference/artifacts.md) |

See [reference evaluation](reference-evaluation.md) for the orders fixture prerequisites, upstream comparisons and scenario rubrics.

## Verify changes

Run from the kit root with Python 3.9 or later.

```bash
# Aggregate: contracts, assessment, tests, dry-run scenarios and Codex, Claude and OpenCode installed layouts (no live models)
python3 tools/assess_quality.py --offline-suite

# Individual diagnostics
PYTHONPATH=runtime python3 -m devflow_runtime.validators.contracts
python3 tools/assess_quality.py
python3 -m unittest discover -s tests -v
python3 tools/assess_quality.py --benchmark-feature --host codex
python3 tools/assess_quality.py --benchmark-feature --host claude
python3 tools/assess_quality.py --benchmark-feature --host opencode
python3 tools/assess_quality.py --benchmark-transport --repeats 5
python3 tools/context_cost.py
```

For documentation changes, run `npm ci` in `website/` on first setup, then `npm run docs:build` there. Edit `QUICKSTART.md` and `docs/` at the repository root, not the generated `website/src/docs/` copy.

The installed fixtures exercise the CLI with scripted edits and synthetic decisions in temporary projects. Use the [live pilot evaluation guide](../guides/live-pilot-evaluation.md) to measure actual host behavior and collect independent review evidence.
