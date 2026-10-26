# Component technical design index

- [skills-system](./skills-system.md) — `registry.py, skill_installer.py and skills/`
- [context-engineering](./context-engineering.md) — `context_engine.py, session.py and engine.context`
- [workflow-and-state](./workflow-and-state.md) — `workflow.py, governance.py and engine.gate/accept`
- [artifact-and-traceability](./artifact-and-traceability.md) — `engine.add_task/add_source/link/invalidate`
- [verification-and-approvals](./verification-and-approvals.md) — `engine.evidence/run_check/gate, assurance.approve/audit`
- [knowledge-management](./knowledge-management.md) — `knowledge_engine.py and session.py`
- [persistence-and-recovery](./persistence-and-recovery.md) — `engine.locked/load/save`
- [host-integration](./host-integration.md) — `host.py, registry.py and skill_installer.py`

Implementation descriptions reflect local source inspected for this release; limitations are first-class contract facts.
