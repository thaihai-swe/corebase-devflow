# Diagram: system-context

```mermaid
flowchart TB
  Dev[Developer / Reviewer] --> Host[AI Coding Host]
  Host --> Skills[DevFlow Skills]
  Host --> CLI[DevFlow Local Python CLI]
  CLI --> Repo[(Target Project Repository)]
  Skills --> Docs[Requirements / Architecture / Tests]
  CLI --> State[(.specharness/project.json)]
  Host --> Tools[Host Shell / Git / CI Permissions]
  Tools --> Repo
```
