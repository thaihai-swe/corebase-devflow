# devflow-engineering-specify — quality checklist

## Stage-specific acceptance

- [ ] An existing canonical `milestones/{milestone-id-and-name}/features/{feature-id-and-name}/feature.md` was resolved.
- [ ] Feature identity, milestone ID, planning allocation, scope and dependency fields were preserved (or upstream reconciliation explicitly authorized).
- [ ] Observable scenarios, negative/edge cases, contract invariants and measurable AC IDs added to `## Behavioral specification`.
- [ ] Requirement/AC traceability is explicit and does not duplicate SRS authority.
- [ ] Non-feature deliverable behavioral exceptions are explained; missing content is not silently considered complete.
- [ ] No second `feature-specification.md` or parallel artifacts directory created.
- [ ] Risks, provenance, spec status and actual evidence state are accurate; no inferred approval.
- [ ] Only downstream **manual** skill invocation suggested.
