# Feature Engineering: Explicit Skill Handoffs

```mermaid
flowchart TD
    A["User explicitly selects skill"]
    B["devflow-engineering-specify"]
    C["Human reviews spec and acceptance criteria"]
    D["devflow-engineering-design"]
    E["devflow-engineering-tests"]
    F["devflow-development-tasks"]
    G["devflow-development-implement"]
    H["devflow-quality-verify"]
    I["Record evidence, blockers, review decision"]
    J["Next skill only after new explicit user invocation"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```

> Illustrative FEAT-001; NOT_RUN until tests are actually executed. No automatic chaining.

Source: `corebase-devflow(4).zip` repository README, installation guide, practical examples, and shared contracts.
