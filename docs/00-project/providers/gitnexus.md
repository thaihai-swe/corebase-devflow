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

Enable the provider in `docs/00-project/tool-providers.md`:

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
# Check provider health
python3 -m specharness provider-check --root . --provider gitnexus

# Refresh code graph index
python3 -m specharness provider-run --root . --provider gitnexus --action refresh
```
