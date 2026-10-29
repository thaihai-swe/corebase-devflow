> **Reference status:** This document preserves the previous design and workflow detail. The old context compiler and engineering harness are removed. Commands and machine-enforcement descriptions for those components are not current instructions. Provider catalogs and engineering methods remain part of the workflow. See [current documentation status](../../README.md).

# Diagram: context-evidence-flow

```mermaid
flowchart TD
  Sources[Registered Sources + Trust Labels] --> Hash[Digest and Freshness Check]
  Hash --> Pick[Required First, Optional Ranked]
  Pick --> Budget{Context Fits?}
  Budget -->|No mandatory source| Incomplete[CONTEXT_INCOMPLETE]
  Budget -->|Yes| Bundle[Context Bundle]
  Bundle --> Host[AI Host Skill Work]
  Host --> Runner[Local Check Runner]
  Runner --> Snap[Before/After Registered Source Digests]
  Snap --> Evidence[(Evidence Records)]
  Evidence --> Gate{Prerequisites / Checks / Reviews Valid?}
  Gate -->|Yes| Accept[Local Acceptance]
  Gate -->|No| Block[BLOCKED]
  SourceChange[Changed Upstream Artifact] --> Impact[Explicit Dependency Invalidation]
  Impact --> Block
```
