# Features and capabilities

**Authority:** Capability catalog. See [product scope](product-scope.md) and [normative requirement IDs](../02-requirements/product-requirements.md).

| Feature | Current implementation | Limit |
|---|---|---|
| 16 focused, manually invoked skills | `skills/devflow-*/SKILL.md`, procedure, checklist, template and explicit-only Claude/Codex policy assets | Host/model adherence is not proven by offline checks |
| Structured skill contracts | 16 `references/contract.json` files, shared schema, required/conditional/optional inputs, stage-owned outputs, suggested next manual skill | Conditional applicability requires project judgment |
| Scope-adaptive software workflows | Feature, milestone, brownfield, bug fix, decision/change, verification | No automatic phase transition |
| Engineering traceability and handoffs | Stable IDs, source refs, stage-owned artifacts, optional inline continuity, evidence state and suggestion-only handoffs | Structural checks cannot prove meaning or authorization |
| Project context and durable knowledge | Per-skill progressive context profiles, expand/stop rules, provenance and local SHA-256 checks, project memory starter | No hosted memory, context compiler or model-level enforcement |
| Install/upgrade/uninstall | Manifest with SHA-256 hashes, dry-run/validate, no-init, safe conflicts | No migration of legacy managed files |
| Host aliases | Codex `.agents/`, Claude `.claude/`, custom relative root | Real host discovery is not independently established |
| Provider integration | Registry and opt-in command utility | No automatic provider install, authentication or sandbox |
| Package and artifact checks | Local-link/skill checks and opt-in generated artifact validator | PASS does not imply tests or approval |
| Reproducible distribution | Stable ZIP metadata and filtered caches | Reproducibility depends on unchanged input files |

**Capability lifecycle:** describe each capability as *implemented in code*, *defined as skill guidance*, or *externally dependent*. Avoid suggesting advisory instructions are enforcement mechanisms.
