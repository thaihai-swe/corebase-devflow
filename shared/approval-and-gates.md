# Approvals and evidence-based gates

Use `PASS`, `FAIL`, `BLOCKED`, `NOT_RUN`, `DEFERRED`, `WAIVED` per check. PASS requires observable evidence (e.g., command, environment, exit code, test report, commit/artifact reference); an LLM assertion or a written test scenario is never test execution. DEFERRED and WAIVED require explicit authority, rationale, scope and expiry/revisit condition; neither counts as PASS by default. Gate decisions: `APPROVED`, `REJECTED`, `BLOCKED`, `CONDITIONAL` (only if explicitly allowed by project governance). A step gate needs passed required ACs; milestone gate additionally checks integrated behavior and prerequisite milestone status; release gate checks compatibility, security, docs and provenance. If no authorized approver is identified, leave approval pending.

These rules guide reports and reviews; the skills do not enforce gates. Use the project's CI and review process for required checks and authorized approval. A skill must not infer approval from a document's existence or from its own recommendation. Recheck evidence when relevant sources or code change.

For canonical cross-skill ID, evidence, change-impact and resume rules, see [engineering integrity](engineering-integrity.md).
