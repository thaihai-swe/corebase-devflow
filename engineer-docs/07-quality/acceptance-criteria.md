# Acceptance and traceability criteria

| Scope | Minimum evidence |
|---|---|
| Feature | Approved behavior (human-reviewed), required tests actually executed, current source references |
| Development step | All mandatory feature outcomes plus step-specific integration checks |
| Milestone | Prerequisite milestones accepted, integration/regression/security checks, accountable review |
| Release | Validated supported hosts, security, rollback and reproducible clean install, independently reviewed CI |

## Current implementation versus desired policy

`engine.gate` checks declared tasks/checks and trusted local execution flags; it does **not** dynamically derive every needed check from an SRS, prove every requirement mapped to a test, or authenticate human approvals. Consequently acceptance reports must state declared coverage and identified omissions explicitly.
