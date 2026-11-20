# Provider: open-code-review

- **Repository**: https://github.com/alibaba/open-code-review
- **Package**: `@alibaba-group/open-code-review`
- **Binary**: `ocr`
- **Category**: `review`

`open-code-review` (`ocr`) is an optional code review provider for CoreBase DevFlow. DevFlow does not install or enable `ocr` by default. Initial installations keep `providers.review.active: none`. The verification skill remains usable without `ocr`; CI and reviewers enforce required checks.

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

Enable the provider in `docs/project/tool-providers.md`:

```yaml
providers:
  review:
    active: open-code-review
    mode: optional
```

---

## 4. Usage

```bash
# Check whether the provider executable is available
./.corebase-devflow/bin/corebase-devflow providers check --root . --provider open-code-review

# Run agent review
./.corebase-devflow/bin/corebase-devflow providers run --root . --provider open-code-review --action run --trust-project-registry
```

## Execution boundary

The provider utility runs through the shared installed launcher; source-kit maintainers can also use `tools/providers.py`. It checks executable availability, not provider health or API compatibility. Select a provider in the project frontmatter before running it. Review registry commands, acknowledge that review with `--trust-project-registry`, and obtain host permission before execution; commands are not sandboxed. Current third-party compatibility is [UNKNOWN] until tested. Host-native integration can be used instead.
