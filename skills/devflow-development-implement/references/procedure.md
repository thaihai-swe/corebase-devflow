# Implementation execution — procedure

## Work method

1. Start with the approved specification and design, test specification, and ordered implementation tasks.
2. Select one ready task. Check its dependencies, current implementation, and expected behavior. For a defect, record the observed failure before editing.
3. Configure the exact check command and input patterns. Include affected code, tests, and configuration; exclude generated outputs.
4. Apply only the selected task change. Add or update its meaningful tests. Preserve existing public behavior outside the approved scope.
5. Execute the declared checks through run-check or the task-scoped provider runner. Record command, run ID, result, and remaining failures.
6. Review the diff for correctness and unnecessary changes. If implementation conflicts with an approved contract, block the task and route it back for review.
7. Record completed and pending task IDs. Use session-checkpoint for progress, blockers, decisions, and the next action. Resume the same invocation while work remains.
8. Write the implementation record with actual execution results. Register the output and exit READY with the quality-verify handoff only when the planned implementation work is reviewable.

## Output contract

Use this skill's template. The runtime validates required headings, artifact ownership, and handoff. It does not assess engineering quality. Preserve canonical source references. Report unknowns and do not fabricate approval or execution.
