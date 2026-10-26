# Target project document and artifact layout

DevFlow installation creates `AGENTS.md` from the DevFlow repository, `docs/` for product, architecture and planning, and `artifacts/` for individual engineering delivery records. Existing `AGENTS.md` and project documents are never overwritten.

```text
project/
├── AGENTS.md
├── docs/
│   ├── 01-product/
│   ├── 02-requirements/
│   ├── 03-architecture/
│   └── 05-delivery/development-steps/
│       └── M01-core-task-management/
│           └── M01-S01-task-records.md
└── artifacts/
    └── M01-S01-task-records/
        ├── feature-specification.md
        ├── technical-design.md
        ├── test-specification.md
        ├── implementation-tasks.md
        ├── implementation-record.md
        └── verification-report.md
```

Standalone features use `artifacts/FEAT-001/` without any milestone. No `DOCUMENTATION_MANIFEST.md` is generated.

A **milestone** states a delivery outcome; a **development step** states the scoped work package that achieves part of the milestone; an **implementation backlog** consists of actionable tasks needed to complete that step or standalone feature.
