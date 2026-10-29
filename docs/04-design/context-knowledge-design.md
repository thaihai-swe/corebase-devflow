# Context selection and durable knowledge design

**Authority:** design boundaries; normative rules in [`shared/context-selection.md`](../../shared/context-selection.md) and [`shared/knowledge-and-freshness.md`](../../shared/knowledge-and-freshness.md).

## Context lifecycle

Select mandatory product/feature sources first, then relevant interface code and tests, then optional background. For each source, record path, revision/date when available, authority, and freshness. Contradictory or missing sources trigger an explicit question or BLOCKED decision; do not fill gaps from model inference. Avoid overloading context with unrelated logs.

## Project knowledge

Durable, source-backed findings live in project `docs/00-project/memory/` when used; do not store arbitrary transcripts, credentials, or unverified reasoning. Each note identifies its claim, origin, source revision, trigger for review, and supersession relationships. Knowledge notes are aids to retrieval, not superior authority to signed-off product or architecture documents.

## Recovery

An interrupted task must re-read the current Git state, artifacts, outstanding approvals and last executed evidence. The kit has no persistent conversation store, context compiler or automatic compaction policy. Host memory or external MCP providers are optional and do not replace repository provenance.
