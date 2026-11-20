# CoreBase DevFlow — Requirements baseline

**Status:** CURRENT DESIGN BASELINE. These requirements govern the kit, not generated application requirements. Implementation checks are recorded by executable tools and external evidence; test methods referenced by the historical traceability map may be absent from this source package.

| ID | Priority | Requirement | Verification |
|---|---|---|---|
| DF-PROD-01 | MUST | Provide sixteen documented `devflow-*` skills with unique responsibilities and correct referenced files | Package contract check |
| DF-PROD-02 | MUST | Support greenfield, feature-first, milestone-driven and existing-codebase workflows without mandatory waterfall | Workflow review and host pilot |
| DF-PROD-03 | MUST | Specify source-based requirements, observable acceptance criteria and explicit positive/negative test scenarios | Skill review and scenario pilot |
| DF-ART-01 | MUST | Preserve project-owned artifacts; maintain stable identifiers, source references, status and explicit handoff fields | Template and artifact validator checks |
| DF-ART-02 | MUST | Distinguish test plans, executed checks and human approval; never claim a gate passed without supporting evidence | Verification pilot / review |
| DF-ART-03 | SHOULD | Mark affected documents for review when upstream requirements change and record the impact | Change assessment pilot |
| DF-CTX-01 | MUST | Select mandatory sources first and report missing or stale sources; optional sources can be deferred | Skill review and host pilot |
| DF-KNOW-01 | SHOULD | Store durable project knowledge with provenance, review trigger, supersession and data minimization | Knowledge template review |
| DF-INST-01 | MUST | Support install, dry-run, validation, uninstall and no-init; do not replace pre-existing project documents | Installer unit tests |
| DF-INST-02 | MUST | Track package ownership with checksums; refuse to overwrite unowned or modified files | Ownership and conflict tests |
| DF-INST-03 | MUST | Reject unsafe host paths, traversal and symlink escape | Host safety tests |
| DF-VAL-01 | MUST | Check package skill structure, local documentation links and stale runtime references | `tools/check_contracts.py` |
| DF-VAL-02 | SHOULD | Offer standalone opt-in inspection of generated artifact metadata and ID mappings with clear warnings vs failures | `tools/validate_artifacts.py` and tests |
| DF-PORT-01 | MUST | Installer and utilities that do not parse task YAML use the Python 3.9+ standard library; canonical task operations use the pinned, explicitly installed YAML dependency | Static review + runtime CI matrix |
| DF-PORT-02 | SHOULD | Document and smoke-test host discovery with real supported hosts | Manual smoke test evidence |
| DF-SEC-01 | MUST | No hidden network access, unsafe auto-execution, secret storage or implicit approval; provider execution requires user/host permission | Code review and pilot |
| DF-REL-01 | MUST | Distribution excludes OS metadata and historical misrepresentations from current entry points | Packaging test and docs checker |
| DF-CON-01 | MUST | Provide 16 structurally valid individual JSON contracts and an explicitly supported schema subset | Contract checker and negative fixtures |
| DF-CON-02 | MUST | Distinguish required, conditional and optional inputs and document applicability | Required and conditional input fixture tests |
| DF-CON-03 | MUST | Require each primary output to be owned by the selected skill | Ownership mismatch fixture |
| DF-CON-04 | MUST | Require user manual invocation for every skill and forbid implicit chaining | Host policy and skill-text regression tests |
| DF-CON-05 | MUST | Require compact resumption-ready handoffs with explicit statuses | Continuity fixture |
| DF-CTX-02 | MUST | Provide bootstrap/required/on-demand context profiles for all 16 skills | Contract context validator |
| DF-CTX-03 | MUST | Report missing or ambiguous required sources before unsupported completion | Missing-source fixture and procedure review |
| DF-CTX-04 | MUST | Require progressive loading with justified expansion and stop rule | Contract profile checks |
| DF-CTX-05 | MUST | Represent provenance, working-tree uncertainty and source freshness honestly | Digest/working-tree fixtures |
| DF-CTX-06 | MUST | Report contradictory intended and observed behavior without silently deciding authority | Conflict state fixture |
| DF-CTX-07 | MUST | Provide compact continuity without transcript storage or hidden memory database | Continuity shape and privacy fixtures |
| DF-CTX-08 | SHOULD | Treat project knowledge as source-backed, supersedable, and non-authoritative | Knowledge guidance and source-field fixture |

