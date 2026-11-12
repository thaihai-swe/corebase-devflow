# Feature Engineering: Explicit Skill Handoffs

```mermaid
flowchart TD
    A["User explicitly selects skill"]
    B["devflow-engineering-specify<br/>standalone requirements.md"]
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
    C -->|new manual invocation if applicable| D
    D -->|new manual invocation if applicable| E
    E -->|new manual invocation if applicable| F
    F -->|new manual invocation| G
    G -->|new manual invocation| H
    H --> I
    I --> J
```

> Illustrative FEAT-001; NOT_RUN until tests are actually executed. No automatic chaining. This is a reference route; choose the shortest safe risk-based flow. No milestone or invented SRS is required.

Source: `corebase-devflow(4).zip` repository README, installation guide, practical examples, and shared contracts.
