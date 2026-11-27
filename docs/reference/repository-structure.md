# CoreBase DevFlow source repository structure

```text
corebase-devflow/
├── README.md                 # User entry point
├── AGENTS.md                 # Guidance for working on the kit
├── CODEOWNERS                # Review ownership rules
├── install.sh                # Shell wrapper for installer
├── pyproject.toml            # Python 3.9+ stdlib-only metadata (zero dependencies)
├── docs/                     # Maintainer documents, grouped by plain category names
│   ├── product/
│   ├── requirements/
│   ├── architecture/
│   ├── design/
│   ├── workflows/
│   ├── user-guide/
│   ├── reference/
│   └── visualization/        # Rendered v2 PNG diagrams & infographics
├── evals/skills/             # 16 behavioral skill evaluation specs
├── skills/                   # 16 canonical SKILL.md bundles
├── shared/                   # Canonical multi-skill operational contracts
├── workspace-assets/         # Installed project-owned foundations and providers
├── runtime/                  # Pure-stdlib devflow_runtime package and POSIX/Windows launchers
├── tests/                    # Zero-dependency unit, integration, and security fuzz suites
└── tools/                    # Maintainer installer, offline assessment, and pilot comparator
```

The source distribution includes `.github/workflows/validate.yml` for maintainer offline validation and installation smoke checks. No hosted CI run is inferred from this configuration; it is not installed into adopter projects. `docs/` here is **maintainer documentation**; a target project separately owns its `docs/`. Historical release records, maturity scores and internal work backlogs are not bundled as active reference documents. Preserve history in version control, not duplicated active files. See [target project structure](target-project-structure.md) and [artifact catalog](artifact-catalog.md).

The authoritative starter contents are the 11 top-level Markdown files in `workspace-assets/project-foundation/`, mapped to installed paths and maintenance owners by `PROJECT_DOCUMENTS` in `runtime/devflow_runtime/common.py`. Root `AGENTS.md` supplies the instruction starter. Skill `templates/` supply deliverable structures for manually invoked work; they are not a second default documentation set. The three provider guides in the foundation's `providers/` subdirectory remain optional templates in source and release packages. Link validation checks foundation links in their installed layout.
