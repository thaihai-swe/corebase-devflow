# Skill-to-document reading matrix

Use **one row for the explicitly selected skill**. These are candidate sources, not a reading list or authorization. The skill contract controls required and applicable roles. Paths below are relative to `docs/` unless marked as work, code or evidence. Respect established equivalents and approved native specifications.

| Skill | Start with the relevant section | Expand only for an unresolved dependency |
| --- | --- | --- |
| `devflow-product-discover` | `project/project-profile.md`, `project/repository-map.md` | Observed entry points, manifests, existing discovery findings |
| `devflow-product-define` | `product/product-definition.md`, `requirements/index.md` | Business rules, journeys in the product definition, domain terms, capability IDs |
| `devflow-planning-roadmap` | Product goals, `delivery/roadmap.md` | Capability dependencies and delivery constraints |
| `devflow-planning-milestone` | Selected roadmap scope and existing milestone plan | Referenced work IDs, dependencies and applicable requirements |
| `devflow-architecture-design` | `requirements/index.md`, `architecture/overview.md` | Governing constraints, system boundaries, relevant decisions |
| `devflow-architecture-decision` | Affected architecture section and decision drivers | Previous ADRs, alternatives and measured tradeoffs |
| `devflow-engineering-investigate` | Reported symptoms, failing check and affected symbols | Related incidents, integration boundaries, sanitized diagnostics |
| `devflow-engineering-specify` | Work objective and governing REQ IDs | `product/business-rules.md`, current behavior and exceptions |
| `devflow-engineering-design` | Work requirements and affected component contracts | Applicable ADRs, API or data specifications, failure paths |
| `devflow-engineering-tests` | Acceptance criteria and `engineering/testing.md` | Relevant design, `Boundary conditions` or `Regression testing`, fixtures and verified setup commands |
| `devflow-development-tasks` | Work requirements, applicable design and test specification | Existing task dependencies and scope boundaries |
| `devflow-development-implement` | Authorized task, applicable rules and affected symbols | `engineering/code-design.md`, callers, relevant tests and setup |
| `devflow-quality-verify` | Independent baseline, requirements, diff and evidence | Rerun relevant checks; inspect applicable standards and raw results |
| `devflow-quality-release` | Release scope, `delivery/release-process.md` and current verification | Environment constraints, rollback and operational readiness |
| `devflow-system-knowledge` | Verified finding and `knowledge/index.md` | Source revision, superseded lessons, related standards and owners |
| `devflow-system-maintain` | Reported diagnostic and affected configuration | Specific installed contract, runtime or provider documentation |

## Reading procedure

1. Use a known canonical reference directly. If unknown, consult `docs/index.md` and then the relevant domain index. Do not preload the README, log, history or other rows.
2. Prefer an exact heading, requirement ID, symbol or check. Expand to the full document only when necessary. Treat `NOT_STARTED` as structure, never authority.
3. Stop when required and applicable sources are resolved. Report missing, competing or stale authority rather than guessing or silently dropping inputs to fit a budget.

For example, to change an order rule, read its REQ declaration, affected component contract and matching checks, not every feature file. Recheck evidence and revisions before claiming an outcome.

## On-demand project records

Only with authorization, split out a record when its sources or maintenance warrant it. Use existing equivalents first. Link the new record from the relevant overview and index. These paths are optional, never required starter inputs.

- `product/discovery.md`: observations, stakeholder reports, sources, hypotheses and open decisions.
- `product/domain-model.md`: entities, identity, relationships, state transitions and invariants.
- `architecture/integrations.md`: provider, contract, data direction, failure behavior and ownership.
- `design/security-design.md`: threats, trust boundaries, controls, verification and remaining gaps.
- `operations/observability.md`: health questions, signals, thresholds, response ownership and missing telemetry.
- `operations/troubleshooting.md`: verified symptoms, safe diagnostics, recovery checks and escalation.
