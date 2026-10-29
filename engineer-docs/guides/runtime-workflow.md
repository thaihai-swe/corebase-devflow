> **Reference status:** This document preserves the previous design and workflow detail. The old context compiler and engineering harness are removed. Commands and machine-enforcement descriptions for those components are not current instructions. Provider catalogs and engineering methods remain part of the workflow. See [current documentation status](../README.md).

# Strict delivery and context workflow

New tasks use strict acceptance. Records created before this policy keep legacy behavior. All six delivery stages are required for new tasks. Requirement coverage remains advisory.

## Register work and check inputs

Run commands in the target project. The files in this example must already exist. Replace the example command and input patterns with the project's actual check.

```bash
python3 -m specharness task --id FEAT-001 --scope feature --check unit
python3 -m specharness source --path docs/request.md --trust authoritative_project --required-for FEAT-001
python3 -m specharness confirm-check --name unit --actor alice --input 'src/**/*.py' --input 'tests/**/*.py' --input pyproject.toml -- python3 -m unittest discover -s tests
```

Each input pattern must match files. Changes outside these inputs do not invalidate the check. Include every relevant implementation, test, and configuration input. Use repeatable `--exclude-input` patterns for generated files.

For a task-declared provider action, configure its inputs before execution:

```bash
python3 -m specharness provider-inputs --id FEAT-001 --provider open-code-review --action run --input 'src/**/*.py' --input 'tests/**/*.py'
```

The task must have declared that provider action with `task --provider-check open-code-review:run` when it was created. Provider mode alone does not make the provider an acceptance requirement.

## Execute and review each stage

Start one delivery invocation at a time. Use the returned invocation ID when finishing. The runtime does not execute the skill procedure or write its engineering document.

```bash
python3 -m specharness skill-begin --id FEAT-001 --skill devflow-engineering-specify --conversation chat-001
```

Read the returned context. If it includes a pack ID, acknowledge that exact pack after receiving its contents:

```bash
python3 -m specharness context-ack --task FEAT-001 --conversation chat-001 --pack PACK-returned-id
```

Write the specification, then register the file and finish the invocation. IDs below are examples; use the actual returned invocation ID.

```bash
python3 -m specharness artifact-register --id SPEC-001 --kind feature_specification --work-item FEAT-001 --status DRAFT
python3 -m specharness skill-finish --invocation INV-00001 --status READY --artifact SPEC-001 --handoff devflow-engineering-design
python3 -m specharness approve --id FEAT-001 --stage spec --artifact SPEC-001 --actor alice --role reviewer --rationale 'Reviewed the current behavior and criteria'
python3 -m specharness transition --id FEAT-001 --to SPEC_APPROVED --actor alice --rationale 'Specification review recorded'
```

`--path` can register an existing project path. New feature paths use the work-item ID, not the artifact ID. After editing an already registered draft outside an invocation, use `artifact-status --status DRAFT` to refresh its digest before review.

Repeat the process for the remaining stages:

| Skill | Output type | Review or next operation |
|---|---|---|
| devflow-engineering-design | technical_design | Design review with `--artifact`, then transition to DESIGN_APPROVED |
| devflow-engineering-tests | test_specification | Exit READY to TEST_PLANNED |
| devflow-development-tasks | implementation_tasks | Exit READY to TASKS_READY |
| devflow-development-implement | implementation_record | Execute declared checks; exit READY to VERIFYING |
| devflow-quality-verify | verification_report | Exit READY; evaluate gate separately |

Specification and design approval records cover current sources and named artifacts. A changed document needs review again. Local actor strings do not authenticate a reviewer.

Record actual checks during implementation:

```bash
python3 -m specharness run-check --id FEAT-001 --check unit -- python3 -m unittest discover -s tests
python3 -m specharness coverage --id FEAT-001 --format markdown
python3 -m specharness gate --id FEAT-001
python3 -m specharness accept --id FEAT-001
```

Run checks before starting the verification invocation. Its evidence summary identifies the records under review. New check results during or after verification require a new verification invocation.

Only a passing gate permits acceptance. All six stages and current reviews remain required. A report or a passing subprocess alone cannot accept a strict task.

If work needs correction after a completed stage, use `transition --to BLOCKED`, then `transition --to SPECIFYING` and repeat the affected delivery sequence. Existing workflow transitions remain conservative. Do not edit operational state to skip stages.

## Inspect context selection

Register required project files with `source`. The compiler selects whole files; it does not provide project-configured section selection or automatic search roots. Read other relevant files with host tools. Required content that cannot fit the total or channel budget returns `CONTEXT_INCOMPLETE`.

```bash
python3 -m specharness context-explain --task FEAT-001 --skill devflow-development-implement --budget 20000 --budget-unit bytes
python3 -m specharness compile --task FEAT-001 --skill devflow-development-implement --budget 20000 --conversation chat-001
```

Use a new conversation ID in a new chat. Use `--reset-context` after compaction or context loss. Without a conversation ID, compilation returns full selected content. Acknowledged section fingerprints can be reused across skills in the same conversation and work item. Inspect `source_manifest` for the complete selection and `sources` for the content delivered in this response. Selection usage and delivery usage are separate metrics.

```bash
python3 -m specharness session-checkpoint --task FEAT-001 --conversation chat-001 --objective 'Add parser' --progress 'Parser implemented' --blocker 'Regression check pending' --next-action 'Run declared checks'
python3 -m specharness session-status --task FEAT-001 --conversation chat-001
```

## Record knowledge and advisory coverage

```bash
python3 -m specharness remember --key parser-rule --source docs/architecture.md --finding 'Reuse the parser interface' --actor alice --tag architecture --work-item FEAT-001
python3 -m specharness trace-register --id FR-001 --kind requirement --work-item FEAT-001 --source artifacts/FEAT-001/feature-specification.md --anchor 'Functional requirements (FR IDs; inputs, outputs, validation)'
```

Trace kinds are `requirement`, `acceptance_criterion`, `implementation_task`, and `test_case`. Each source anchor must name a real Markdown heading. A test case can name a declared check with `--check unit` or `--check provider:PROVIDER:ACTION`.

Use `link` from upstream to downstream. Link requirements to criteria with `derives_from`, criteria to tasks with `implements`, and criteria to test cases with `verifies`. Multiple links are allowed. Register the same ID again to refresh a reviewed source digest. Its kind, work item, source path, and anchor cannot be reassigned.

Coverage reports describe registered records only. They cannot establish that every requirement in arbitrary prose was registered. Gaps and stale definitions remain advisory.
