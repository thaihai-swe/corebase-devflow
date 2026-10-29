# Acceptance criteria and verification map

**Authority:** [17 active requirement IDs](product-requirements.md). Use [machine-readable ownership mappings](requirements-traceability.json) for the current offline coverage map. Each row describes a concrete check or an explicitly unavailable type of evidence.

| IDs | Positive case | Negative or boundary case | Evidence source |
|---|---|---|---|
| DF-PROD-01 | All sixteen skill packages and links parse | Missing skill, wrong name, missing template/section fails | `tools/check_contracts.py`, `tests/` |
| DF-PROD-02..03 | Documented entry paths and scenario planning | Unscoped request cannot silently become accepted code | Skill review; actual agent outcomes not inferred |
| DF-ART-01 | AC references match test scenarios and owned work ID | Orphan AC, malformed work ID, missing stage detected | `tools/validate_artifacts.py`, `tests/` |
| DF-ART-02..03 | Report separates plan/result/approval; impact recorded | PASS without evidence, superseded source remains stale | Validator fixtures; human evidence review |
| DF-CTX-01, DF-KNOW-01 | Sources and durable finding provenance recorded | Missing/stale source declared, not invented | Skill and template checks; real use unverified |
| DF-INST-01..03 | Fresh install, repeat, validate, uninstall preserve project files | Conflict, unsafe path, malformed manifest block | Installer regression tests |
| DF-VAL-01..02 | Link and artifact structural validators report correctly | Broken link, missing outputs, unknown IDs rejected | Maintainer regression suite |
| DF-PORT-01..02 | Named host paths and stdlib scripts load | Unsupported environment is reported, not assumed | Local path tests; host discovery not assessed |
| DF-SEC-01 | No implicit external execution in install path | Unapproved provider run and unsafe paths rejected | Installer/provider tests and code review |
| DF-REL-01 | Deterministic clean ZIP generated | Cache/OS metadata excluded; input mutation affects checksum | Packaging tests |

**Evidence rule:** a structural pass is not a semantic acceptance or an authorized review. Record test name, environment, revision, expected result, actual result, and remaining gap. `NOT_RUN` is correct when execution was not observed.
