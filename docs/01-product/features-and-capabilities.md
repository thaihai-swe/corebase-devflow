# Features and capabilities

**Authority:** Capability catalog. See [product scope](product-scope.md) and [normative requirement IDs](../02-requirements/product-requirements.md).

| Feature | Current implementation | Limit |
|---|---|---|
| 16 focused skills | `skills/devflow-*/SKILL.md`, procedure, checklist, template | Instructions are not autonomously enforced |
| Scope-adaptive software workflows | Feature, milestone, brownfield, bug fix, decision/change, verification | No automatic phase transition |
| Engineering traceability | Stable IDs, source refs, status, artifacts/evidence guidance | Validation is structural, not semantic |
| Project context and durable knowledge | Source-selection and provenance guidance, project memory starter | No hosted memory or context compiler |
| Install/upgrade/uninstall | Manifest with SHA-256 hashes, dry-run/validate, no-init, safe conflicts | No migration of legacy managed files |
| Host aliases | Codex `.agents/`, Claude `.claude/`, custom relative root | Real host discovery is not independently established |
| Provider integration | Registry and opt-in command utility | No automatic provider install, authentication or sandbox |
| Package and artifact checks | Local-link/skill checks and opt-in generated artifact validator | PASS does not imply tests or approval |
| Reproducible distribution | Stable ZIP metadata and filtered caches | Reproducibility depends on unchanged input files |

**Capability lifecycle:** describe each capability as *implemented in code*, *defined as skill guidance*, or *externally dependent*. Avoid suggesting advisory instructions are enforcement mechanisms.
