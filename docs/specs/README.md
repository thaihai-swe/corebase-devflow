# Maintaining CoreBase DevFlow

Use the [repository layout & glossary](../reference/repository-layout.md) to locate the runtime, installable skills, shared policies/schemas, and adopter starter files. Use the [documentation authority map](../README.md#authority-map-and-reconciliation-rules) to find the owner of the behavior you are changing.

| Area | Entry point |
|---|---|
| Product intent and required behavior | [Product & requirements specification](product-and-requirements.md) and [traceability matrix](requirements-traceability.json) |
| Governed factory design and execution limits | [Design walkthrough](../guides/governed-factory.md), [Factory operations](../guides/factory-operations.md), [workspace traceability](engineering-traceability.md) and [execution boundary](factory-execution.md) |
| Handoff formats, freshness and benchmarks | [Handoff optimization](handoff-optimization.md) |
| Harness and host boundaries | [Architecture specification](architecture.md) |
| Skill definitions, workflow, context, installation & validation design | [System design specification](system-design.md) and [shared task protocol](../../shared/policies/task-workflow.md) |
| Adopter project layout & artifacts | [Artifacts & adopter layout](../reference/artifacts.md) |

See [reference evaluation](reference-evaluation.md) for upstream comparisons and pilot rubrics.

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

## Documentation inventory and ownership

Use the [authority map](../README.md#authority-map-and-reconciliation-rules) to resolve conflicts. Keep existing filenames and inbound anchors when splitting long pages. Order chapters in the index and sidebar, not filenames.

| Material | Audience and maintenance decision |
|---|---|
| Root README, Quickstart and AGENTS | Keep positioning, first installation and contribution rules separate. Link to the product definition rather than inventing competing terms. |
| Documentation index, onboarding and cheat sheet | Improve navigation for new users; retain the full skill walkthrough and short lookup card. |
| Installation and setup, CLI cookbook | Keep install options and command recipes here. Extract diagnosis and configuration lookup while preserving old entry points. |
| Adaptive work, workflows, context and memory, living knowledge | Keep as operational guides. Separate recovery instructions and longer examples from the decision tables. |
| Architecture overview, differentiation, workshop | Keep conceptual model, product hypotheses and runnable exercise distinct. |
| Skills, CLI and API, artifacts, repository layout | Keep technical lookup paths; separate terminology from layout. Check against source contracts, not marketing claims. |
| This index, product requirements, architecture, system design and traceability JSON | Maintain as the kit design baseline and coverage map. Trace changes to tests without implying approval. |
| Reference evaluation and live pilot guide | Keep scenario oracles separate from the operator protocol. Label measured results by source. |
| Visualization index and all numbered assets | Keep paths and source links. Review interpretation against the current specification before reuse. |
| Skill bundles, policies, schemas and adopter starters | Retain their existing owners. Never duplicate executable instructions or turn starter content into product policy. |
| Website home, case study and gallery | Keep presentation in the website. Stage canonical Markdown from the repository at build time. |

A tutorial starts with prerequisites and finishes with a verifiable result. A concept explains a decision, example and limit. A reference defines inputs, outputs and failures. A contributor guide names the owner, affected callers, compatibility constraints and verification. Use only applicable sections.
