# CoreBase DevFlow source repository structure

```text
corebase-devflow/
├── README.md                 # User entry point
├── AGENTS.md                 # Guidance for working on the kit
├── install.sh               # Shell wrapper for installer
├── docs/                    # Maintainer documents, grouped by plain category names
│   ├── product/
│   ├── requirements/
│   ├── architecture/      # Source-only Mermaid *.source.md in diagrams/
│   ├── design/
│   ├── workflows/
│   ├── user-guide/
│   └── reference/
├── skills/                  # 16 canonical SKILL.md bundles
├── shared/                  # Canonical multi-skill operational contracts
├── workspace-assets/        # Installed project-owned foundations and providers
├── runtime/                 # Installed command launcher
├── tools/                   # Installer, validators, provider helper, ZIP builder
├── tools/context_harness_selftest.py   # Focused standalone offline harness tests
└── .github/                 # CI validation workflow
```

`docs/` here is **maintainer documentation**; a target project separately owns its `docs/`. Historical release records, maturity scores and internal work backlogs are not bundled as active reference documents. Preserve history in version control, not duplicated active files. See [target project structure](target-project-structure.md) and [artifact catalog](artifact-catalog.md).
