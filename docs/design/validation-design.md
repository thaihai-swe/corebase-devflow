# Validation and verification utility design

**Authority:** behavior of local checks. Acceptance obligations are in [requirements](../requirements/acceptance-criteria.md).

| Tool | Input | Result | Explicit limitation |
|---|---|---|---|
| `tools/check_contracts.py` | Kit Markdown and 16 JSON contracts; intentionally omitted host policy files are not required | Broken links, malformed or mismatched contracts, output owner, context profiles, manual invocation, unsupported references | Fixed supported schema subset only; no semantic behavior or live host test |
| `tools/assess_quality.py` | Kit requirement mapping, baseline, skill sections and documented locations | JSON structural PASS/FAIL plus mapping counts; numeric score unset | Cannot infer quality score from structural completeness |
| `tools/validate_artifacts.py` | `--root` adopter repository and `--work-id`; optional inline context, bounded implementation context, project indexes and metrics | Local source and scope safety, index status, resumption and measurement provenance, and existing artifact checks | Never executes declared commands or validates semantic truth |
| `tools/build_release.py` | Kit source tree | Deterministic filtered ZIP | Does not authorize release |

## Failure reporting

Use PASS only for actually checked conditions; FAIL for observed violations, BLOCKED for unmet prerequisites, and NOT_RUN for work not executed. Warn where a condition is advisory; `--strict` may treat warnings as failure in the artifact validator. Evidence should identify exact command, revision, environment and output. An unresolved mandatory input, stale digest or contradictory source cannot support `DONE_WITH_EVIDENCE`; legacy continuity records without `input_resolution` warn instead of being treated as complete.

## Security invariants

No unexpected network install, unsafe host path, unowned overwrite, implicit third-party command or implicit skill invocation. Validators never execute instructions in contract data. The host/user supplies permissions; CI and reviewers enforce quality. See [non-functional requirements](../requirements/non-functional-requirements.md).

The read-only, installed `corebase-devflow context` can plan, inspect bounded excerpts, locate symbols, evaluate declared source checks, validate handoff/resumption, and measure selected excerpts; exit 2 requires review, not automatic continuation. Kit-level test files were removed by request. Structural checks do not establish AI behavior or host integration.

The optional read-only `corebase-devflow assurance` helper checks starter lifecycle states, structural work-ID acceptance references, local manifest integrity, and deterministic evaluation expectations. It does not approve documents or establish semantic correctness.

Structural acceptance-ID checks flag missing references; semantic contradictions such as incompatible numerical requirements require separately cited human or AI-assisted review and cannot be labeled deterministically PASS. Offline output fixtures are not model behavior tests.

Context retrieval and resumption behavior remain documented runtime capabilities. They have no kit-level automated regression suite.


The task and quality-gate schemas use the same bounded schema-subset interpreter in `runtime/common.py`. Domain validators retain ownership, dependency, evidence and authorization rules. Valid structure does not imply PASS or approval. Required project gates constrain independent task verification; see [gate rules](../../shared/quality-gates.md).

Skill contracts also use that interpreter for structural rules from `shared/skill-contract.schema.json`; `runtime/validators/check_contracts.py` adds identity, ownership, conditional applicability and cross-reference checks. Malformed shapes return validation findings. Boolean constants reject numeric lookalikes such as `1` for `true`. This corrects acceptance of schema-invalid input without changing the schema or valid contracts. The `tools/check_contracts.py` and `tools/validate_artifacts.py` paths above remain compatibility commands for these runtime validators.

Artifact validation and assurance consistency reuse their invocation's validated task plan during verification freshness checks. They still recheck current gate, source and evidence bytes. Both use the validator's lazy task loader, so diagnostics that do not inspect task YAML retain their standard-library-only setup. Artifact validation checks requirements from one source snapshot per invocation; no snapshot is persisted.

The kit has no automated regression suite. Contract checking and release packaging provide structural validation only.
