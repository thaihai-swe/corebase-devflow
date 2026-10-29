# Diagram: host-harness-boundary (manual F02/F04)

```mermaid
flowchart LR
  User[User explicitly invokes one skill] --> Host[AI coding host: model context tools permissions]
  Host --> Skill[Selected SKILL.md and contract.json]
  subgraph Harness[Shared DevFlow harness rules]
    Contract[Structured input/output contracts]
    Context[Progressive context selection]
    Provenance[Provenance and handoffs]
  end
  Skill --> Contract
  Skill --> Context
  Context --> Repository[(Adopter-owned code documents evidence)]
  Skill --> Provenance
  Provenance --> Repository
  Validator[Optional offline structural checks] -. inspect .-> Repository
  Skill -. suggest next manual invocation .-> User
```
