# Diagram: host-harness-boundary (added)

```mermaid
flowchart LR
  subgraph Kit[DevFlow package]
    Skills[Skill contracts]
    Templates[Templates]
    Installer[Installer]
    Validators[Optional checks]
  end
  Host[AI coding host] --> Skills
  Host --> Shell[Permission-controlled tools]
  Shell --> Repo[(Project-owned work)]
  Templates --> Repo
  Installer --> Hosted[(Package-owned host assets)]
  Hosted --> Host
  Validators -. read/check .-> Repo
  Repo --> CI[CI and authorized reviewers]
```
