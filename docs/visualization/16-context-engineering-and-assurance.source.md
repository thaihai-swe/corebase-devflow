# Context Engineering & Assurance

```mermaid
flowchart TB
    p1["1 Identify<br/>work ID, selected skill, ownership"]
    p2["2 Bootstrap<br/>SKILL.md, contract, minimal rules"]
    p3["3 Resolve<br/>required + conditional source roles"]
    p4["4 Verify<br/>source trust, facts, freshness, conflicts"]
    p5["5 Select<br/>scoped, relevant source slices"]
    p6["6 Assemble<br/>structured evidence and provenance"]
    p7["7 Assure<br/>check completeness, digests, blockers"]
    p8["8 Handoff<br/>source state, recheck signals, next suggestion"]
    host["Host owns actual context window<br/>DevFlow does NOT control tokens or permissions"]
    tool["Optional read-only helper<br/>context plan / inspect / assure / handoff / metrics"]
    p1 --> p2
    p2 --> p3
    p3 --> p4
    p4 --> p5
    p5 --> p6
    p6 --> p7
    p7 --> p8
    tool -->|assists| p3
    tool -->|checks| p7
    host -->|host assembles| p6
    classDef normal fill:#E8EEFF,stroke:#A4B4E0,color:#182B50;
    classDef boundary fill:#EEE5FF,stroke:#9081C9,color:#182B50;
    classDef warning fill:#FFF3D9,stroke:#C6A451,color:#182B50;
    classDef output fill:#E4F7EE,stroke:#76B59A,color:#182B50;
    class p1 normal;
    class p2 normal;
    class p3 normal;
    class p4 normal;
    class p5 normal;
    class p6 normal;
    class p7 normal;
    class p8 normal;
    class host boundary;
    class tool boundary;
```

> Source: `corebase-devflow(4).zip`. This is a DevFlow documentation diagram; it does not imply autonomous execution or granted approval.
