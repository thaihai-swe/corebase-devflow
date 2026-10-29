# Diagram: context-evidence-flow (host-assisted, no compiler or automatic gate)

```mermaid
flowchart TD
  Goal[Selected work scope] --> Sources[Select required canonical sources]
  Sources --> Fresh{Sources present and current?}
  Fresh -->|No| Gap[Mark unknown or blocked and request review]
  Fresh -->|Yes| Host[Host loads relevant skill and context]
  Host --> Artifact[Edit authorized artifact or code]
  Artifact --> Checks[Host/CI executes selected checks]
  Checks --> Evidence[Record actual command revision exit code and logs]
  Evidence --> Reviewer[Authorized reviewer decides gate]
  Change[Upstream source changed] --> Impact[Manually trace dependencies and flag stale evidence]
  Impact --> Sources
```
