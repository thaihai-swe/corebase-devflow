# Validation & Engineering Assurance

```mermaid
flowchart TB
    source["Maintainer changes<br/>skills • shared contracts • tools"]
    contracts["Contract schema checks<br/>tools/check_contracts.py"]
    skill["Skill contract checks<br/>tools/check_contracts.py"]
    context["Context tests<br/>runtime/test_context_*.py"]
    runtime["Runtime boundary tests<br/>runtime/test_runtime_boundary.py"]
    structure["Artifact and workflow tests<br/>runtime/test_*.py"]
    quality["Quality assessment<br/>assess_quality.py"]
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
    quality -->|submit evidence| review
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
    class review warning;
    class limit warning;
```

> Maintained source diagram; no autonomous execution or approval is implied.
