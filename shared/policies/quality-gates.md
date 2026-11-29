# Project quality gates

The normative configuration shape is [quality-gates.schema.json](../schemas/quality-gates.schema.json). Gate outcomes use [engineering integrity](engineering-integrity.md); human decisions follow [approval rules](quality-gates.md#approvals-and-evidence-based-gates). Task state remains in [implementation-tasks.json](task-workflow.md).

A project may explicitly create `.corebase-devflow/config/quality-gates.json`. Installation does not create or enable gates. Only the conventional path governs automatic task-verification enforcement. `--config` can validate or evaluate an alternate proposal; place the authorized governing configuration at the conventional path before relying on task enforcement. A gate identifies a category, task, applicability, reason and execution-check IDs. Optional `work_ids` restricts a gate to named work items; without it, the gate applies to the selected work item. Task IDs are local to that work item. Nonmatching work gates are excluded before task resolution. Categories cover contracts, specifications, static analysis, types, unit tests, integration, security, verification and release. Categories describe checks; a scanner PASS does not certify security.

`check_ids` names successive attempts at one check, not a list of different required tests. The last recorded attempt determines its current outcome. Use separate gates for separate mandatory checks. Retain failed attempts and logs. Adding a run ID changes the configuration fingerprint and requires new evidence. Provision prospective run IDs before execution when practical.

```json
{
  "schema_version": "1",
  "gates": [{
    "id": "UNIT",
    "category": "unit",
    "applicability": "required",
    "reason": "Session timeout regression oracle",
    "task_id": "T001",
    "check_ids": ["RUN-001", "RUN-002"],
    "command": ["python", "tests/check_session.py"],
    "timeout_seconds": 60
  }]
}
```

This is an illustrative project configuration. The script must exist and be reviewed. `required`, `optional` and `not_applicable` each require an explicit reason. An empty applicable required set does not establish readiness. An optional failure remains visible but does not block unrelated required gates.

## Execution and evidence

`quality validate` returns the configuration SHA-256 for review. `quality run` requires that exact digest, `--trust-project-config`, current task digest and the existing implementation authorization receipt. It only runs an approved task under its current implementation actor and plan revision. It uses structured arguments and no shell. Shell interpreters, inline `-c` command strings and shell-expression arguments are rejected. These checks are guardrails, not a sandbox: a reviewed script can execute arbitrary code. Host permissions remain authoritative. External executables and dependencies require host/environment review.

The runner captures observed exit status, UTC time, environment, elapsed time, source state and bounded, best-effort redacted output. Timeout, excessive output or changed inputs cannot produce PASS. Output is monitored with a 4 MiB threshold; a fast writer can exceed it between polls. POSIX process groups are terminated on timeout; Windows termination covers the direct process only. Detailed output stays in `evidence/`. A concurrent update or partial failure retains evidence and rejects the task update. Retry requires a new run ID; no command is automatically retried.

The existing task runtime records the check. There is no quality-result ledger. A scope digest binds task targets, declared work sources, the selected gate definition and explicit local command-input files. The reviewed whole-configuration digest remains recorded as provenance; unrelated gate-definition changes do not stale this task. It does not establish complete dependency or environment reproducibility. Directory command inputs must be declared task targets so their content is included in the task snapshot; prefer explicit test files for a bounded gate. Dynamic imports and external dependencies require review or CI. `quality evaluate` rechecks evidence and these inputs; changed inputs are STALE, unavailable inputs block readiness.

## CI input

For a CI-owned check, omit `command` and use `quality ingest`. The host must first verify the job and downloaded artifact. Supply `--trust-ci-receipt` and a project-relative JSON receipt with:

```json
{
  "work_id": "FEAT-001",
  "gate_id": "UNIT",
  "check_id": "RUN-001",
  "job_url": "https://ci.example.invalid/jobs/123",
  "source_revision": "ACTUAL_GIT_COMMIT",
  "timestamp": "2026-11-15T00:00:00Z",
  "environment": "ACTUAL_CI_ENVIRONMENT",
  "result": "PASS",
  "exit_code": 0,
  "evidence": "evidence/ci-output.log",
  "sha256": "ACTUAL_ARTIFACT_SHA256",
  "configuration_sha256": "REVIEWED_CONFIGURATION_SHA256"
}
```

These placeholders are not evidence. The immutable HTTPS job reference must omit credentials and query parameters. The commit must match a clean local checkout. Keep the incoming host receipt ignored or outside tracked source as appropriate; task-state commits may be required before ingestion. The runtime checks the work, gate, check, configuration, artifact digest and source revision. It preserves provenance in evidence and records the canonical check. It does not contact CI or authenticate a local JSON file. Modified receipts or artifacts invalidate their check evidence. An unavailable CI trust integration remains a host prerequisite.

## Verification and decisions

When this configuration exists, required task gates must be current PASS before `task verify` can record passed verification. A later gate-input change makes that verification stale during freshness checks; authorized `task refresh` can persist the stale state. Unrelated task gates do not invalidate the selected task. Use `quality evaluate --require-verification` for a separate check of independent verification. This never grants human release approval.

A gate can reference a project-relative `disposition` receipt. It requires `work_id`, `gate_id`, `plan_revision`, `status` (WAIVED or DEFERRED), `authority`, `reason`, `revisit`, and nonempty decision `evidence`. Such records are host/reviewer assertions, not authenticated identities. WAIVED and DEFERRED stay distinct and cannot satisfy required PASS. Existing small fixes without a canonical task plan retain their bounded review/evidence workflow; these task-bound gates do not force a new plan.

## Approvals and evidence-based gates

Use the check outcomes and evidence requirements in [engineering integrity](engineering-integrity.md#states-and-evidence). An LLM assertion or a written test scenario is never test execution. `DEFERRED` and `WAIVED` require explicit authority, rationale, scope and expiry/revisit condition; neither counts as `PASS` by default. Human gate decisions use the approval states defined there; `CONDITIONAL` is valid only when project governance permits it. A step gate needs passed required ACs; milestone gate additionally checks integrated behavior and prerequisite milestone status; release gate checks compatibility, security, docs and provenance. If no authorized approver is identified, leave approval pending.

Skills and Markdown checklists do not enforce host permissions or human decisions. Use the project's CI and review process for required checks and authorized approval. A skill must not infer approval from a document's existence or from its own recommendation. Recheck evidence when relevant sources or code change.

## Definition of Ready / Definition of Done

- **Ready for specification:** explicit work objective or selected existing work, applicable governing requirements identified, necessary sources accessible and open assumptions listed. A milestone or project SRS is not required when not applicable.
- **Ready for implementation:** authorized scope, precise observable requirements/ACs, applicable data/interface and failure/security decisions, dependencies and test strategy resolved. Existing authoritative scoped task/design/regression decisions may satisfy these roles; no extra file is required merely for ceremony.
- **Done for work:** code reviewed, required tests executed and passed, relevant docs updated, traceability reconciled, no unapproved deviations and actual evidence attached.
- **Done for an optional milestone:** allocated work accepted, cross-work integration and applicable prerequisite/regression gates verified, waivers audited and authorized closure recorded.
- **Release ready:** scoped compatibility, security, operational and provenance gates assessed separately from milestone closure. A completed document is not implemented functionality or approval.

For work completion, apply the [acceptance and review controls](engineering-integrity.md#acceptance-and-review-controls): assess specification correctness, engineering correctness and the evidence supporting both.
