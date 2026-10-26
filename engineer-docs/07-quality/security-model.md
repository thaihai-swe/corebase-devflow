# Security model and threat analysis

## Assets

Source code, credentials reachable by the caller, project state, approvals, private project requirements, and test evidence.

## Primary threats / mitigations / missing controls

| Threat | Current safeguard | Remaining exposure |
|---|---|---|
| Prompt injection in a project file | Trust label and explicit context sources | AI host can still obey malicious instructions; isolation/policy required |
| Forged review identity | Stage/role/rationale recorded | No authentication; do not rely on for regulated approval |
| False PASS supplied by AI | `evidence()` marks external claims unverified; gate rejects | Local commands may be misleading or compromised |
| Malicious check argv | Argument-vector execution with `shell=False` | Runs with caller privileges; no sandbox |
| Path traversal | Relative `within()` resolution | Filesystem race/symlink handling not hardened for malicious shared roots |
| Stale test snapshot | Registered required source hashes checked | Unregistered code/CI environment may change |
| Concurrent writers | POSIX advisory lock and atomic state replacement | No hostile process protection or Windows parity |
| Data exfiltration via context | Required/optional source selection | No automatic secrets redaction or external-provider controls |

**Pilot policy:** run in an isolated disposable workspace with limited credentials; execute only reviewed tests; require independent human and CI enforcement before deployments.
