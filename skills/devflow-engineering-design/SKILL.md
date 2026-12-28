---
name: devflow-engineering-design
description: Use when explicitly asked to design how to implement a work item.
metadata:
  author: CoreBase DevFlow maintainers
  tags: [design, interfaces]
---

# devflow-engineering-design

## Purpose
Record implementation decisions in `artifacts/work/{work-id-and-name}/technical-design.md`.

## Prerequisites
Accepted work requirements, acceptance criteria and applicable architecture constraints.

## Instructions
1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. Run `corebase-devflow context assemble --work-id ID --skill devflow-engineering-design`.
3. Follow `references/procedure.md`. Design template: `templates/technical-design.md`.

## Limitations
Do not edit code, replace system architecture or silently resolve ambiguity.

## Examples
“Design retry handling.” Map duplicate requests to state transitions and error responses.

## Troubleshooting
If signatures conflict, validate the installed API and flag incompatible callers.
