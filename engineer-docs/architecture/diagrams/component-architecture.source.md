# Diagram: component-architecture

```mermaid
flowchart TB
  CLI[CLI entrypoint] --> Engine[Task and State Engine]
  CLI --> Ctx[Context Compiler]
  CLI --> Work[Workflow Transitions]
  CLI --> Assure[Assurance and Audit]
  CLI --> Know[Knowledge]
  Ctx --> Engine
  Work --> Engine
  Assure --> Engine
  Know --> Engine
  Engine --> Store[(Project JSON / Filesystem)]
  Registry[Skill Registry] --> Packs[16 Skill Packages]
  Host[AI Host - external] --> Packs
  Host --> CLI
```
