> **Reference status:** This document preserves the previous design and workflow detail. The old context compiler and engineering harness are removed. Commands and machine-enforcement descriptions for those components are not current instructions. Provider catalogs and engineering methods remain part of the workflow. See [current documentation status](../README.md).

# Release Readiness and Operational Governance

**Current Release Decision**: **NO-GO for general/unattended production use**; **GO for supervised, isolated pilot evaluation only.**

---

## 1. Release Gate Criteria

| Gate | Current Status | Evidence / Notes |
|---|---|---|
| **Clean Distribution** | NOT_RUN | Archive packaging verification is excluded from this runtime upgrade |
| **Documentation Integrity** | Local checks | Runtime references and skill/template contracts have executable checks; see validation evidence |
| **Local Unit & Contract Tests** | Local checks | The current suite runs on local Python 3.9.6. Python 3.13 and remote CI results are not established. |
| **Local Harness Smoke Run** | Fixture coverage | Six-stage delivery fixtures run actual local checks. A real host delivery pilot remains NOT_RUN. |
| **Adversarial / Fuzz Testing** | INCOMPLETE | Negative input and hostile argv tests need formal expansion |
| **Live Host Invocation** | NOT_RUN | Codex, Claude Code, and Cursor live plugin execution not attested |
| **Authenticated Approvals** | NOT_IMPLEMENTED | Approvals rely on descriptive strings; no cryptographic IdP binding |
| **Signed CI Attestations** | NOT_IMPLEMENTED | Local CLI runner captures output; no remote cryptographic attestations |
| **Crash & Recovery Envelopes** | INCOMPLETE | Atomic `os.replace` verified; formal power-loss injection pending |
| **Cross-Platform Compatibility** | INCOMPLETE | Local macOS checks only; Linux and remote CI results remain unverified. Windows locking is unsupported. |

---

## 2. Compatibility Matrix

| Environment / Platform | Support Status | Current Evidence |
|---|---|---|
| **Python 3.9+ (POSIX / macOS / Linux)** | Declared minimum; matrix unverified | Current local evidence is Python 3.9.6 on macOS. The configured CI matrix has not been observed in this session. |
| **Windows OS** | Unsupported | Uses POSIX advisory locking (`fcntl.flock`); requires POSIX compatibility layer |
| **Codex (`.agents`)** | Destination Planned | Directory planning implemented; live agent invocation uncertified |
| **Claude Code (`.claude`)** | Destination Planned | Directory planning implemented; live agent invocation uncertified |
| **Cursor (`.cursor`)** | Destination Planned | Directory planning implemented; live agent invocation uncertified |
| **Hosted CI / Remote Runners** | Advisory | Not cryptographically attested; advisory signals only |

---

## 3. Release Process Checklist

1. **Commit Inventory**: Select release commit; confirm git working tree is clean.
2. **Execute verification**: Run the unit suite, execute the empirical benchmark suite (`python3 -m specharness bench`), and verify task gates with declared local and provider checks. Record all check outputs and provenance metadata.
3. **Verify Documentation**: Run `python3 -B tools/check_contracts.py` to check local document links and packaged skill references.
4. **Clean Packaging**: Generate distributable tarball/zip excluding git history, temporary files, OS metadata, and `.devflow/project.json`.
5. **Install & Upgrade Test**: Perform fresh installation in a clean test project (`install.sh --dry-run` then `--apply`).
6. **Sign-off**: Authorize release publication only when all mandatory release gates evaluate to `PASS`.

---

## 4. Maintenance and Operational Runbook

- **Upstream Source Changes**: Update the authoritative document, refresh source registration with `source`, run `invalidate --source <path>`, and rerun impacted checks.
- **Skill Additions**: Maintain 16-skill taxonomy boundaries. Ensure new skills provide `SKILL.md`, `references/`, and `templates/`, and register in `specharness/routes.py`.
- **Harness Upgrades**: Use `--dry-run` before updating installed assets. Installer protects user modifications via SHA-256 manifests.
- **State Recovery**: If `.devflow/project.json` is corrupted, inspect `.devflow/install-backups/`, release any stale `.devflow/.write.lock`, restore backup, and re-run `gate` and `audit`.
- **Production Gatekeeping**: DevFlow local gates are advisory; production deployments must remain controlled by independent repository CI and code reviews.

See also: [Release validation evidence](release-evidence.md) and [Milestone maturity plan](milestone-maturity-plan.md).

## Runtime upgrade boundary

Installation, upgrade, migration, and packaging verification are excluded from this runtime upgrade. The general release checklist above remains a future release obligation. No release approval, authenticated identity, sandbox boundary, or successful remote CI run is established by local runtime tests.
