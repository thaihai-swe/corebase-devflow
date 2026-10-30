# Responsibility and Trust Boundaries

```mermaid
flowchart TD
    A["Developer: select skills and approve decisions"]
    B["AI host: model, context, tools and permissions"]
    C["DevFlow: skill contracts, templates, guidance"]
    D["DevFlow optional read-only local utilities"]
    E["Project: owns docs, code, artifacts and evidence"]
    F["NOT DevFlow: orchestrator or autonomous agent"]
    G["NOT DevFlow: permissions, sandbox, approvals"]
    H["NOT DevFlow: context database or model window manager"]
    A --> B
    B --> C
    C --> D
    C --> E
```

> Host policy controls are external. Skill invocations and approvals remain manual.

Source: `corebase-devflow(4).zip` repository README, installation guide, practical examples, and shared contracts.
