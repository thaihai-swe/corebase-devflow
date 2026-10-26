# Component ownership and dependencies

`__main__.py` dispatches to modules; `engine.py` is the shared filesystem/persistence and task primitives. `context_engine.py` and `session.py` depend on read-only task/source state. `workflow.py` calls `gate()` when accepting. `assurance.py` records reviewer statements and runs audits against gates. `knowledge_engine.py` stores sourced findings. `registry.py` resolves local skills, while `skill_installer.py` copies files conservatively.

## Dependency direction

Skills never enforce security. Module functions must validate their own input. Most state-changing APIs call `engine.locked`, and persist with `engine.save`. `host.py` currently produces a **plan only**, with no authenticated host plug-in execution.

## Deliberate tradeoffs

- JSON local state instead of database: easy to inspect, but write contention and multi-user access are limited.
- Character budget rather than tokenizer-aware counts: deterministic but coarse.
- Manual source registration and explicit impact links: auditable, but incomplete if links are omitted.
- Local check runner: reproducible under an appropriate trusted shell environment, not isolated against hostile code.
