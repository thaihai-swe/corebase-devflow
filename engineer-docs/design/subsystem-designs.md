# Subsystem and contract design — Current

## Skill subsystem
Each skill has `SKILL.md`, `references/procedure.md`, `references/quality-checklist.md`, and one `templates/*.md`. Unique skill responsibility and explicit downstream handoff prevent duplicated authoritative records. All skills follow [handoff contract](../../shared/workflow-and-handoffs.md), [context selection](../../shared/context-selection.md), and [evidence rules](../../shared/approval-and-gates.md).

## Installation subsystem
`install_skills.py` resolves canonical targets, guards traversal/symlinks, calculates desired managed-file SHA-256, rejects unowned/modified paths, writes atomically and generates an ownership manifest. It creates missing project scaffolds but never owns them. It is not a general repository migration utility.

## Artifact subsystem
Canonical work folders: `artifacts/{work-id}/` for specification, design, test plan, task plan, implementation record and verification report; use `evidence/` for actual logs or stable immutable CI references. Use explicit `work_id`, `source_refs`, `depends_on`, `status`, and `last_reviewed` where practical. See [artifact contracts](../../shared/artifact-contracts.md).

## Validation subsystem
`check_contracts.py` scans active package files and rejects broken local references and references to removed runtime commands. `validate_artifacts.py` offers opt-in structural validation of generated artifact files. Exit status and findings must differentiate errors from warnings; successful structural validation does not imply code correctness, passing tests or approval.

## Knowledge subsystem
Keep only durable factual notes under project `docs/00-project/memory/`, with source, review trigger and supersession lineage. Do not copy conversation caches or secrets. See [knowledge rules](../../shared/knowledge-and-freshness.md).

## Quality subsystem
Host-run checks and CI generate observable logs. `quality-verify` evaluates evidence and recommends a gate outcome, which a separately authorized reviewer must decide. Record revision, environment, command, exit code and evidence reference. Never silently treat stale evidence as PASS.
