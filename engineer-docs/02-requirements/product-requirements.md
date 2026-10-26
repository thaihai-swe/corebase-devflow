# Product requirements baseline (proposed / tested distinction)

| ID | Requirement | Current evidence |
|---|---|---|
| PR-001 | Discover 16 named engineering skills with skill instructions and supporting materials | `skills/` and `registry.py`; unit tests |
| PR-002 | Register tasks and authoritative sources with stable IDs and digests | `engine.py:add_task/add_source` |
| PR-003 | Assemble context without silently truncating mandatory registered sources | `context_engine.py:assemble`; tested baseline |
| PR-004 | Identify changed required sources and session context deltas | `context_engine.py`, `session.py` |
| PR-005 | Reject illegal local state transitions and require source-scoped review records for approval states | `workflow.py:transition` |
| PR-006 | Record typed artifact links and reject dependency cycles | `engine.py:link` |
| PR-007 | Propagate explicit change invalidation to dependent work items | `engine.py:invalidate` |
| PR-008 | Require locally verified check evidence for `gate()` to pass | `engine.py:run_check/gate` |
| PR-009 | Persist local project state and handle concurrent POSIX writers safely | `engine.py:locked/save` |
| PR-010 | Govern sourced knowledge entries | `knowledge_engine.py` |
| PR-011 | Safely install owned skill files without overwriting adopter edits | `skill_installer.py`; tests |
| PR-012 | Support verified real-host installation and invocation | **Not demonstrated** |
| PR-013 | Authenticate approvals and isolate untrusted check execution | **Not implemented** |
| PR-014 | Prove repeatable end-to-end delivery across real projects | **Local smoke only** |

A claim of meeting PR-001..011 is limited by the coverage of the tests and the documented boundaries. PR-012..014 are release blockers for unattended production trust.
