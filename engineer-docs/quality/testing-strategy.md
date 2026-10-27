# Testing and Acceptance Strategy

This document defines the testing pyramid, acceptance evidence criteria by scope, executed check semantics, and current packaging verification.

---

## 1. Testing Pyramid

1. **Unit & Contract**: ID validation, malformed input rejection, state machine illegal edge rejection, required-source budget completeness, dependency cycle detection, gate truth table, and path escape (`within()`) checks.
2. **Integration**: Source registration → context compile → check execution → gate evaluation → invalidation propagation → recheck.
3. **Security**: Untrusted file inputs, malicious argv commands, symlink/path traversal, unauthenticated review records, and denial-of-service.
4. **End-to-End**: Real target repository installation with supported coding hosts, real check execution, and independent CI validation.
5. **Release**: Clean repository installation, manifest checksum validation, rollback recovery, and cross-platform verification.

---

## 2. Acceptance Criteria by Scope

| Scope | Minimum Required Evidence | Gate Condition |
|---|---|---|
| **Feature (`FEAT-XXX`)** | Approved behavior specification, all declared unit/contract checks executed with exit code 0, and current source digests recorded. | `gate(FEAT-XXX) == PASS` |
| **Development Step (`MXX-SXX`)** | All mandatory feature outcomes plus step-specific integration test results. | `gate(MXX-SXX) == PASS` |
| **Milestone (`MXX`)** | Prerequisite milestones accepted, multi-step integrated tests executed, security checks completed, and tech lead review recorded. | Integrated milestone verification |
| **Release Candidate** | Validated host installation plans, clean archive packaging, security review sign-off, and independent CI run evidence. | `release-readiness.md` signed off |

---

## 3. Acceptance Semantics

- **`PASS`**: Executed and observed checks completed successfully (exit code 0).
- **`FAIL`**: Executed check failed (nonzero exit code or assertion failure).
- **`NOT_RUN`**: Scaffolds or planned tests that have not yet been executed.
- **`BLOCKED`**: Missing prerequisite tasks, unrecorded reviews, or stale/invalidated dependencies.
- **`DEFERRED`**: Documented but unsatisfied requirement; cannot satisfy a release gate without an authorized waiver.

> [!WARNING]
> `engine.gate` verifies declared checks and registered source digests. It does not automatically derive all needed tests from a PRD. Acceptance reports must explicitly disclose declared test coverage and identified gaps.

---

## 4. Verification Evidence

The shared-state compatibility suite covers legacy imports, unknown JSON field preservation, path containment, existing context, artifact, review, knowledge, session, invocation, and workflow records, and execution of the installed launcher without the source checkout. It does not replace the broader unit, integration, security, host, or release checks listed above.

Run the focused suite with `python3 -B -m unittest discover -s tests -q`. Executed results for the local packaging candidate are maintained in [Release validation evidence](../release-operations/release-evidence.md).
