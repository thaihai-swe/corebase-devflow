# Provider: open-code-review

- **Repository**: https://github.com/alibaba/open-code-review
- **Package**: `@alibaba-group/open-code-review`
- **Binary**: `ocr`
- **Category**: `code-review`

`open-code-review` (`ocr`) is an optional code review provider for CoreBase DevFlow. DevFlow does not install or enable `ocr` by default. Initial installations keep `providers.code-review.active: none`. The verification skill remains usable without `ocr`; CI and reviewers enforce required checks.

---

## 1. Prerequisites and Installation

### Prerequisites
- Node.js runtime (v18+)
- Git (v2.41+)

### Global Installation
```bash
npm install -g @alibaba-group/open-code-review
ocr --version
```

---

## 2. Operating Modes

### Mode A: Delegation Mode (Zero External OCR API Keys)
The host coding agent conducts code review within its own model context. The `ocr` CLI performs deterministic engineering preparation:
- Changed file discovery and git diff parsing.
- Review rule resolution and grouping.

No external OCR API keys are required for delegation mode:
```bash
ocr delegate preview
ocr delegate rule
```

### Mode B: OCR-Managed Review (External Model)
Configure credentials directly in `ocr`:
```bash
ocr config provider
ocr config model
```

---

## 3. DevFlow Activation

Enable the provider in `.corebase-devflow/config/tool-providers.md`:

```yaml
providers:
  code-review:
    active: open-code-review
    mode: optional   # optional -> DEFERRED if ocr missing; required -> BLOCKED (exit 3)
```

---

## 4. Usage & `devflow-quality-verify` Integration

When `providers.code-review.active: open-code-review` is set, an explicitly authorized `devflow-quality-verify` session may run `ocr` as an advisory evidence step inside **Axis 2 (Risk-First Engineering Review)**:

```bash
# 1. Check whether the provider is active and available in PATH
./.corebase-devflow/bin/corebase-devflow providers check --root . --provider open-code-review

# 2. Recommended (zero external API keys): deterministic diff & rule prep for the host agent
#    Saves a redacted log + SHA-256 under artifacts/work/<work>/evidence/open-code-review-delegate-preview-<unique-id>.log
./.corebase-devflow/bin/corebase-devflow providers run --root . --provider open-code-review \
  --action delegate-preview --work-id FEAT-001 --trust-project-registry

# 3. Optional (external OCR model): run OCR-managed review
./.corebase-devflow/bin/corebase-devflow providers run --root . --provider open-code-review \
  --action run --work-id FEAT-001 --trust-project-registry
```

- **Evidence capture (`--work-id`):** Writes a redacted receipt (command, UTC timestamp, exit code, stdout/stderr, SHA-256) under `artifacts/work/{work-id-and-name}/evidence/` and returns `evidence_path` + `sha256` for citation in `verification-report.md`.
- **Missing binary behavior:** Returns `DEFERRED` (exit `0`) when `mode: optional`, or `BLOCKED` (exit `3`) when `mode: required`. Non-zero tool exit (`FAIL`) and `TIMEOUT` also return exit `3`.
- **Triage & boundary:** Classify findings as `BLOCKER | MAJOR | NIT` in `verification-report.md`. Provider output is advisory engineering evidence—it never replaces executed tests or grants human approval.

## Execution boundary

The provider utility runs through the shared installed launcher (`corebase-devflow providers`). It checks executable availability, not provider health or API compatibility. Select a provider in the project frontmatter before running it. Review registry commands, acknowledge that review with `--trust-project-registry`, and obtain host permission before execution; commands are not sandboxed. Current third-party compatibility is [UNKNOWN] until tested. Host-native integration can be used instead.
