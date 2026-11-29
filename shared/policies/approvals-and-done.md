# Approvals, readiness and done

## Approvals and evidence-based gates

Use the check outcomes and evidence requirements in [engineering integrity](engineering-integrity.md#states-and-evidence). An LLM assertion or a written test scenario is never test execution. `DEFERRED` and `WAIVED` require explicit authority, rationale, scope and expiry/revisit condition; neither counts as `PASS` by default. Human gate decisions use the approval states defined there; `CONDITIONAL` is valid only when project governance permits it. A step gate needs passed required ACs; milestone gate additionally checks integrated behavior and prerequisite milestone status; release gate checks compatibility, security, docs and provenance. If no authorized approver is identified, leave approval pending.

Skills and Markdown checklists do not enforce host permissions or human decisions. Use the project's CI and review process for required checks and authorized approval. A skill must not infer approval from a document's existence or from its own recommendation. Recheck evidence when relevant sources or code change.

## Definition of Ready / Definition of Done

- **Ready for specification:** explicit work objective or selected existing work, applicable governing requirements identified, necessary sources accessible and open assumptions listed. A milestone or project SRS is not required when not applicable.
- **Ready for implementation:** authorized scope, precise observable requirements/ACs, applicable data/interface and failure/security decisions, dependencies and test strategy resolved. Existing authoritative scoped task/design/regression decisions may satisfy these roles; no extra file is required merely for ceremony.
- **Done for work:** code reviewed, required tests executed and passed, relevant docs updated, traceability reconciled, no unapproved deviations and actual evidence attached.
- **Done for an optional milestone:** allocated work accepted, cross-work integration and applicable prerequisite/regression gates verified, waivers audited and authorized closure recorded.
- **Release ready:** scoped compatibility, security, operational and provenance gates assessed separately from milestone closure. A completed document is not implemented functionality or approval.

For work completion, apply the [acceptance and review controls](engineering-integrity.md#acceptance-and-review-controls): assess specification correctness, engineering correctness and the evidence supporting both.
