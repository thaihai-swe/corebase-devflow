# Software Requirements

Status: NOT_STARTED
Owner: devflow-product-define
Source: Not yet established
Approval: NOT_APPROVED

## Purpose and maintenance

Maintain the applicable project-wide software requirements baseline. This precreated file does not make a project SRS mandatory for every task. Product goals belong in product-definition.md; work requirements and ACs belong under artifacts/.

Required sections contain the minimum information for review. Conditional sections need an applicability reason; do not invent content. Replace UNKNOWN with source-backed facts or retain it with an owner and next check. Record references as project-relative paths plus section/ID and revision or digest when material. Preserve existing canonical paths and identifiers.

The project owns this document and project maintainers control its review and approval. The workflow named in the `Owner:` metadata is responsible for producing or updating content within its defined scope; when the owner is a maintainer rather than a skill, a designated project maintainer performs that work. No skill invocation grants approval or authorizes another skill. Change status to DRAFT after real content is recorded; use IN_REVIEW for a review request. ACCEPTED requires a recorded authorized reviewer, decision, scope and source revision. A starter, a structural check or a retrieved excerpt never grants approval. Keep unknowns and proposed decisions distinct from confirmed facts.

## Scope and requirements authority (required)

UNKNOWN — State the governed system scope, applicable product definition, decisions and authorized requirements reviewer. Resolve competing baselines before adding requirements.

## Functional Requirements (required)

Use established requirement IDs. State actor/trigger, observable behavior, applicability and acceptance reference. Empty rows or examples are not requirements.

| Requirement ID | Scope / trigger | Observable behavior | Source / revision | Acceptance reference | Status |
|---|---|---|---|---|---|

## Non-Functional Requirements (required)

UNKNOWN — Define measurable quality conditions. Evaluate the categories below; for an inapplicable category, state why. Unknown targets remain blockers when required for selected work.

### Security requirements

UNKNOWN — Identify trust boundaries, access restrictions, sensitive data and abuse cases with verifiable outcomes.

### Data requirements

UNKNOWN — Define data integrity, ownership, retention and lifecycle needs when applicable.

### Reliability requirements

UNKNOWN — Specify availability, failure/recovery and consistency conditions where applicable.

### Performance requirements

UNKNOWN — Record workload, measurement method and evidenced target; do not invent numbers.

## Interfaces (conditional)

UNKNOWN — Reference external interfaces, compatibility constraints and governing contracts. Detailed signatures belong in the relevant design.

## Assumptions and constraints (required)

UNKNOWN — Separate confirmed constraints from unresolved assumptions, with owners and source references.

## Acceptance Criteria and traceability (required)

Map requirement IDs to existing work requirements, acceptance references and validation evidence. Keep each full requirement in one canonical source; work documents reference parent IDs. Planned checks are NOT_RUN until executed.

| Requirement ID | Work / AC reference | Validation method or evidence | Gap / owner |
|---|---|---|---|

## Review and freshness (required)

- Product source: `docs/product/product-definition.md`
- Open questions and required approvals: UNKNOWN
- Review decision, reviewer and evaluated revision: NOT_APPROVED
- Recheck dependent design, tests and work after requirement changes.

Maintain this as the current governing system requirements when applicable. Work-specific proposals remain in their work requirements. Reconcile an approved, verified change only with actual project authorization, preserving requirement IDs, unrelated rows and history. The kit's optional delta preview supports exact single-line entries in the table above; it does not approve or apply changes.
