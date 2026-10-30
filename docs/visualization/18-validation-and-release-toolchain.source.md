# Validation & Release Toolchain

```mermaid
flowchart TB
    source["Maintainer changes<br/>skills • shared contracts • tools"]
    contracts["Contract schema checks<br/>tools/check_contracts.py"]
    skill["Skill quality self-tests<br/>skill_quality_selftest.py"]
    context["Context harness self-tests<br/>context_harness_selftest.py"]
    runtime["Runtime launcher self-tests<br/>runtime_harness_selftest.py"]
    structure["Project structure self-tests<br/>project_structure_selftest.py"]
    quality["Quality assessment<br/>assess_quality.py"]
    build["Build release ZIP<br/>build_release.py"]
    review["Human review / approval<br/>separate from automated checks"]
    limit["PASS ≠ host authorization<br/>PASS ≠ product readiness"]
    source -->|validate| contracts
    source -->|test| skill
    source -->|test| context
    source -->|test| runtime
    source -->|test| structure
    contracts -->|results| quality
    skill -->|results| quality
    context -->|results| quality
    runtime -->|results| quality
    structure -->|results| quality
    quality -->|if acceptable| build
    build -->|submit| review
    quality -->|interpretation| limit
    classDef normal fill:#E8EEFF,stroke:#A4B4E0,color:#182B50;
    classDef boundary fill:#EEE5FF,stroke:#9081C9,color:#182B50;
    classDef warning fill:#FFF3D9,stroke:#C6A451,color:#182B50;
    classDef output fill:#E4F7EE,stroke:#76B59A,color:#182B50;
    class source normal;
    class contracts normal;
    class skill normal;
    class context normal;
    class runtime normal;
    class structure normal;
    class quality normal;
    class build normal;
    class review warning;
    class limit warning;
```

> Source: `corebase-devflow(4).zip`. This is a DevFlow documentation diagram; it does not imply autonomous execution or granted approval.
