# Provider: open-code-review

- **Repository**: https://github.com/alibaba/open-code-review
- **Package**: `@alibaba-group/open-code-review`
- **Binary**: `ocr`
- **Category**: `review`

`open-code-review` (`ocr`) is an optional code review provider for CoreBase DevFlow. DevFlow does not install or enable `ocr` by default. Initial installations keep `providers.review.active: none`. DevFlow verification gates operate independently without requiring `ocr` in PATH.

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

Enable the provider in `docs/00-project/tool-providers.md`:

```yaml
providers:
  review:
    active: open-code-review
    mode: optional
```

---

## 4. Usage

```bash
# Check provider health
python3 -m specharness provider-check --root . --provider open-code-review

# Run agent review
python3 -m specharness provider-run --root . --provider open-code-review --action run
```
