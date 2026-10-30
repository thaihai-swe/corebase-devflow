# Manual Skill Invocation & Handoff

```mermaid
flowchart TB
    invoke["User explicitly invokes ONE devflow-* skill"]
    contract["Read SKILL.md + references/contract.json"]
    context["Resolve required / conditional context<br/>record blockers and source revisions"]
    work["Host performs selected skill procedure<br/>within its existing permissions"]
    output["Write stage-owned artifact<br/>or a blocker / gap report"]
    check["Record actual checks and evidence<br/>NOT_RUN when not executed"]
    handoff["Portable handoff: work ID, sources,<br/>output, status, blockers, next suggestion"]
    stop["STOP — await next explicit user invocation"]
    invoke -->|start| contract
    contract -->|input contract| context
    context -->|if sufficiently resolved| work
    work -->|produces| output
    output -->|report status| check
    check -->|records| handoff
    handoff -->|no auto chaining| stop
    classDef normal fill:#E8EEFF,stroke:#A4B4E0,color:#182B50;
    classDef boundary fill:#EEE5FF,stroke:#9081C9,color:#182B50;
    classDef warning fill:#FFF3D9,stroke:#C6A451,color:#182B50;
    classDef output fill:#E4F7EE,stroke:#76B59A,color:#182B50;
    class invoke normal;
    class contract normal;
    class context normal;
    class work normal;
    class output output;
    class check normal;
    class handoff output;
    class stop warning;
```

> Source: `corebase-devflow(4).zip`. This is a DevFlow documentation diagram; it does not imply autonomous execution or granted approval.
