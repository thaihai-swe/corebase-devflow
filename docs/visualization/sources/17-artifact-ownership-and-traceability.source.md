# Artifact Ownership & Traceability

```mermaid
flowchart LR
    govern["Canonical project documents<br/>docs/product • docs/requirements<br/>docs/architecture • docs/delivery"]
    ids["Stable work / requirement IDs<br/>source references and change impact"]
    spec["artifacts/{work-id-and-name}/<br/>requirements.md"]
    design["technical-design.md"]
    tests["test-specification.md"]
    tasks["implementation-tasks.md"]
    code["Existing project source tree<br/>implementation-record.md"]
    evidence["evidence/ actual run outputs<br/>verification-report.md"]
    release["artifacts/releases/{release-id-and-name}/<br/>release-readiness.md • independent assessment"]
    milestone["Optional artifacts/milestones/{milestone-id-and-name}/<br/>plan • scoped requirements if needed • verification"]
    memory["Project-owned knowledge<br/>docs/project/memory/ if needed"]
    govern -->|defines| ids
    milestone -. references work paths; no ownership or moves .-> spec
    ids -->|trace| spec
    spec -->|informs| design
    design -->|verifiable behavior| tests
    tests -->|plans| tasks
    tasks -->|implements| code
    code -->|checks| evidence
    tests -->|planned vs actual| evidence
    evidence -->|supports| release
    govern -->|durable continuity| memory
    ids -->|links IDs| evidence
    classDef normal fill:#E8EEFF,stroke:#A4B4E0,color:#182B50;
    classDef boundary fill:#EEE5FF,stroke:#9081C9,color:#182B50;
    classDef warning fill:#FFF3D9,stroke:#C6A451,color:#182B50;
    classDef output fill:#E4F7EE,stroke:#76B59A,color:#182B50;
    class govern normal;
    class ids normal;
    class spec normal;
    class design normal;
    class tests normal;
    class tasks normal;
    class code normal;
    class evidence output;
    class release output;
    class memory normal;
```

> Source: `corebase-devflow(4).zip`. This is a DevFlow documentation diagram; it does not imply autonomous execution or granted approval.

Each skill requires a separate explicit manual invocation. Arrows show traceability, not mandatory stages or automatic execution. Use applicable project baseline sources; standalone requirements do not need an invented SRS. Existing IDs and canonical records remain valid.
