# CoreBase SpecHarness — Consolidated Engineering Harness Candidate

Repository-native AI software engineering harness integrating 16 skills, task-scoped context compilation, lifecycle transitions, artifact links, change-impact propagation, sourced project knowledge, and locally executed verification checks.

**Status:** tested consolidated local candidate; **not** a merged clone of the original GitHub `kit/` runtime and **not production-certified**. Review `docs/IMPLEMENTATION_AND_GAPS.md` before deployment.

## Architecture

- `skills/`: 16 `specharness-*` SDLC skill instructions.
- `specharness/context_engine.py`: context selection, digest checks, required/optional sources, bounded assembly.
- `specharness/workflow.py`: deterministic sequential workflow transitions and metadata-based review labels.
- `specharness/engine.py`: project JSON store, locking, traceability links, change invalidation and local verification checks.
- `specharness/knowledge_engine.py`: cited, digest-bound knowledge entries.
- `specharness/registry.py`: skills listing and conservative copy installation.
- `shared/` and `templates/`: standards and engineering document templates.

## Quick start

```bash
python -m unittest discover -s tests -v
python -m specharness skills
python -m specharness benchmark
python -m specharness demo --root /tmp/specharness-example
python -m specharness compile --root /tmp/specharness-example --task M04-S01 --skill specharness-specify
```

See `docs/USAGE.md` for working examples and `VALIDATION.md` for test results.

## Security boundaries

`run-check` executes arbitrary caller-supplied commands (without a shell) and **is not a sandbox**. Only trusted developers should supply commands. Approval actor strings are not cryptographically authenticated. A passing check only establishes the command returned zero on the declared local source snapshot; it does not attest the entire codebase or establish semantic correctness.
