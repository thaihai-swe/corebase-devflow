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
gitnexus analyze --index-only
```

---

## 2. DevFlow Activation

Enable the provider in `.corebase-devflow/config/tool-providers.md`:

```yaml
providers:
  code-intelligence:
    active: gitnexus
    mode: optional
```

---

## 3. DevFlow CLI and host capabilities

Use `status` before relying on an index. With explicit write permission, `index-only` requests indexing without injecting agent instructions. Existing `refresh` and `setup` actions may change project or host configuration. Do not run them as discovery probes.

```bash
corebase-devflow providers run --provider gitnexus --action status --trust-project-registry
corebase-devflow providers run --provider gitnexus --action query --trust-project-registry -- 'order validation'
corebase-devflow providers run --provider gitnexus --action context --trust-project-registry -- validateOrder
corebase-devflow providers run --provider gitnexus --action impact --trust-project-registry -- validateOrder
```

The last three take one positional argument. Query limits processes to 5, context requests 10 results, and upstream impact requests depth 2 and limit 10. Verify version support against the [upstream CLI](https://github.com/abhigyanpatwari/GitNexus/blob/main/gitnexus/src/cli/index.ts). An incomplete graph is not proof of no impact. Confirm call sites and tests against current source.

The following are host MCP examples, not DevFlow provider actions:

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
./.corebase-devflow/bin/corebase-devflow providers run --root . --provider gitnexus --action index-only --trust-project-registry
```

## Execution boundary

The provider utility runs through the shared installed launcher (`corebase-devflow providers`). It checks executable availability, not provider health or API compatibility. Select a provider in the project frontmatter before running it. Review registry commands, acknowledge that review with `--trust-project-registry`, and obtain host permission before execution; commands are not sandboxed. Current third-party compatibility is [UNKNOWN] until tested. Host-native integration can be used instead.
