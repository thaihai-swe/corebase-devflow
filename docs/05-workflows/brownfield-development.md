# Brownfield development

**Trigger:** change to an existing codebase, public contract, integration or behavior.

1. Inspect project source, tests, historical design, Git change scope and known behavior with `devflow-product-discover` or `devflow-system-knowledge`.
2. Locate technology evidence and match project engineering standards by affected path and glossary by domain; do not import irrelevant rules. Compare requested change with current interfaces and regression constraints. Explicitly record what must remain unchanged.
3. Choose [feature](feature-development.md), [bug fix](bug-fix.md), or [architecture change](architecture-change.md) route according to the actual impact.
4. Perform focused tests plus required integration/security regression, document source revisions and executed results.
5. Keep existing project docs canonical; only modify the impacted artifacts. Preserve backward compatibility unless an authorized change says otherwise.

**Stop:** missing baseline code or contradictory authority → report blocker; a successful new feature test alone does not establish absence of regressions.
