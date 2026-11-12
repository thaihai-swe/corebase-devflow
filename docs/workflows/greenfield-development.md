# Greenfield development

**Use when:** starting a new product without an authoritative project foundation.

1. `devflow-product-init`: inspect the empty/existing repo, create missing foundation documents, record assumptions.
2. `devflow-product-discover`: clarify users, problem, constraints, external dependencies, and open decisions.
3. `devflow-product-define`: draft requirements with stable IDs and acceptance criteria.
4. `devflow-architecture-design`: specify boundaries, component decisions and deferred choices.
5. Optionally invoke `devflow-planning-roadmap` or `devflow-planning-milestone` to coordinate independent work paths. Neither is required for standalone work.
6. For each ready slice, use the feature-level [six-stage cycle](feature-development.md).

Every skill requires a separate explicit manual invocation. Use the shortest safe risk-based flow; a bounded standalone request does not require a full product SRS or this entire sequence.

**Block when:** product scope or authority is unknown; do not invent architecture or claim roadmap approval. **Output:** project-owned documents, not installed kit documentation. Existing records are preserved rather than regenerated.
