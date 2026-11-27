# Acceptance criteria and verification map

**Authority:** [43 active requirement IDs](product-requirements.md). Use [machine-readable ownership mappings](requirements-traceability.json) for the current offline coverage map. Each row describes a concrete check or an explicitly unavailable type of evidence.

| IDs | Positive case | Negative or boundary case | Evidence source |
|---|---|---|---|
| DF-PROD-01 | All sixteen skill packages and links parse | Missing skill, wrong name, missing template/section fails | `python3 -m devflow_runtime.validators.contracts` |
| DF-PROD-02..03 | Documented entry paths and scenario planning | Unscoped request cannot silently become accepted code | Skill review; actual agent outcomes not inferred |
| DF-ART-01 | AC references match test scenarios and owned work ID | Orphan AC, malformed work ID, missing stage detected | `runtime/devflow_runtime/validators/artifacts.py`, `tests/test_context_and_slim.py` |
| DF-ART-02..03 | Report separates plan/result/approval; impact recorded | PASS without evidence, superseded source remains stale | Validator fixtures; human evidence review |
| DF-KNOW-02..03 | Scoped standards and vocabulary indexes link to existing canonical sources and review state | Missing sources, conflicting verified terms and superseded terminology flagged | Current traceability map; partial proxy or NOT_RUN |
| DF-CON-06, DF-CTX-12 | Bounded task context contains TASK/AC, design, relevant code references and verified stack evidence | Unsafe example, mismatched technology, missing design, unsupported PASS rejected | Current traceability map; partial proxy or NOT_RUN |
| DF-CTX-09..11 | Recheck-aware resumption and origin-labeled excerpt metrics, source selection fixture | Dirty/unknown freshness, fabricated tokens, missing required source and unrelated excerpts rejected | Current traceability map; partial proxy or NOT_RUN, controlled benchmark |
| DF-CTX-01, DF-KNOW-01 | Sources and durable finding provenance recorded | Missing/stale source declared, not invented | Skill and template checks; real use unverified |
| DF-INST-01..03 | Fresh install, repeat, validate, uninstall preserve project files | Conflict, unsafe path, malformed manifest block | Installer regression tests |
| DF-VAL-01..02 | Link and artifact structural validators report correctly | Broken link, missing outputs, unknown IDs rejected | Maintainer regression suite |
| DF-PORT-01..02 | Named host paths, stdlib utilities and the explicitly prepared YAML runtime load on Python 3.9+ | Unsupported environment or missing dependency is reported, not assumed | Local path and installed-runtime tests; host discovery not assessed |
| DF-SEC-01 | No implicit external execution in install path | Unapproved provider run and unsafe paths rejected | Installer/provider tests and code review |
| DF-REL-01 | Deterministic clean ZIP generated | Cache/OS metadata excluded; input mutation affects checksum | Packaging tests |
| AC-CON-01 (`DF-CON-01`) | 16 `contract.json` files conform to supported schema subset | Malformed, duplicate or mismatched contracts fail | Contract checker and negative fixtures |
| AC-CON-02 (`DF-CON-02`) | Required/conditional/optional inputs differentiated and applicability documented | Invalid necessity and unjustified applicability fail or block | Contract and input-resolution fixtures |
| AC-CON-03 (`DF-CON-03`) | Output owner equals selected skill; next suggestions are known | Foreign owner or unknown suggested next skill rejected | Contract negative fixtures |
| AC-CON-04 (`DF-CON-04`) | Claude/Codex metadata explicitly disallow implicit invocation | Chaining exception or missing metadata rejected | Host policy and skill-text regression tests |
| AC-CTX-01 (`DF-CTX-02`, `DF-CTX-04`) | 16 profiles define bootstrap/required/on-demand and expand/stop behavior | Missing mandatory profile fields rejected | Context contract fixtures |
| AC-CTX-02 (`DF-CTX-03`, `DF-CTX-06`) | Missing/contradictory/stale sources produce non-success states | Unknown sources cannot justify DONE_WITH_EVIDENCE | Input-resolution and conflict fixtures |
| AC-CTX-03 (`DF-CTX-05`, `DF-CTX-07`) | Optional inline continuity parses and verifies declared local digests | Malformed JSON or SHA-256 mismatch fails | Artifact validator and negative fixtures |
| AC-CTX-04 (`DF-CON-05`, `DF-CTX-07`) | Handoff records work, producer, artifact, sources, statuses, blockers and next manual suggestion | Missing required fields rejected; next skill never auto-invoked | Continuity fixtures |
| AC-CTX-05 (`DF-CTX-08`) | Project memory cites sources and supersession; has no independent authorization | Unsourced or overriding memory reported | Knowledge procedure and source-field review |
| AC-PORT-01 (`DF-PORT-01`, `DF-INST-01`) | Existing install/validate/uninstall and original suite remain functional | Regression or unsupported interpreter fails relevant gate | Installer and package tests |

**Evidence rule:** a structural pass is not a semantic acceptance or an authorized review. Record test name, environment, revision, expected result, actual result, and remaining gap. `NOT_RUN` is correct when execution was not observed.

| DF-CTX-13..16 | Every required source role accounted for; invalid/stale source selections blocked; AST/text fallback clearly labeled; resumption is read-only | Missing mandatory role, changed SHA-256, scope escape, ambiguous condition and dirty/unknown Git state never silently PASS | Current traceability map; scoped offline coverage, full behavior not established |
| DF-ART-04, DF-VAL-03 | Spec deltas track affected edges; specification and engineering review statuses are separate | Unknown edges and PASS without evidence fail | Current traceability map; scoped offline coverage, full behavior not established |

The current roadmap adds explicit route escalation, declared living SRS delta validation, bounded assembly with digest checks, and convergence fixtures in `tests/test_workflow_and_check.py`. This supplements existing requirements and does not replace the independent review/evidence requirements.
