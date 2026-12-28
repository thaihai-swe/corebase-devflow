---
name: devflow-engineering-tests
description: Use when explicitly asked to plan repeatable tests and test data.
metadata:
  author: CoreBase DevFlow maintainers
  tags: [testing, acceptance]
---

# devflow-engineering-tests

## Purpose
Map acceptance criteria to test cases in `artifacts/work/{work-id-and-name}/test-specification.md`.

## Prerequisites
Acceptance criteria, applicable design and existing test conventions.

## Instructions
1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. Run `corebase-devflow context assemble --work-id ID --skill devflow-engineering-tests`.
3. Follow `references/procedure.md`. Use `templates/test-specification.md` as the template for fixtures, steps and expected results.

## Limitations
Plan only. Do not claim execution or mark a planned case as passing.

## Examples
“Plan tests for a 10 MB upload limit.” Specify fixtures below, at and above the exact byte threshold.

## Troubleshooting
If the threshold is ambiguous, ask the owner to validate the units and whether the limit is inclusive. Block affected cases.
