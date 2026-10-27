# Diagram: component-architecture

```mermaid
flowchart TB
  CLI[CLI entrypoint] --> Engine[Task and Evidence Engine]
  CLI --> Ctx[Context Compiler]
  CLI --> Work[Workflow Transitions]
  CLI --> Assure[Assurance and Audit]
  CLI --> Know[Knowledge]
  CLI --> Registry[Skill Registry]
  Registry --> State[State Primitives]
  Engine --> State[State Primitives]
  Ctx --> State
  Work --> State
  Assure --> State
  Know --> State
  State --> Store[(Project JSON / Project Files)]
  Registry[Skill Registry] --> Packs[16 Skill Packages]
  Host[AI Host - external] --> Packs
  Host --> CLI
```
