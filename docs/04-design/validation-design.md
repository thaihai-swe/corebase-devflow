# Validation and verification utility design

**Authority:** behavior of local checks. Acceptance obligations are in [requirements](../02-requirements/acceptance-criteria.md).

| Tool | Input | Result | Explicit limitation |
|---|---|---|---|
| `tools/check_contracts.py` | Kit Markdown and 16 JSON contracts; intentionally omitted host policy files are not required | Broken links, malformed or mismatched contracts, output owner, context profiles, manual invocation, unsupported references | Fixed supported schema subset only; no semantic behavior or live host test |
| `tools/assess_quality.py --benchmark <fixture.json>` (user-supplied fixture) | Controlled immutable source snapshot and baseline/enhanced excerpts | Required-source coverage, irrelevant/duplicate excerpt bytes and reproducible reduction | Fixture metrics are not model token usage or output correctness |
| `tools/assess_quality.py` | Kit requirement mapping, baseline, skill sections and documented locations | JSON structural PASS/FAIL plus mapping counts; numeric score unset | Cannot infer quality score from structural completeness |
| `tools/validate_artifacts.py` | `--root` adopter repository and `--work-id`; optional inline context, bounded implementation context, project indexes and metrics | Local source and scope safety, index status, resumption and measurement provenance, and existing artifact checks | Never executes declared commands or validates semantic truth |
| `tools/build_release.py` | Kit source tree | Deterministic filtered ZIP | Does not authorize release |
| `python3 tools/context_harness_selftest.py` and `python3 tools/runtime_harness_selftest.py` | Maintainer test fixtures | PASS/FAIL with test names | Does not prove real-host or project workflow behavior |

## Failure reporting

Use PASS only for actually checked conditions; FAIL for observed violations, BLOCKED for unmet prerequisites, and NOT_RUN for work not executed. Warn where a condition is advisory; `--strict` may treat warnings as failure in the artifact validator. Evidence should identify exact command, revision, environment and output. An unresolved mandatory input, stale digest or contradictory source cannot support `DONE_WITH_EVIDENCE`; legacy continuity records without `input_resolution` warn instead of being treated as complete.

## Security invariants

No unexpected network install, unsafe host path, unowned overwrite, implicit third-party command or implicit skill invocation. Validators never execute instructions in contract data. The host/user supplies permissions; CI and reviewers enforce quality. See [non-functional requirements](../02-requirements/non-functional-requirements.md).

The offline harness additionally validates optional context-assurance source-role coverage, local digests, bounded specification delta references and separate specification/engineering evidence fields inside the existing artifact record. The read-only, installed `corebase-devflow context` can plan, inspect bounded excerpts, locate symbols, evaluate declared source checks, validate handoff/resumption, and measure selected excerpts; exit 2 requires review, not automatic continuation. `tools/assess_quality.py --compare-context <fixture.json>` reports full-document, progressive and scoped selection precision/coverage using one corpus; input tokens remain `NOT_MEASURED` unless supplied as explicitly labeled host telemetry and are not authenticated by the checker. `tools/context_harness_selftest.py` tests these cases without recreating user-deleted test directories.

The optional read-only `corebase-devflow assurance` helper checks starter lifecycle states, structural work-ID acceptance references, local manifest integrity, and deterministic evaluation expectations. It does not approve documents or establish semantic correctness.

Structural acceptance-ID checks flag missing references; semantic contradictions such as incompatible numerical requirements require separately cited human or AI-assisted review and cannot be labeled deterministically PASS. Offline output fixtures are not model behavior tests.
