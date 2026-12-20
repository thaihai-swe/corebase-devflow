---
name: devflow-engineering-investigate
description: Investigate bugs, regressions or incidents with read-only probes. Isolate root cause and blast radius.
---

# devflow-engineering-investigate

- **Owns:** `artifacts/work/{work-id-and-name}/investigation.md` (plus raw logs under `evidence/`) · **Avoid:** Never modify application source code, weaken tests, fabricate a root cause when unreproducible, grant approval, or auto-invoke the next skill.
- **Entry:** For new work only, run `./.corebase-devflow/bin/corebase-devflow workflow init-work --type BUG --slug NAME` (with `--from-incident PATH` if given). For both new and existing work, use the work ID to run `corebase-devflow context assemble --work-id ID --skill devflow-engineering-investigate` (machine contract: `references/contract.json`). Follow `.corebase-devflow/shared/policies/core-protocol.md`.
- **Steps & output:** Follow `references/procedure.md` using `templates/investigation.md`. Validate against `## Acceptance checklist`.
