# Architecture overview

SpecHarness is a **repo-local engineering assistant support layer**, not a replacement for a coding agent's model loop.

The developer/AI host invokes skills and local CLI commands. Skills provide procedures; the Python package provides local checks and bookkeeping. The authoritative repository holds source code, requirements, design and tests; `.specharness/project.json` holds harness metadata and evidence references.

## Major subsystems

| Subsystem | Runtime owner | Responsibility |
|---|---|---|
| Skills | `skills/`, `registry.py` | Structured prompts, reference material, templates and discovery |
| Context | `context_engine.py`, `session.py` | Source selection, source digests, budget, delta |
| Harness | `engine.py`, `workflow.py`, `governance.py` | Tasks, states, prerequisites, gates, review requirements |
| Traceability | `engine.py` | Edges, cycles and transitive invalidation |
| Assurance | `assurance.py`, `engine.run_check()` | Source-scoped approval records, local check evidence, audit |
| Knowledge | `knowledge_engine.py` | Sourced findings and recall |
| Delivery interface | `__main__.py`, `skill_installer.py`, `host.py` | CLI, file installation, host destination planning |

Read [components](component-architecture.md), [control/data flows](data-and-control-flows.md), [trust boundaries](trust-boundaries.md) and [Mermaid source diagrams](diagrams/README.md).
