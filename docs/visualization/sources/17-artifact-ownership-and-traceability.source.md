# Artifact Ownership & Traceability

```mermaid
flowchart LR
    govern["Canonical project documents<br/>docs/01-product • docs/02-requirements<br/>docs/03-architecture • docs/05-delivery"]
    ids["Stable work / requirement IDs<br/>source references and change impact"]
    spec["milestones/{milestone-id-and-name}/features/{feature-id-and-name}/<br/>feature.md"]
    design["technical-design.md"]
    tests["test-specification.md"]
    tasks["implementation-tasks.md"]
    code["Existing project source tree<br/>implementation-record.md"]
    evidence["evidence/ actual run outputs<br/>verification-report.md"]
    release["release-readiness.md<br/>advisory, not approval"]
    memory["Project-owned knowledge<br/>docs/00-project/memory/ if needed"]
    govern -->|defines| ids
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
