# Diagram: end-to-end-sdlc

```mermaid
flowchart TB
  I[Initialize / Discover] --> P[Product Requirements]
  P --> A[System Architecture]
  A --> R[Roadmap / Milestones / Development Steps]
  R --> S[Feature Specification]
  S --> D[Technical Design]
  D --> T[Test Scenarios]
  T --> W[Implementation Tasks]
  W --> C[Implement + Run Checks]
  C --> V{Evidence Verified?}
  V -->|No| W
  V -->|Yes| M[Step / Milestone Review]
  M --> L[Release Readiness]
```
