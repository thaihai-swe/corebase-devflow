> **Reference status:** This document preserves the previous design and workflow detail. The old context compiler and engineering harness are removed. Commands and machine-enforcement descriptions for those components are not current instructions. Provider catalogs and engineering methods remain part of the workflow. See [current documentation status](../../README.md).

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
