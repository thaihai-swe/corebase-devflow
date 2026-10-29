> **Reference status:** This document preserves the previous design and workflow detail. The old context compiler and engineering harness are removed. Commands and machine-enforcement descriptions for those components are not current instructions. Provider catalogs and engineering methods remain part of the workflow. See [current documentation status](../../README.md).

# Diagram: system-context

```mermaid
flowchart TB
  Dev[Developer / Reviewer] --> Host[AI Coding Host]
  Host --> Skills[DevFlow Skills]
  Host --> CLI[DevFlow Local Python CLI]
  CLI --> Repo[(Target Project Repository)]
  Skills --> Docs[Requirements / Architecture / Tests]
  CLI --> State[(.devflow/project.json)]
  Host --> Tools[Host Shell / Git / CI Permissions]
  Tools --> Repo
```
