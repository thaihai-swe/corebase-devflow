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

- [ ] Complete all five “Shared completion checks” in `.corebase-devflow/shared/engineering-integrity.md` for this invocation. Retrieve that section; open other policy sections only when needed.

- [ ] YAML verification fields identify independently evaluated revision and immutable report evidence.
- [ ] Report is written before YAML; missing evidence or partial writes cannot produce an unsupported passed state.

- [ ] Specification compliance and engineering quality reviewed separately; actual execution evidence independently checked for both, including revision, test quality and missing checks.
- [ ] Living SRS delta conflicts, stale base and unknown dependency edges are reported to the governing owner, not silently reconciled.
