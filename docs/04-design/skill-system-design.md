# Skill-system design

**Authority:** architecture-independent specification for skill packaging and behavior. The actual instructions are canonical in [`skills/`](../../skills/).

## Package contract

Each of sixteen folders has exactly one `SKILL.md` with matching frontmatter `name`, `references/procedure.md`, `references/quality-checklist.md`, and one `templates/*.md`. Skills follow the common sections: Preconditions and inputs; Procedure; Deliverables; Quality and safety gate; Required entry, exit and resumption checks; Failure and ambiguity handling; Handoff.

## Execution sequence

1. Select by request scope; read the skill entry file.
2. Inspect mandatory project sources and record missing, stale or contradictory inputs.
3. Use `references/procedure.md` to complete only the selected skill's responsibility.
4. Write the owned artifact using the skill's template, preserving established project conventions and IDs.
5. Apply the stage checklist; report blockers and actual evidence status.
6. Handoff work ID, source revision, consumed and produced references, status and next stage.

## Skill responsibility partitions

| Skills | Outputs |
|---|---|
| `product-init`, `product-discover`, `product-define` | Foundation, observed baseline and product requirements |
| `architecture-design`, `architecture-decision` | System architecture and scoped architecture decisions |
| `planning-roadmap`, `planning-milestone` | Roadmap, milestone scope/dependencies |
| `engineering-specify`, `engineering-design`, `engineering-tests` | Feature spec, design, positive/negative test scenarios |
| `development-tasks`, `development-implement` | Implementation tasks and code/evidence record |
| `quality-verify`, `quality-release` | Evidence review and release-readiness recommendation |
| `system-knowledge`, `system-maintain` | Source-linked project memory; separately, DevFlow kit diagnostics |

The `devflow-system-maintain` skill owns **kit maintenance**, not unrequested edits to an adopter's app. There is no automatic invocation router. User/host must select and approve each step. See [skill catalog](../06-user-guide/skill-catalog.md).
