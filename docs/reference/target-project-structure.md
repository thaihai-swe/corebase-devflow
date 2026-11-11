# Target project structure — vNext (unified milestone features)

This is the **recommended default**, not an instruction to rearrange existing source trees. Only `docs/` and an empty `milestones/` root are scaffolded at installation time; the feature records are created on explicit skill invocation.

```text
target-project/
├── AGENTS.md
├── .agents/skills/                 # Codex when selected
├── .claude/skills/                 # Claude when selected
├── .corebase-devflow/             # Managed utility runtime
├── docs/                          # Stable project knowledge
│   ├── README.md
│   ├── 00-project/
│   ├── 01-product/
│   ├── 02-requirements/
│   ├── 03-architecture/
│   ├── 04-design/
│   └── 05-delivery/milestone-roadmap.md
├── milestones/                    # Unified delivery planning + evidence
│   └── M1-core-runtime/
│       ├── milestone-plan.md
│       ├── milestone-verification.md     # At milestone closure only
│       └── features/
│           └── M1-F01-agent-run-lifecycle/
│               ├── feature.md            # Planning + behavior, section owners
│               ├── technical-design.md
│               ├── test-specification.md
│               ├── implementation-tasks.md
│               ├── implementation-record.md
│               ├── verification-report.md
│               └── evidence/              # When authorized
├── src/                          # Existing application structure, if any
└── tests/                        # Existing application structure, if any
```

Canonical SRS and `MR-*` requirement allocations stay in `docs/02-requirements/`. A milestone plan references its features, and each feature references requirements without copying them. The same feature.md is enriched by the engineering-specify skill. Actual code and tests remain in the application's existing layout.

`type: feature` is the default. Engineering enablers, defects and verification-only deliverables use the same workspace with a different `type` and applicable acceptance checks, not a separate development-step hierarchy.

**Legacy migration:** Previous versions created `development-steps/` and `artifacts/`. Installing vNext does not remove or copy them. Before consolidation, inventory old IDs and approvals, decide which steps map to each milestone feature, and request explicit authorization to migrate documents. Never silently create a new approved feature from prior step evidence.
