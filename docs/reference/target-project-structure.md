# Target project structure — artifact-first work

This is the recommended default, not an instruction to rearrange existing source trees. Installation creates missing project knowledge starters and an empty `artifacts/` root. It does not create milestones, work folders, or placeholder stage records. Each skill requires a separate explicit user invocation.

```text
target-project/
├── AGENTS.md
├── .agents/skills/                 # Codex when selected
├── .claude/skills/                 # Claude when selected
├── .corebase-devflow/              # Managed utility runtime
├── docs/                          # Stable project knowledge
│   ├── README.md
│   ├── project/
│   ├── product/
│   ├── requirements/              # Project-wide baseline, when applicable
│   ├── architecture/
│   ├── design/                    # Shared design, not per-work records
│   └── delivery/                  # Optional roadmap
├── artifacts/
│   ├── FEAT-001-session-timeout/   # {work-id-and-name}; standalone
│   │   ├── requirements.md
│   │   ├── technical-design.md
│   │   ├── test-specification.md
│   │   ├── implementation-tasks.md
│   │   ├── implementation-record.md
│   │   ├── verification-report.md
│   │   └── evidence/              # Optional actual logs or evidence links
│   ├── milestones/                # Optional coordination, created on demand
│   │   └── M1-core-runtime/
│   │       ├── milestone-plan.md
│   │       ├── milestone-requirements.md  # Only when needed
│   │       └── milestone-verification.md
│   └── releases/                  # Independent of milestones
│       └── R1-first-release/
│           └── release-readiness.md
├── src/                           # Existing application layout, if any
└── tests/                         # Existing application layout, if any
```

The tree shows possible outputs, not files to scaffold in advance. Use independent IDs such as `FEAT-001`, `BUG-001`, and `EN-001`; preserve established project IDs, including IDs that use an older convention. Adding or changing milestone membership does not rename the work ID or move its folder.

For standalone work, manually invoke `devflow-engineering-specify` first to create `artifacts/{work-id-and-name}/requirements.md`. Read a project SRS if one exists and applies. Do not invent a project-wide SRS, roadmap, or milestone as a prerequisite. Select the shortest safe flow from the applicable requirements, risks, and existing evidence.

Milestone plans reference canonical work paths and dependencies. They do not own work folders or duplicate work requirements. A milestone-specific requirements record is optional; a project-wide requirements baseline remains in `docs/requirements/` when applicable. Milestone verification assesses the selected scope and integration evidence. Release readiness is a separate assessment in `artifacts/releases/{release-id-and-name}/release-readiness.md`; it can reference work and milestone reports without requiring a milestone.

Existing root `milestones/`, legacy `development-steps/`, and existing `artifacts/` content remain project-owned and unchanged by installation. Existing artifact content is not inherently legacy. Reconcile conflicting sources explicitly; move or archive records only with owner-approved migration. See the [migration guide](../user-guide/migration-to-milestone-features.md).
