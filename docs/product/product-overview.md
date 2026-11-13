# CoreBase DevFlow — Product purpose and positioning

**Status:** CURRENT — skills-first edition. **Owner:** kit maintainers.

## Purpose
CoreBase DevFlow is a repository-native AI software-engineering skills kit. It helps coding hosts and human developers turn requests into source-grounded requirements, architecture, scoped engineering tasks, implementation work and evidence-based verification. It reduces premature implementation, context drift, undocumented decisions, disconnected tests, and false completion claims.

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
6. **Minimal runtime:** no independent AI execution loop, task scheduler, state machine, context compiler, automatic approval gate, hosted service or built-in subagent system.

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

