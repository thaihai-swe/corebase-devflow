# devflow-quality-verify — quality checklist

## Stage-specific acceptance

- [ ] Specification and engineering correctness have separate evidence/results.
- [ ] Every PASS references observed execution or inspectable evidence.
- [ ] Source revision and dirty state are recorded for freshness.
- [ ] Missing/stale/waived checks cannot silently become PASS.
- [ ] Report recommends a decision but never grants approval.
- [ ] Specification findings assess intent against the objective and constraints; engineering findings assess implementation correctness.
- [ ] Evidence supporting both axes is assessed for relevance, freshness, reproducibility and test quality, with gaps recorded.
- [ ] Review considers meaningful regression tests, applicable negative or boundary cases, weakened tests and expectations independently derived from requirements or trusted behavior.

## Shared integrity and review

- [ ] All applicable required and conditional input roles are resolved or recorded as BLOCKED, never fabricated.
- [ ] Output follows this skill's unique template and its contractual destination (or a reconciled project-owned path).
- [ ] Evidence and source freshness are cited; NOT_RUN, UNKNOWN and NOT_APPROVED are not converted into PASS.
- [ ] No unrelated artifacts are created, no approval is inferred, and no next skill is automatically invoked.
- [ ] Handoff identifies current work ID, artifacts, blockers, actual status and prerequisites for the next user invocation.
