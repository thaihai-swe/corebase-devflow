---
name: devflow-engineering-investigate
description: Reproduce unknown bugs, regressions, or incidents, test ranked hypotheses with read-only diagnostic probes, and isolate root cause and blast radius into investigation.md without modifying application code.
---

# devflow-engineering-investigate

- **Owns:** `artifacts/work/{work-id-and-name}/investigation.md` (plus raw logs under `evidence/`) · **Avoid:** Never modify application source code, weaken tests, fabricate a root cause when unreproducible, grant approval, or auto-invoke the next skill.
- **Entry:** Run `./.corebase-devflow/bin/corebase-devflow workflow init-work --type BUG --slug NAME` (with `--from-incident PATH` if given) or `context assemble --work-id ID --skill devflow-engineering-investigate --format slim` (machine contract: `references/contract.json`). Follow `.corebase-devflow/shared/policies/core-protocol.md`.
- **Steps & output:** Follow `references/procedure.md` using `templates/investigation.md`. Validate against `## Acceptance checklist`.
- **Manual next:** devflow-engineering-specify, devflow-engineering-tests.
