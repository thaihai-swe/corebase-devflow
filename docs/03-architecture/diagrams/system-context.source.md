# Diagram: system-context

```mermaid
flowchart TB
  Dev[Developer / Reviewer] --> Host[AI Coding Host]
  Host --> Skills[SpecHarness Skills]
  Host --> CLI[SpecHarness Local Python CLI]
  CLI --> Repo[(Target Project Repository)]
  Skills --> Docs[Requirements / Architecture / Tests]
  CLI --> State[(.specharness/project.json)]
  Host --> Tools[Host Shell / Git / CI Permissions]
  Tools --> Repo
```
