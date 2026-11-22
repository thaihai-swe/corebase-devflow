# Features and capabilities

**Authority:** Capability catalog. See [product scope](product-scope.md) and [normative requirement IDs](../requirements/product-requirements.md).

| Feature | Current implementation | Limit |
|---|---|---|
| 16 focused, manually invoked skills | `skills/devflow-*/SKILL.md`, procedure, checklist, template and explicit-only Claude/Codex policy assets | Host/model adherence is not proven by offline checks |
| Structured skill contracts | 16 `references/contract.json` files, shared schema, required/conditional/optional inputs, stage-owned outputs, suggested next manual skill | Conditional applicability requires project judgment |
| Scope-adaptive software workflows | Feature, milestone, brownfield, bug fix, decision/change, verification | No automatic phase transition |
| Engineering traceability and handoffs | Stable IDs, source refs, stage-owned artifacts, optional inline continuity, evidence state and suggestion-only handoffs | Structural checks cannot prove meaning or authorization |
| Project context and durable knowledge | Progressive context profiles, source-backed standards and domain indexes, scoped code exemplars, source provenance and compact resumption | Context correctness remains subject to source review; no hosted memory or model-level enforcement |
| Context efficiency | Opt-in excerpt measurement, duplicate detection and controlled offline benchmarks | Bytes/chars are not model tokens; effectiveness requires independent evaluation |
| Install/upgrade/uninstall | Manifest with SHA-256 hashes, dry-run/validate, no-init, safe conflicts | No migration of legacy managed files |
| Host aliases | Codex `.agents/`, Claude `.claude/`, custom relative root | Real host discovery is not independently established |
| Provider integration | Registry and opt-in command utility | No automatic provider install, authentication or sandbox |
| Package and artifact checks | Local-link/skill checks and opt-in generated artifact validator | PASS does not imply tests or approval |
| Reproducible distribution | Stable ZIP metadata and filtered caches | Reproducibility depends on unchanged input files |

**Capability lifecycle:** describe each capability as *implemented in code*, *defined as skill guidance*, or *externally dependent*. Avoid suggesting advisory instructions are enforcement mechanisms.


Read-only change intelligence traverses declared work relationships and proposes revalidation; unknown and undeclared dependencies remain review items. Optional project quality gates bind observed execution or host-verified CI evidence to task scope, constrain verification PASS, and preserve independent engineering and human decisions. See [impact rules](../../shared/change-impact-rules.md) and [gate behavior](../../shared/quality-gates.md).

## Roadmap enhancements in the current package

Adaptive manual route guidance, digest-bound living specification previews, automatic-receipt-aware bounded context assembly, combined convergence diagnostics, evidence-oriented release review and a maintainer CI recipe support the existing engineering, context, knowledge and assurance capabilities. These are local tools and instructions rather than an autonomous orchestration system. Provider token/cache metrics and competitive effectiveness remain unmeasured until host pilots are conducted.
