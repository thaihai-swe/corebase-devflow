# Provider: gitnexus

- **Repository**: https://github.com/abhigyanpatwari/GitNexus
- **Package**: `gitnexus`
- **Binary**: `gitnexus`
- **Category**: `code-intelligence`

`gitnexus` provides graph-based code intelligence, symbol exploration, blast radius analysis, and execution flow tracing. It runs locally against git repositories.

---

## 1. Prerequisites and Installation

```bash
npm install -g gitnexus
gitnexus analyze && gitnexus setup
```

---

## 2. DevFlow Activation

Enable the provider in `docs/project/tool-providers.md`:

```yaml
providers:
  code-intelligence:
    active: gitnexus
    mode: optional
```

---

## 3. Capability Intent Mapping

| Intent | Tool Action | Purpose |
| :--- | :--- | :--- |
| **Concept Exploration** | `gitnexus_query({query: "concept"})` | Search symbols and semantic concepts |
| **Symbol Context** | `gitnexus_context({name: "symbol"})` | Inspect definition and relationships |
| **Upstream Impact** | `gitnexus_impact({target: "symbol", direction: "upstream"})` | Trace callers and dependents |
| **Downstream Impact** | `gitnexus_impact({target: "symbol", direction: "downstream"})` | Trace dependencies and callees |
| **Detect Changes** | `gitnexus_detect_changes()` | Detect modified symbols in current working tree |
| **Safe Rename** | `gitnexus_rename({from: "old", to: "new"})` | Analyze all reference sites before refactor |

---

## 4. Usage

```bash
# Check whether the provider executable is available
./.corebase-devflow/bin/corebase-devflow providers check --root . --provider gitnexus

# Refresh code graph index
./.corebase-devflow/bin/corebase-devflow providers run --root . --provider gitnexus --action refresh --trust-project-registry
```

## Execution boundary

The provider utility runs through the shared installed launcher; source-kit maintainers can also use `tools/providers.py`. It checks executable availability, not provider health or API compatibility. Select a provider in the project frontmatter before running it. Review registry commands, acknowledge that review with `--trust-project-registry`, and obtain host permission before execution; commands are not sandboxed. Current third-party compatibility is [UNKNOWN] until tested. Host-native integration can be used instead.
