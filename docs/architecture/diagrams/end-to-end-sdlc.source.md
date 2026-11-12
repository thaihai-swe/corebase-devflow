# Diagram: end-to-end-sdlc (recommended, not enforced)

```mermaid
flowchart TB
  I[Initialize and discover] --> P[Product requirements]
  P --> A[Architecture and decisions]
  A --> R[Optional roadmap milestones and steps]
  R --> S[Feature specification]
  P --> S
  S --> D[Technical design]
  D --> T[Explicit test scenarios]
  T --> W[Ordered implementation tasks]
  W --> C[Host implements and runs checks]
  C --> V[Verification evidence review]
  V -->|Changes required| W
  V -->|Reviewer approves| L[Optional release assessment]
```
