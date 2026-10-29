# Traceability and change impact

Maintain explicit relationships: goal -> PRD/SRS requirement -> milestone requirement -> step -> feature requirement -> acceptance criterion -> technical design -> engineering task -> test case -> observed evidence -> step/milestone gate. A graph may contain many-to-many relations and cross-cutting NFRs. For each selected scope identify: orphan requirements, requirements without acceptance criteria, accepted requirements lacking test evidence, tasks without requirement references, and stale downstream artifacts. Changes to source requirements must trigger *review required* status on affected design, tasks, tests and prior gate evidence until revalidated. No silent auto-approval. If documents are unavailable, report unknown coverage rather than claiming completeness.

For canonical cross-skill ID, evidence, change-impact and resume rules, see [engineering integrity](engineering-integrity.md).