| DF-KNOW-02 | MUST | Maintain a scoped, source-backed standards navigation index without promoting unverified entries into authority | `tools/context_harness_selftest.py` (new harness coverage; legacy tests not present) and offline review |
| DF-CON-06 | MUST | Provide bounded implementation inputs linking TASK/AC IDs, governing design, target code, exclusions and verification commands | `tools/context_harness_selftest.py` (new harness coverage; legacy tests not present) and offline review |
| DF-KNOW-03 | MUST | Distinguish source-backed domain terminology, aliases, bounded contexts, conflicting meanings and supersession | `tools/context_harness_selftest.py` (new harness coverage; legacy tests not present) and offline review |
| DF-CTX-09 | MUST | Preserve completed/pending tasks and source snapshot/recheck uncertainty across manual resumption | `tools/context_harness_selftest.py` (new harness coverage; legacy tests not present) and offline review |
| DF-CTX-10 | SHOULD | Report observed excerpt metrics separately from host-reported model input tokens and prohibit guessed savings | `tools/context_harness_selftest.py` (new harness coverage; legacy tests not present) and offline review |
| DF-CTX-11 | MUST | Evaluate context selection with offline positive and adversarial fixtures while preserving required-source coverage | `tools/context_harness_selftest.py` (new harness coverage; legacy tests not present) and offline review |
| DF-CTX-12 | MUST | Only use technology-specific context and verified exemplar sources applicable to the selected task and proven stack | `tools/context_harness_selftest.py` (new harness coverage; legacy tests not present) and offline review |

| DF-CTX-13 | MUST | Make per-skill source-role context plans explicit, with source selection rationale and a blocker for omitted required inputs | `ContextHarnessTests.test_context_plan_required_roles` and `test_missing_mandatory_input_blocks` |
| DF-CTX-14 | SHOULD | Prefer verified symbol-level source inspection with bounded AST/text fallback; avoid claiming text matches prove semantic references | `ContextHarnessTests.test_scoped_python_symbol` and `test_scoped_text_fallback_not_semantic` |
| DF-CTX-15 | MUST | Verify declared source roles, inclusion/exclusion rationale, digest freshness and blocked context before claiming completion | `ContextHarnessTests.test_assurance_stale_digest_fails` and `test_assurance_reject_unverified_ready` |
| DF-CTX-16 | MUST | Support read-only resumption against source snapshots without invoking another skill or treating unknown Git state as clean | `ContextHarnessTests.test_resume_changed_digest_detected` |
| DF-ART-04 | SHOULD | Record specification deltas and affected/unknown dependency edges in existing artifacts without a shadow change store | `ContextHarnessTests.test_change_assessment_requires_review` |
| DF-VAL-03 | MUST | Assess specification correctness and engineering correctness separately, requiring evidence for either PASS claim | `ContextHarnessTests.test_verification_two_axes_evidence` |
| DF-CTX-17 | SHOULD | Benchmark three comparable context-selection strategies with mandatory coverage, precision and token provenance distinguished from byte proxies | `ContextHarnessTests.test_context_benchmark_three_strategies` and `test_token_origin_not_accepted_without_provenance` |

## Boundary conditions
- Skill behavior is normative guidance; CI and human review are the enforcement boundary.
- The validator checks *structure* and declared references, not truth, performance, code security, or actual approval.
- Historical Python runtime designs are out of scope.
- Existing project-specific requirements and IDs remain the authority inside an adopter project.

## Verification status
No external host compatibility, production effectiveness, or unattended security certification is claimed. Running local package tests alone does not satisfy manual pilot requirements.
