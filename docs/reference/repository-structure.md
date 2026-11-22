# CoreBase DevFlow source repository structure

```text
corebase-devflow/
├── README.md                 # User entry point
├── AGENTS.md                 # Guidance for working on the kit
├── install.sh               # Shell wrapper for installer
├── pyproject.toml           # Python requirement and pinned YAML dependency
├── uv.lock                  # Locked dependency resolution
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
├── runtime/                 # Runtime modules and command launcher
└── tools/                   # Maintainer entry points, installer, ZIP builder
```

The source distribution includes `.github/workflows/validate.yml` for maintainer offline validation and installation smoke checks. No hosted CI run is inferred from this configuration; it is not installed into adopter projects. `docs/` here is **maintainer documentation**; a target project separately owns its `docs/`. Historical release records, maturity scores and internal work backlogs are not bundled as active reference documents. Preserve history in version control, not duplicated active files. See [target project structure](target-project-structure.md) and [artifact catalog](artifact-catalog.md).

The authoritative starter contents are the 11 top-level Markdown files in `workspace-assets/project-foundation/`, mapped to installed paths and maintenance owners by `PROJECT_DOCUMENTS` in `runtime/common.py`. Root `AGENTS.md` supplies the instruction starter. Skill `templates/` supply deliverable structures for manually invoked work; they are not a second default documentation set. The three provider guides in the foundation's `providers/` subdirectory remain optional templates in source and release packages. Link validation checks foundation links in their installed layout.
