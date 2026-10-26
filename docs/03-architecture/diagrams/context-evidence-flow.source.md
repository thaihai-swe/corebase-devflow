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
