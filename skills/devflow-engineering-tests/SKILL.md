---
name: devflow-engineering-tests
description: On explicit request, plan repeatable tests and test data.
---

Map acceptance criteria to test cases in `artifacts/work/{work-id-and-name}/test-specification.md`.

**Requires:** Acceptance criteria, applicable design and existing test conventions.

1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. Run `corebase-devflow context assemble --work-id ID --skill devflow-engineering-tests`.
3. Follow `references/procedure.md`. Use `templates/test-specification.md` for fixtures, steps and expected results.

**Limits:** Plan only. Do not claim execution or mark a planned case as passing.

**Example:** “Plan tests for a 10 MB upload limit.” Specify fixtures below, at and above the exact byte threshold.

**Recovery:** If the threshold is ambiguous, ask the owner to validate the units and whether the limit is inclusive. Block affected cases.
