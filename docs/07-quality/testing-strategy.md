# Test strategy

## Pyramid

1. **Unit/contract:** IDs, input validation, invalid transition rejection, context completeness, graph cycles, gate truth table and path safety.
2. **Integration:** source registration → compile → check → gate → invalidation → recheck. Include stale review and concurrency cases.
3. **Security:** malicious file content, arbitrary argv, symlink/path escape, secrets, self-declared reviewers and denial-of-service.
4. **End-to-end:** use a real target repository with a supported AI host and independent code review/CI, not just a scripted smoke fixture.
5. **Release:** fresh install in supported platforms; rollback, recovered state and compatibility.

## Executed checks in this packaging exercise

Run `python -m unittest discover -s tests -q` and `python -m specharness benchmark` from repository root. The actual results are recorded in [validation report](validation-report.md).

## Acceptance semantics

`PASS`: executed and observed checks passed; `FAIL`: executed and observed failures; `NOT_RUN`: not executed; `BLOCKED`: missing prerequisites / stale evidence; `DEFERRED`: documented but not satisfied. Do not convert status `DEFERRED` into production acceptance unless an authorized external waiver process exists.
