# Engineering traceability: from objective to learning

Generate a standalone HTML report for one work item. Follow a requirement to its tests, inspect a reported result, or see where the evidence stops. The report works offline without a server or external assets.

[Open the workspace dashboard](../../website/src/public/examples/workspace.html) · [Open the payment retry example](../../website/src/public/examples/payment-retry.html) · [Generate your own report](#generate-a-snapshot) · [Technical implementation](#technical-implementation)

## What the reviewer sees

The example uses synthetic data for `FEAT-042`. Start in **Lifecycle** and select `TEST-04`. Its reported `PASS` is tied to revision A. Follow the link to `AC-01`, then use **Previous record** to return or **Escape** to close the inspector. Compare `TEST-05`: it has a criterion link but was not run.

| View | What to look for |
|---|---|
| Lifecycle | Twelve stages grouped by purpose. A blank stage means no record in this view, not a failed check or a mandatory step. |
| Graph | Follow outgoing references and inspect the basis for each link. An arrow does not establish causality. |
| Matrix | Compare the source, target and basis of each relationship in a table. |
| Evidence | Expand a record to inspect its fields, source location, revision and freshness when available. |
| Gaps | Review unresolved links and other notes across the whole work item, even when the report has a narrower focus. |

Search filters the current view. Switch views to clear the search. Without JavaScript, the five views appear as sections on one page. The [skill update matrix](../reference/skill-update-matrix.md) identifies intended writers, not evidence of actual authorship.

```text
FEAT-042 · Retry a payment                     Snapshot: example

Business     01 Business objective     Reduce duplicate charges
             02 Business rule          One charge per payment key
Specification 03 Requirement            REQ-042 · replay stored result
             04 Acceptance criterion   AC-01 · second request creates no charge

Solution     05 Architecture decision  ADR-07 · durable idempotency
             06 Design or component    Payment handler
Implementation 07 Implementation         Revision A · handler change
             08 Test result            TEST-04 passed on A · TEST-05 not run

Delivery     09 Build artifact         Build B · digest D · from A
             10 Deployment             Unknown · no record identifies D

Feedback     11 Production observation Unattributed · version unknown
             12 Reviewed learning      No reviewed lesson linked
```

In **Gaps**, `BUILD-01` and `OBS-01` both lack a deployment reference. Neither a passing test nor a production observation identifies which build was deployed.

## Scope and sources

| Scope | Read only relevant sources | Relationship to establish |
|---|---|---|
| Project | Product definition, rules, governing requirements, applicable decisions | Objective, rule and requirement links; decision scope and supersession |
| Work | Requirements, design, test specification, task ledger when present, actual changes and verification report | Scoped criteria, solution, implementation revision, test mapping and result |
| Release | Linked release, CI and deployment records | Tested revision → immutable artifact digest → environment and deployment time |
| Operations | Sanitized observations and reviewed lesson references | Deployed version and observation window → findings and reviewed follow-up |

## Generate a snapshot

From the target project root, substitute an existing work ID. Use `./.corebase-devflow/bin/corebase-devflow` if the launcher is not on your `PATH`.

```bash
mkdir -p reports
corebase-devflow trace view --workspace --html reports/workspace.html
corebase-devflow trace view --work-id FEAT-042 --html reports/FEAT-042.html
```

Open `reports/workspace.html` for the whole project or `reports/FEAT-042.html` in a browser. Choose a new project-relative `.html` filename in an existing directory outside `evidence/` each time. The command refuses overwrites and symlinks. It does not update the ledger or publish the report. Regenerate after source changes.

Use `--focus REQ-042` to follow incoming and outgoing paths, or `--focus file:artifacts/work/FEAT-042-payment-retry/requirements.md` for a file node. Gaps remain work-wide. Exit 0 means the HTML was generated, not that verification passed. Treat reports as private: source names and labels may be sensitive.

### Optional relationships

The command reads the work graph and visible `Trace:` lines in requirements, technical design, test specification and verification report. Add up to 12 related Markdown files with repeated `--source docs/product/product-definition.md` options. Only select records for this work; all supplied declarations share one ID namespace. Duplicate declarations block generation. No separate graph file is required.

```text
Trace: OBJ-01 | Reduce duplicate charges
Trace: BR-01 | One charge per key | OBJ-01
Trace: REQ-042 | Replay stored result | BR-01
Trace: AC-01 | Same key returns same receipt | REQ-042
```

Use `Trace: ID | short label | upstream IDs separated by spaces` outside code fences. Supported prefixes: `OBJ BR REQ FR NFR AC ADR DESIGN IMPL TEST BUILD DEPLOY OBS LESSON`. These links are declarations only. Existing task checks and nine-column verification rows supply reported results; no external CI or monitoring system is queried. A missing link is not a failed test. The relationship matrix lists edges, not inferred combinations across shared tasks.

## Technical implementation

**The interactive template is shared by every new report.** The example uses the same renderer as `trace view`, not a separately maintained web page. Existing HTML files are snapshots and do not change when the template changes.

| Source | Responsibility |
|---|---|
| [Trace command and collection](../../runtime/devflow_runtime/workflow/trace.py) | `collect()` combines the bounded work graph with selected Markdown declarations. |
| [HTML dashboard](../../runtime/devflow_runtime/dashboard/traceability.py) | `render()` builds the trace views. The shared [renderer](../../runtime/devflow_runtime/dashboard/renderer.py) embeds local HTML, CSS and JavaScript in each report. |
| [Example generator](../../tools/example_trace.py) | Creates temporary synthetic payment records and calls the same collection and rendering functions. |
| [Generated example](../../website/src/public/examples/payment-retry.html) | Standalone output served by the documentation site. Regenerate it rather than editing the HTML directly. |
| [Report tests](../../tests/test_trace_view.py) | Check the CLI, safe output paths, escaped content, script hash and agreement between the renderer and the saved example. |

The renderer escapes repository values as text. The content security policy permits the embedded script by its SHA-256 hash. No third-party JavaScript, Python packages or network requests are needed to view the report.

### Update the template and example

From the DevFlow source repository, edit the shared renderer for layout or interaction changes. Edit the example generator only to change the scenario. Then run:

```bash
python3 tools/example_trace.py
PYTHONPATH=tests python3 -m unittest test_trace_view
```

The first command replaces the generated website example. Open it locally and check navigation, search, record links and keyboard dismissal on desktop and narrow screens.

## Scope limits

`impact analyze` follows downstream effects of changes. `trace view` shows incoming and outgoing relationships within one work item, with or without a task ledger. It does not aggregate releases, validate external deployment identities or establish production outcomes. Implementation, verification, acceptance and release remain separate decisions.

## Acceptance checks

- Exercise tracked and lightweight work, fan-out, cycles, missing records, conflicting references and depth limits. Unknown is not failed. Not applicable requires a recorded rationale.
- Test a passing run on an older revision, an unexecuted linked test, a different deployed digest and missing telemetry. None establishes current end-to-end success.
- Reject unsafe paths, symlinks and overwrites. Redact sensitive values, omit raw logs, escape hostile labels and verify offline keyboard navigation. Only the requested report may be created.
- Preserve separate implementation, verification, acceptance and release decisions. Never calculate readiness from stage counts.
