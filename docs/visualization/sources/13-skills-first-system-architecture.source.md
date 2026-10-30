# Skills-First System Architecture

```mermaid
flowchart LR
    user["Developer / explicit skill invocation"]
    host["AI coding host<br/>Codex / Claude Code<br/>model, context, tools, permissions"]
    skill["One selected skill bundle<br/>SKILL.md + references/contract.json"]
    rules["Shared engineering rules<br/>contracts, handoffs, traceability"]
    utils["Optional local Python 3.9+ utilities<br/>read-only context / artifact checks"]
    project["Adopter project<br/>docs/ • artifacts/ • source • evidence"]
    next["Next skill: recommendation only"]
    user -->|requests| host
    host -->|reads| skill
    skill -->|follows| rules
    skill -->|optional checks| utils
    skill -->|writes owned output| project
    skill -->|suggests| next
    host -->|host executes operations| project
    classDef normal fill:#E8EEFF,stroke:#A4B4E0,color:#182B50;
    classDef boundary fill:#EEE5FF,stroke:#9081C9,color:#182B50;
    classDef warning fill:#FFF3D9,stroke:#C6A451,color:#182B50;
    classDef output fill:#E4F7EE,stroke:#76B59A,color:#182B50;
    class user normal;
    class host boundary;
    class skill normal;
    class rules boundary;
    class utils boundary;
    class project output;
    class next normal;
```

> Source: `corebase-devflow(4).zip`. This is a DevFlow documentation diagram; it does not imply autonomous execution or granted approval.
