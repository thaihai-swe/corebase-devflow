# Engineering traceability: from objective to learning

**Design proposal, not an installed command.** Generate one offline HTML snapshot on request. Start with a work ID, not an individual file or the entire repository. An artifact is a source or a focus within that view. See the [skill update matrix](../reference/skill-update-matrix.md) for intended writers, not evidence of actual authorship.

## What the reviewer sees

Illustrative work `FEAT-042` — prevent duplicate charges. The order is for reading, not a mandatory workflow. The left rail shows all twelve stages. Select a record to see incoming and outgoing links, their basis, source locator, revision and freshness. Offer a table alternative with the same information.

```text
FEAT-042 · Retry a payment                     Snapshot: example

Intent       01 Business objective     Reduce duplicate charges
             02 Business rule          One charge per payment key
             03 Requirement            REQ-042 · replay stored result
             04 Acceptance criterion   AC-01 · second request creates no charge

Solution     05 Architecture decision  ADR-07 · durable idempotency
             06 Design or component    Payment handler
             07 Implementation         Revision A · handler change
             08 Test result            TEST-04 passed on A · TEST-05 not run

Delivery     09 Build artifact         Build B · digest D · from A
             10 Deployment             Unknown · no record identifies D

Feedback     11 Production observation Unattributed · version unknown
             12 Reviewed learning      No reviewed lesson linked
```

Show a connector only when the source supports it. Example: `AC-01 → TEST-04` means a mapping, not a pass. A separate run record supports the result. Keep the observation disconnected from build B until deployment evidence connects them. Show branches for multiple criteria, components, retries and environments. Do not imply an ADR is required for every criterion.

## Scope and sources

| Scope | Read only relevant sources | Relationship to establish |
|---|---|---|
| Project | Product definition, rules, governing requirements, applicable decisions | Objective, rule and requirement links; decision scope and supersession |
| Work | Requirements, design, test specification, task ledger when present, actual changes and verification report | Scoped criteria, solution, implementation revision, test mapping and result |
| Release | Linked release, CI and deployment records | Tested revision → immutable artifact digest → environment and deployment time |
| Operations | Sanitized observations and reviewed lesson references | Deployed version and observation window → findings and reviewed follow-up |

For shared releases, show the selected work’s contribution, not unrelated work as its implementation. A future release view can aggregate explicitly included work IDs. A requirement focus can follow consumers across work only when scope is declared. Namespace local IDs by work and source; never merge matching `AC-01` labels across work items.

## Proposed Python interface

```bash
# Proposed, not available yet
corebase-devflow trace view --work-id FEAT-042 --html reports/FEAT-042.html
```

The user supplies a new output path in an existing directory. Do not write to work evidence, modify the ledger, start a server, publish or open a browser. The report is disposable; regenerate after source changes. No mandatory report directory, tracking file or skill.

## Delivery plan

1. **Work view.** Factor out the bounded relationship collector used by `impact analyze`. Impact follows downstream effects of changes; trace needs both upstream and downstream links, even without a changed ID. Preserve impact behavior. Support ledger-free work. Render all stages including gaps using Python standard library, escaped HTML, inline CSS and accessible links. No remote assets. Show revision, scope and truncation prominently.
2. **Project links.** Resolve explicit objective, rule, governing requirement, decision and component references. Keep proposal and accepted baseline distinct. Report ambiguous, superseded, stale or conflicting references without selecting by recency.
3. **Delivery and feedback.** Read explicitly linked sanitized evidence only. Reject ambiguous build-to-deployment matches. Distinguish no observation from observed success. A reviewed lesson can propose a change but cannot update the baseline automatically.
4. **Optional aggregate views.** Add release and cross-work focus only after testing shared dependencies, duplicate IDs, multiple builds and rollback windows.

## Acceptance checks

- Exercise tracked and lightweight work, fan-out, cycles, missing records, conflicting references and depth limits. Unknown is not failed. Not applicable requires a recorded rationale.
- Test a passing run on an older revision, an unexecuted linked test, a different deployed digest and missing telemetry. None establishes current end-to-end success.
- Reject unsafe paths, symlinks and overwrites. Redact sensitive values, omit raw logs, escape hostile labels and verify offline keyboard navigation. Only the requested report may be created.
- Preserve separate implementation, verification, acceptance and release decisions. Never calculate readiness from stage counts.
