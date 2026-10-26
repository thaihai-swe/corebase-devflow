# Integrating into a project

1. Choose a separate, version-controlled project; do not mix SpecHarness library files with target application code by accident.
2. Run `init` once against the target root.
3. Register authoritative project requirements and architecture source documents; classify externally retrieved text as untrusted.
4. Create milestone/step/feature work items with actual dependency IDs and required checks.
5. Call `compile` for a selected skill; stop on `CONTEXT_INCOMPLETE`.
6. Invoke the intended AI-host skill using the host's supported skill discovery mechanism.
7. Review generated specifications and code; run actual tests with appropriate isolation.
8. Use gates/audit as *additional* signals; keep repository CI and code review authoritative for deploys.

## Important integration boundary

`host-plan` provides only suggested destination directories. Current source does not prove any real AI coding host can discover or execute these skills end-to-end.
