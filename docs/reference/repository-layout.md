# Kit Repository Layout & Glossary

CoreBase DevFlow kit source structure and shared terminology.

## CoreBase DevFlow source repository structure

```text
corebase-devflow/
├── README.md                 # User entry point
├── QUICKSTART.md             # Installation and first skill
├── bootstrap.sh              # Download the kit and forward installer arguments
├── AGENTS.md                 # Guidance for working on the kit
├── install.sh                # Shell wrapper for installer
├── pyproject.toml            # Python 3.9+ stdlib-only metadata (zero dependencies)
├── docs/                     # Maintainer documents, grouped by plain category names
│   ├── evaluation/       # Outcome comparisons and evidence limits

│   ├── examples/         # Worked scenarios
│   ├── engineering/      # Kit contribution and release

│   ├── guides/           # Adopter onboarding, setup, workflows, CLI cookbook, context, pilot
│   ├── reference/        # Skills catalog, CLI & API, artifacts & adopter layout, repo layout
│   ├── specs/            # Maintainer product/requirements, architecture, system design
│   └── visualizations/   # Topic-grouped PNG diagrams (`01-product/` .. `07-quality-and-governance/`)
├── evals/skills/         # 16 behavioral skill evaluation specs
├── skills/               # 16 canonical SKILL.md bundles
├── shared/               # Canonical multi-skill policies (`policies/`) and schemas (`schemas/`)
├── website/              # VitePress site and documentation sync script
├── workspace-assets/     # Installed project-owned foundations
├── runtime/              # Pure-stdlib devflow_runtime package and POSIX/Windows launchers
├── tests/                # Zero-dependency unit, integration, and security fuzz suites
└── tools/                # Maintainer installer, offline assessment, skill eval runner, and pilot comparator
```

`docs/` here is **kit documentation** (never installed into adopter projects); each adopter project separately owns its own `docs/`. Historical release records, maturity scores and internal work backlogs are not bundled as active reference documents. Preserve history in version control, not duplicated active files. See [artifacts & adopter layout](artifacts.md).

The authoritative starter contents are the mapped top-level Markdown files in `workspace-assets/project-foundation/`, mapped to installed paths and maintenance owners by `PROJECT_DOCUMENTS` in `runtime/devflow_runtime/common.py`. With `--init`, root `AGENTS.md` is copied verbatim as the project-owned engineering instruction file when absent. Skill `templates/` supply deliverable structures for manually invoked work; they are not a second default documentation set. Link validation checks foundation links in their installed layout.

---

## Glossary

| Term | Meaning |
|---|---|
| Skill | A host-consumed Markdown instruction bundle with one scoped responsibility |
| Host | External AI coding product that supplies model/context/files/tools/permissions |
| Shared contract | Common, normative naming/evidence/handoff rule for DevFlow skills |
| Adopter project | Repository where skills are installed and project artifacts are generated |
| Managed asset | Installed kit skill/shared file tracked by SHA-256 ownership manifest |
| Scaffold | Missing project-owned starter file created without overwriting existing content |
| Artifact | Durable project work product with an identifiable owner and source references |
| Work ID | Stable identifier connecting requirements, scenarios, tasks and evidence; independent of milestone membership (for example FEAT-001, BUG-001, EN-001); preserve existing IDs |
| Milestone | Optional coordination record that references standalone work paths and dependencies without owning their folders |
| Release readiness | Independent assessment of intended release scope, not milestone completion or approval |
| Acceptance criterion (AC) | Observable required behavior for the work item |
| Test scenario | Planned positive/negative case; not executed evidence |
| Evidence | Observed command/CI result with source revision and reproducible reference |
| Handoff | Recorded inputs, outputs, state, blockers and next skill |
| Stale | Evidence or artifact requires reassessment after its source changed |
| Reviewer approval | Authorized decision made outside DevFlow skill text |

State dimensions and compatibility aliases are defined once in [engineering integrity](../../shared/policies/engineering-integrity.md) and [task workflow](../../shared/policies/task-workflow.md). Document progress, implementation progress, verification, source freshness, executed checks and human approval are separate. REVIEWED does not establish acceptance, and STALE does not mean SUPERSEDED.
