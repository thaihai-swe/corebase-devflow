# Diagram: component-architecture (skills and deterministic runtime)

```mermaid
flowchart TB
  Host[External coding host] --> Catalog[16 Markdown skills]
  Catalog --> Procedure[Stage procedures and checklists]
  Catalog --> Templates[Artifact templates]
  Catalog --> Shared[Shared contracts]
  Host --> Repo[(Project docs artifacts code and tests)]
  Procedure --> Repo
  Templates --> Repo
  Install[Installer and SHA-256 manifest] --> HostFiles[(Package-owned host files)]
  Install --> Runtime[Shared deterministic runtime]
  Host -->|explicit permitted operations| Runtime
  Runtime --> Tasks[Canonical task YAML operations]
  Runtime --> Context[Three-level context and freshness]
  Runtime --> Checks[Impact quality assurance and providers]
  Tasks --> Repo
  Context -. read .-> Repo
  Checks -->|authorized checks and evidence| Repo
  HostFiles --> Host
  Check[Optional validators] -. inspect only .-> Repo
  CI[Project CI and human reviewer] --> Repo
```
