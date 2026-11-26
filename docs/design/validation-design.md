# Validation and verification utility design

**Authority:** behavior of local checks. Acceptance obligations are in [requirements](../requirements/acceptance-criteria.md).

| Tool | Input | Result | Explicit limitation |
|---|---|---|---|
| `tools/check_contracts.py` | Kit Markdown and 16 JSON contracts; intentionally omitted host policy files are not required | Broken links, malformed or mismatched contracts, output owner, context profiles, manual invocation, unsupported references | Fixed supported schema subset only; no semantic behavior or live host test |
| `tools/assess_quality.py` | Kit requirement mapping, baseline, skill sections and documented locations | JSON structural PASS/FAIL plus mapping counts; numeric score unset | Cannot infer quality score from structural completeness |
| `tools/validate_artifacts.py` | `--root` adopter repository and `--work-id`; optional inline context, bounded implementation context, project indexes and metrics | Local source and scope safety, index status, resumption and measurement provenance, and existing artifact checks | Never executes declared commands or validates semantic truth |

## Failure reporting

Use PASS only for actually checked conditions; FAIL for observed violations, BLOCKED for unmet prerequisites, and NOT_RUN for work not executed. Warn where a condition is advisory; `--strict` may treat warnings as failure in the artifact validator. Evidence should identify exact command, revision, environment and output. An unresolved mandatory input, stale digest or contradictory source cannot support `DONE_WITH_EVIDENCE`; legacy continuity records without `input_resolution` warn instead of being treated as complete.

## Security invariants

No unexpected network install, unsafe host path, unowned overwrite, implicit third-party command or implicit skill invocation. Validators never execute instructions in contract data. The host/user supplies permissions; CI and reviewers enforce quality. See [non-functional requirements](../requirements/non-functional-requirements.md).

The read-only, installed `corebase-devflow context` can plan, inspect bounded excerpts, locate symbols, evaluate declared source checks, validate handoff/resumption, and measure selected excerpts; exit 2 requires review, not automatic continuation. A focused standard-library regression suite lives at `runtime/test_context_workflow.py`. It tests selected context and workflow behaviors, not host execution or semantic correctness.

The optional read-only `corebase-devflow assurance` helper checks starter lifecycle states, structural work-ID acceptance references, local manifest integrity, and deterministic evaluation expectations. It does not approve documents or establish semantic correctness.

Structural acceptance-ID checks flag missing references; semantic contradictions such as incompatible numerical requirements require separately cited human or AI-assisted review and cannot be labeled deterministically PASS. Offline output fixtures are not model behavior tests.

Context retrieval and selected engineering preflight behaviors have a focused offline regression suite. Full runtime integration and host-backed engineering verification remain untested.


Project-local file locators across task schemas, artifact validation and assurance share `runtime/common.py::project_file`. This enforces relative POSIX-style paths, rejects symlink traversal, and verifies containment without adding context-specific permissions; context inspection retains its stricter sensitive-source exclusions. Domain validators still decide whether files must exist and which document types may be read.

The task and quality-gate schemas use the same bounded schema-subset interpreter in `runtime/common.py`. Domain validators retain ownership, dependency, evidence and authorization rules. Valid structure does not imply PASS or approval. Required project gates constrain independent task verification; see [gate rules](../../shared/quality-gates.md).

Skill contracts also use that interpreter for structural rules from `shared/skill-contract.schema.json`; `runtime/validators/check_contracts.py` adds identity, ownership, conditional applicability and cross-reference checks. Malformed shapes return validation findings. Boolean constants reject numeric lookalikes such as `1` for `true`. This corrects acceptance of schema-invalid input without changing the schema or valid contracts. The `tools/check_contracts.py` and `tools/validate_artifacts.py` paths above remain compatibility commands for these runtime validators.

Artifact validation and assurance consistency reuse their invocation's validated task plan during verification freshness checks. They still recheck current gate, source and evidence bytes. Both use the validator's lazy task loader, so diagnostics that do not inspect task YAML retain their standard-library-only setup. Artifact validation checks requirements from one source snapshot per invocation; no snapshot is persisted.

The kit includes a focused offline context/workflow regression suite. Contract checking and offline kit assessment provide structural validation only; distribution packaging is outside the installed engineering runtime. To validate task, context, installer and host behavior, run explicitly chosen representative scenarios and record their observed outputs, environment and source revision; see the [live pilot guide](../user-guide/live-pilot-evaluation.md).

## Validation evidence tiers

| Tier | Suitable checks | Permitted conclusion | Not established |
|---|---|---|---|
| T1 — Static documentation | Link checking, contract structure, ownership and requirement mappings | Referenced declarations are structurally consistent | Runtime behavior, skill adherence |
| T2 — Deterministic runtime | Execute installer/utility commands on isolated fixtures, inspect outputs and error codes | Observed local behavior for tested cases | Model behavior, production assurance |
| T3 — Host integration | Explicitly invoke skills in a real supported coding host, capture artifacts and permissions | Observed host integration in tested environment | Universal compatibility or automated governance |
| T4 — Engineering pilot | Independent criteria-based review across representative bug, feature, security-sensitive and resume cases | Observed engineering outcomes, gaps and limitations | Unmeasured performance improvements or approval |

T1 is not a substitute for T2–T4. No tier automatically grants human approval. A scenario that was not run stays `NOT_RUN`; a partially observed case must not be called `PASS`.

## Integrated read-only workflow preflight

`runtime/workflow.py` exposes `workflow preflight` through the installed launcher. It composes the existing canonical artifact validator, explicit SHA-256 source comparisons, and optional declared change-impact analysis. It does not modify work, infer applicability for absent stages, execute tests, authorize implementation, or approve a release. The output includes `artifact_findings`, `source_checks`, optional `impact`, `blockers`, and unresolved claims. The `STRUCTURALLY_CHECKED` status means that no *preflight blocker* was detected; review artifact warnings and applicability decisions before engineering use. A `REVIEW_REQUIRED` result has exit status 2, and invalid input has exit status 1. A high-risk preflight always requests human/security review rather than granting approval.

Expected source digests are supplied by the caller in a bounded, local JSON file. They are not a substitute for semantic source-selection judgment. Changes are analyzed from declared IDs/paths and may leave unknown external callers or cross-work dependencies. No persistent invalidation is performed automatically.

## Regression and integration recipe

Run `python -m unittest discover -s runtime -p 'test_*.py' -q` from the kit root. The source suite includes context/workflow, automatic handoff, and roadmap tests. The roadmap tests cover route escalation, delta preview, table/bullet reconciliation, stale or ambiguous sources, path safety, no automatic approval, bounded assembly and duplicate excerpts. The kit CI recipe performs these offline checks and installer smoke checks on supported Python versions; a configuration is not evidence of a hosted run. For model/host evaluation use a same-snapshot pilot with separately recorded host metrics. Do not convert local source bytes to actual billed tokens.

Roadmap regression coverage also includes selected task projection (without unrelated task bodies), explicit current user objectives without authorization inference, missing requirements convergence, and an actual section-retrieval comparison against the same source snapshot.
