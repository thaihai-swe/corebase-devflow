# Installation & Managed Ownership

```mermaid
flowchart LR
    kit["CoreBase DevFlow kit<br/>install.sh + tools/install_skills.py"]
    opts["Installer defaults<br/>--host codex • --apply • initialize"]
    codex["Codex skill location<br/>.agents/skills/"]
    claude["Claude skill location<br/>.claude/skills/"]
    runtime["Shared utility runtime<br/>.corebase-devflow/bin/<br/>corebase-devflow"]
    manifest["Managed ownership<br/>.corebase-devflow/manifest.json<br/>SHA-256 digests"]
    scaffold["Project-owned starter scaffolds<br/>docs/ • empty artifacts/ • AGENTS.md<br/>no milestone or stage placeholders<br/>create if absent, no overwrites"]
    protect["Conflicts block changed/unowned files<br/>on upgrade or uninstall"]
    kit -->|invoked with| opts
    opts -->|default host| codex
    opts -->|--host claude| claude
    opts -->|installs once| runtime
    codex -->|tracked| manifest
    claude -->|tracked| manifest
    runtime -->|tracked| manifest
    opts -->|initializes| scaffold
    manifest -->|enforces ownership checks| protect
    classDef normal fill:#E8EEFF,stroke:#A4B4E0,color:#182B50;
    classDef boundary fill:#EEE5FF,stroke:#9081C9,color:#182B50;
    classDef warning fill:#FFF3D9,stroke:#C6A451,color:#182B50;
    classDef output fill:#E4F7EE,stroke:#76B59A,color:#182B50;
    class kit normal;
    class opts normal;
    class codex normal;
    class claude normal;
    class runtime normal;
    class manifest boundary;
    class scaffold output;
    class protect warning;
```

> Source: `corebase-devflow(4).zip`. This is a DevFlow documentation diagram; it does not imply autonomous execution or granted approval.
