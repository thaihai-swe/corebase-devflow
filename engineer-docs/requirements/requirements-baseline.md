# CoreBase DevFlow — Requirements baseline

**Status:** CURRENT DESIGN BASELINE. These requirements govern the kit, not generated application requirements. Evidence of implementation is separately recorded in tests/reports.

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
| DF-PORT-01 | MUST | Installer and checks operate on Python 3.9+ using only the standard library | Static review + runtime CI matrix |
| DF-PORT-02 | SHOULD | Document and smoke-test host discovery with real supported hosts | Manual smoke test evidence |
| DF-SEC-01 | MUST | No hidden network access, unsafe auto-execution, secret storage or implicit approval; provider execution requires user/host permission | Code review and pilot |
| DF-REL-01 | MUST | Distribution excludes OS metadata and historical misrepresentations from current entry points | Packaging test and docs checker |

## Boundary conditions
- Skill behavior is normative guidance; CI and human review are the enforcement boundary.
- The validator checks *structure* and declared references, not truth, performance, code security, or actual approval.
- Historical Python runtime designs are out of scope.
- Existing project-specific requirements and IDs remain the authority inside an adopter project.

## Verification status
No external host compatibility, production effectiveness, or unattended security certification is claimed. Running local package tests alone does not satisfy manual pilot requirements.
