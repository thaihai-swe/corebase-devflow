# CoreBase DevFlow — artifact-first development workflows

The standalone work item is the delivery unit. Project `docs/` holds stable knowledge; `artifacts/{work-id-and-name}/` holds work requirements, engineering records, and evidence. Application code and actual tests stay in their established directories. **Every skill requires a separate explicit user invocation.** No arrow or handoff authorizes the next skill.

## Where to start: scenario-first navigation

The [**Choose your development scenario** guide](../user-guide/skill-selection.md#choose-your-development-scenario) is the primary entry point for selecting work. It covers greenfield, standalone feature, quick bug fix, brownfield changes, architecture decisions, optional milestone coordination, release assessment, exploration, DevFlow maintenance, and resumption. The [practical prompt guide](../user-guide/practical-examples.md) gives a separate manual invocation example for each skill.

**Conceptual lifecycle (not a mandatory sequence):** project foundation (init / discover / define / architecture) → optional roadmap and milestone → *independent work item* (specify / design / tests / tasks / implement / verify, selected by scope and risk) → optional milestone or release assessment. Architecture-decision and system-knowledge are cross-cutting; system-maintain is for DevFlow itself. The roadmap does not authorize work, a milestone does not own work folders, a verification PASS does not authorize production release, and **no arrow invokes the next skill**.

Use the [routing matrix](../user-guide/skill-selection.md#choose-your-development-scenario) to select a starting skill; then apply the risk, entry-input, source-freshness, evidence and manual-handoff rules below. Detailed procedures remain in their existing scenario-specific workflow guides.

## Choose a risk-based mode

Select a mode from actual scope and risk, not from the number of documents desired. A mode recommends a route through existing skills; it does not authorize invoking another skill or waive applicable gates.

| Mode | Entry criteria | Minimum decisions and evidence | Escalate when |
|---|---|---|---|
| Quick fix | Localized, understood defect with bounded effects and no material security, data, public-contract or operational risk | Record observed failure and expected behavior; establish a failing regression when practical or explain why not; preserve scope; run relevant regression and surrounding checks; report results and independent review where required | Cause or scope is uncertain, reproduction disagrees with expectation, or material risk appears; investigate and select a safer mode |
| Standard change | Bounded feature or behavior change without high-risk effects | Resolve work requirements and measurable ACs; record applicable design and test strategy; decompose nontrivial work; implement with checks and verify intent, implementation and evidence | Requirements conflict, scope grows, affected interfaces or dependencies are unknown, or high-risk effects appear |
| High-risk change | Authentication, authorization, sensitive data, persistent migrations, public contracts, production operations or other material irreversible impact | Explicit risk and design review; applicable security and compatibility checks; recovery/rollback plan when relevant; executed evidence; independent review and authorized decisions | Required authority, safeguards, recovery plan or evidence is missing; stop before the risky action |

Use existing authoritative scoped records where adequate. Capture decisions and evidence in existing artifacts; do not create files solely to satisfy the mode. If a required action is unavailable or not run, report the limitation and do not claim completion. Review [live pilot evaluation](../user-guide/live-pilot-evaluation.md) for assessing outcomes; it is not evidence that pilots have run.

## 1. Standalone feature, bug, or enhancement

Start with existing repository conventions and sources. For new work, manually invoke `devflow-engineering-specify` to create `requirements.md` with bounded behavior and measurable ACs. Use independent IDs such as `FEAT-001`, `BUG-001`, or `EN-001`, or preserve the project's existing IDs. No roadmap or milestone is required. Read a project-wide SRS when one exists and applies; do not invent one as an entry gate.

The reference flow is specify → design → tests → tasks → implement → verify. Select the shortest safe flow based on risk and available approved inputs. Existing valid requirements or design can be reused. Explain omitted stages, retain required approvals, reproduce defects, and obtain regression and security evidence as applicable. Create records only when their stage is performed; do not pre-create placeholders.

## 2. Optional milestone coordination

Use `devflow-planning-roadmap` only when a roadmap adds value. Manually invoke `devflow-planning-milestone` to create `artifacts/milestones/{milestone-id-and-name}/milestone-plan.md`, plus `milestone-requirements.md` only when needed. The plan references existing or planned standalone work paths and dependencies; it does not create engineering-stage placeholders, own work folders, or impose milestone-derived work IDs.

Execute each work item through its risk-based manual flow. Adding it to a milestone does not rename or move it. When assessing milestone completion, manually invoke `devflow-quality-release` for `milestone-verification.md`, with work reports and cross-work integration evidence. A work PASS is not milestone completion or release approval.

## 3. Existing-codebase changes and releases

Inspect current code, tests, approved requirements, and evidence before changing behavior. Use `devflow-product-discover` where useful, not as a mandatory ceremony. Specify a bounded behavior delta and regression criteria in the selected standalone work record. Preserve historical sources and IDs until explicit owner-approved reconciliation.

For a release, manually invoke `devflow-quality-release` to assess selected work, integration, compatibility, operational risks, and applicable milestone evidence. Write `artifacts/releases/{release-id-and-name}/release-readiness.md`. Releases can span milestones or have none. A readiness recommendation is not authorized approval.

## Reference outputs

| Skill | Primary output |
|---|---|
| `devflow-product-init` | `docs/project/project-profile.md` |
| `devflow-product-discover` | `docs/product/discovery.md` |
| `devflow-product-define` | `docs/product/product-definition.md` and applicable project baseline |
| `devflow-architecture-design` | `docs/architecture/architecture-overview.md` |
| `devflow-architecture-decision` | `docs/architecture/decisions/{work_id}.md` |
| `devflow-planning-roadmap` | Optional `docs/delivery/milestone-roadmap.md` |
| `devflow-planning-milestone` | Optional milestone plan and scoped requirements |
| `devflow-engineering-specify` | `{work-root}/requirements.md` |
| `devflow-engineering-design` | `{work-root}/technical-design.md` |
| `devflow-engineering-tests` | `{work-root}/test-specification.md` |
| `devflow-development-tasks` | `{work-root}/implementation-tasks.yaml` |
| `devflow-development-implement` | Actual code/tests and `{work-root}/implementation-tasks.yaml` |
| `devflow-quality-verify` | `{work-root}/verification-report.md` |
| `devflow-quality-release` | Independent release readiness or optional milestone verification |
| `devflow-system-knowledge` | `docs/project/memory/{work_id}.md` when applicable |
| `devflow-system-maintain` | `docs/project/maintenance/{work_id}/skill-diagnostics.md` |

`{work-root}` = `artifacts/{work-id-and-name}`. Report source status, execution evidence, review decisions, blockers, and the next suggested manual step separately. See [target structure](../reference/target-project-structure.md) and [migration guidance](../user-guide/migration-to-milestone-features.md).
