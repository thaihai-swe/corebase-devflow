# Diagram: system-context (manual skills and local utilities)

```mermaid
flowchart TB
  Developer[Developer and reviewer] --> Host[AI coding host]
  Host --> Skills[DevFlow skills and shared contracts]
  Host --> Tools[Host file/shell/CI permissions]
  Tools --> Repo[(Project-owned docs artifacts code tests)]
  Skills --> Repo
  Installer[DevFlow installer] --> Owned[(Host-managed skill assets)]
  Installer --> Runtime[Shared deterministic runtime]
  Tools -->|explicit operations| Runtime
  Runtime --> Repo
  Installer --> Scaffold[Missing project foundation scaffolds]
  Owned --> Host
  Scaffold --> Repo
```
