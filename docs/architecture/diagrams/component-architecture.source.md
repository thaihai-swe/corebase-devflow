# Diagram: component-architecture (current skills-only kit)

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
  HostFiles --> Host
  Check[Optional validators] -. inspect only .-> Repo
  CI[Project CI and human reviewer] --> Repo
```
