# Feature-first development

**Trigger:** bounded change request with a known owner and sources. Roadmaps are optional.

`devflow-engineering-specify` → `devflow-engineering-design` → `devflow-engineering-tests` → `devflow-development-tasks` → `devflow-development-implement` → `devflow-quality-verify`.

**Entry:** Inspect the request, existing requirements, relevant interfaces and code, acceptance scope and source revisions. For implementation, assemble only verified applicable conventions, bounded vocabulary, relevant code exemplars, prohibited changes and exact permitted checks from current project sources. Existing approved design/scenarios can be reused if current; record why. **Handoffs:** pass work ID, AC/TEST/TASK links, source paths, blockers and next skill. **Exit:** implementation evidence reviewed against every applicable AC. Verification skill recommends disposition; an authorized reviewer/CI supplies actual approval.

**Failure:** unmet prerequisites → BLOCKED; failed test → targeted rework from affected stage; changed upstream source → impacted artifacts/evidence STALE. No generated report may claim successful execution without output.

