# CoreBase DevFlow — Product purpose and positioning

**Status:** CURRENT — skills-first edition. **Owner:** kit maintainers.

## Purpose
CoreBase DevFlow combines a repository-native AI Software Engineering Harness, Project Documentation and Template Kit, and Context Engineering Harness. It helps coding hosts and human developers maintain project knowledge and turn requests into source-grounded requirements, architecture, scoped tasks, implementation work and evidence-based verification. Eleven reusable documentation starters provide a foundation without inventing project facts; selective retrieval keeps comprehensive documentation compatible with bounded task context.

## Intended users
- Engineers using Codex, Claude Code or a compatible coding host with file access.
- Technical leads and reviewers requiring traceable, reviewable artifacts.
- Teams building greenfield products, modifying existing applications, or delivering milestone-driven plans.

## Product principles
1. **Host owns execution:** DevFlow supplies skill instructions, procedures, checklists, templates and optional local utilities; the host supplies the AI model, context, edit tools, shell, permission prompts and available integrations.
2. **Repository is authoritative:** project-owned `docs/`, `artifacts/`, application code, tests and external CI form the durable record. No shadow task database.
3. **Explicit ownership:** one canonical owner per artifact; preserve existing project names and IDs; do not overwrite user-owned project files on installation.
4. **Evidence before status:** planned tests are not run tests; reports must show PASS/FAIL/BLOCKED/NOT_RUN and evidence; only authorized reviewers can approve.
5. **Progressive context:** select the smallest required source set, track freshness and unresolved dependencies, never silently omit mandatory sources.
6. **Minimal runtime:** deterministic canonical task lifecycle, bounded context retrieval, read-only impact analysis and optional evidence-backed checks. There is no independent AI execution loop, autonomous scheduler, automatic approval, hosted service or built-in subagent system.

## Supported features
- 16 focused skills spanning product, architecture, planning, engineering, development, verification, release assessment and knowledge management.
- Artifact-first standalone work and brownfield modifications, with optional milestone coordination and independent release assessment.
- Risk-based reference flow: specify → design → test scenarios → tasks → implement → verify. Use the shortest safe route; every skill needs a separate explicit manual invocation.
- Project-owned Markdown artifacts with stable IDs, documented source links, handoffs and evidence conventions.
- SHA-256 tracked host skill installation, dry-run, validation, conflict-safe upgrade/uninstall and project-foundation scaffold.
- Optional provider registry, contract link checks and opt-in artifact metadata/traceability validation.

## Non-features / exclusions
No agent orchestration, real-time workflow tracking, reliable automatic document invalidation, tool sandboxing, enforcement of reviewer authority, code execution service, production deployment, or guaranteed host compatibility. Tooling and skill instructions do not prove engineering correctness. A reviewer or CI must evaluate the actual result.

## Success criteria to evaluate in pilot projects
- Clear artifact source and owner references; no invented approvals.
- Every applicable acceptance criterion links to a reproducible test scenario and verification record.
- Upstream changes produce explicit impact assessments and stale-evidence flags.
- Skills load in supported hosts and do not overwrite project-owned files.
- Reviewed implementation and test evidence can be independently reproduced.

See [current requirements](../requirements/product-requirements.md), [architecture](../architecture/architecture-overview.md), and [validation strategy](../design/validation-design.md).

