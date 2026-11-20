# Approvals and evidence-based gates

Use the check outcomes and evidence requirements in [engineering integrity](engineering-integrity.md#states-and-evidence). An LLM assertion or a written test scenario is never test execution. DEFERRED and WAIVED require explicit authority, rationale, scope and expiry/revisit condition; neither counts as PASS by default. Human gate decisions use the approval states defined there; CONDITIONAL is valid only when project governance permits it. A step gate needs passed required ACs; milestone gate additionally checks integrated behavior and prerequisite milestone status; release gate checks compatibility, security, docs and provenance. If no authorized approver is identified, leave approval pending.

The optional [project gate runtime](quality-gates.md) evaluates observed checks and constrains canonical task verification. Skills and Markdown checklists do not enforce host permissions or human decisions. Use the project's CI and review process for required checks and authorized approval. A skill must not infer approval from a document's existence or from its own recommendation. Recheck evidence when relevant sources or code change.

For canonical cross-skill ID, evidence, change-impact and resume rules, see [engineering integrity](engineering-integrity.md).
