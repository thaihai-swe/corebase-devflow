# Guidelines for contributors

- Keep one owner for each contract. A `SKILL.md` expresses procedure; executable guards live in Python.
- Changes to a public API require an updated technical design and a corresponding regression test.
- Use canonical artifact IDs and explicit relationship direction; do not infer proof from generated prose.
- Register required sources before context compilation; never hide mandatory-source omissions.
- Make any new acceptance rule negative-testable (missing checks, stale sources, invalid actor, concurrency).
- Require human review for trust-boundary changes, shell execution, persistence and host interfaces.
- Maintain diagrams as self-contained `*.source.md` Mermaid files; keep diagram IDs stable.
- Avoid duplicate system architecture documents; replace old paths with navigable links and archive historical drafts.
- Do not publish generated evidence as a real CI result without actual execution details.
