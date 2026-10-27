# Release Readiness and Operational Governance

**Current Release Decision**: **NO-GO for general/unattended production use**; **GO for supervised, isolated pilot evaluation only.**

---

## 1. Release Gate Criteria

| Gate | Current Status | Evidence / Notes |
|---|---|---|
| **Clean Distribution** | PASS | Archive clean of `.git`, `__MACOSX`, `.DS_Store`, build caches |
| **Documentation Integrity** | PASS | Aligned with kit implementation; no dead links or competing PRDs |
| **Local Unit & Contract Tests** | PARTIAL | Historical 36-test result is recorded for Python 3.13; a focused 9-test suite passed on 27 October 2026. No Python 3.9 run is recorded. |
| **Local Harness Smoke Run** | NOT_RUN | The former demo smoke scenario was removed; no current release smoke result is recorded. |
| **Adversarial / Fuzz Testing** | INCOMPLETE | Negative input and hostile argv tests need formal expansion |
| **Live Host Invocation** | NOT_RUN | Codex, Claude Code, and Cursor live plugin execution not attested |
| **Authenticated Approvals** | NOT_IMPLEMENTED | Approvals rely on descriptive strings; no cryptographic IdP binding |
| **Signed CI Attestations** | NOT_IMPLEMENTED | Local CLI runner captures output; no remote cryptographic attestations |
| **Crash & Recovery Envelopes** | INCOMPLETE | Atomic `os.replace` verified; formal power-loss injection pending |
| **Cross-Platform Compatibility** | INCOMPLETE | Linux / macOS verified; Windows `fcntl` locking unsupported |

---

## 2. Compatibility Matrix

| Environment / Platform | Support Status | Current Evidence |
|---|---|---|
| **Python 3.9+ (POSIX / macOS / Linux)** | Declared minimum; matrix unverified | Historical test evidence is for Python 3.13. No full version or OS matrix is recorded. |
| **Windows OS** | Unsupported | Uses POSIX advisory locking (`fcntl.flock`); requires POSIX compatibility layer |
| **Codex (`.agents`)** | Destination Planned | Directory planning implemented; live agent invocation uncertified |
| **Claude Code (`.claude`)** | Destination Planned | Directory planning implemented; live agent invocation uncertified |
| **Cursor (`.cursor`)** | Destination Planned | Directory planning implemented; live agent invocation uncertified |
| **Hosted CI / Remote Runners** | Advisory | Not cryptographically attested; advisory signals only |

---

## 3. Release Process Checklist

1. **Commit Inventory**: Select release commit; confirm git working tree is clean.
2. **Execute verification**: Run the unit suite, check `python -m specharness skills`, and verify task gates with declared local and provider checks. Record each result; there is no bundled benchmark smoke scenario.
3. **Verify Documentation**: Run link verification script across `engineer-docs/` to ensure zero broken links.
4. **Clean Packaging**: Generate distributable tarball/zip excluding git history, temporary files, OS metadata, and `.devflow/project.json`.
5. **Install & Upgrade Test**: Perform fresh installation in a clean test project (`install.sh --dry-run` then `--apply`).
6. **Sign-off**: Authorize release publication only when all mandatory release gates evaluate to `PASS`.

---

## 4. Maintenance and Operational Runbook

- **Upstream Source Changes**: Update the authoritative document, refresh source registration with `source`, run `invalidate --source <path>`, and rerun impacted checks.
- **Skill Additions**: Maintain 16-skill taxonomy boundaries. Ensure new skills provide `SKILL.md`, `references/`, and `templates/`, and register in `specharness/registry.py`.
- **Harness Upgrades**: Use `--dry-run` before updating installed assets. Installer protects user modifications via SHA-256 manifests.
- **State Recovery**: If `.devflow/project.json` is corrupted, inspect `.devflow/install-backups/`, release any stale `.devflow/.write.lock`, restore backup, and re-run `gate` and `audit`.
- **Production Gatekeeping**: DevFlow local gates are advisory; production deployments must remain controlled by independent repository CI and code reviews.

See also: [Release validation evidence](release-evidence.md) and [Milestone maturity plan](milestone-maturity-plan.md).
