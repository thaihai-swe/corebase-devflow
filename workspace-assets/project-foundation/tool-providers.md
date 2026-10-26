---
providers:
  review:
    active: none
    mode: optional
  code-intelligence:
    active: none
    mode: optional
  mcp:
    active: none
    mode: optional
---

# Tool Providers and MCP Integration

CoreBase DevFlow routes specialized developer assistance through optional repository-local tool providers and Model Context Protocol (MCP) servers. The DevFlow installer does not install, authenticate, or execute external tools by default. Adopters explicitly configure and enable providers. Providers remain disabled (`active: none`) and non-blocking (`mode: optional`) by default.

---

## 1. Why Providers are Opt-In by Default

- **Zero Hard Dependencies**: CoreBase DevFlow requires only Python 3.9+ and standard Unix tools. It operates offline without requiring npm, global node binaries, external provider accounts, or network API keys.
- **Independent Verification**: DevFlow quality gates (`quality-verify`, `run-check`) verify project-confirmed commands and test evidence independently. External tool providers augment, but do not replace, reproducible verification.
- **Adopter Governance**: Projects explicitly control when and how external analysis binaries or MCP servers interact with repository files.

---

## 2. Configuration Schema

Configure active providers and execution modes in this file's frontmatter:

- `providers.<category>.active`:
  - `review`: `open-code-review` or `none` (default: `none`)
  - `code-intelligence`: `gitnexus`, `ruff`, or `none` (default: `none`)
  - `mcp`: `codebase-memory-mcp` or `none` (default: `none`)
- `providers.<category>.mode`:
  - `optional` (default): Missing or unavailable executables report `DEFERRED` without breaking gates or workflows.
  - `required`: Missing or failed provider commands report `FAILED` and halt execution.

All supported providers, executable commands, and action mappings are declared in `shared/tool-providers-registry.json`.

---

## 3. Provider Catalog and Capability Guides

Detailed setup, prerequisite, and tool mapping guides:

1. **Review Provider**:
   - `docs/00-project/providers/open-code-review.md` (`ocr`)
2. **Code Intelligence Provider**:
   - `docs/00-project/providers/gitnexus.md` (`gitnexus`)
3. **Model Context Protocol (MCP) Provider**:
   - `docs/00-project/providers/codebase-memory-mcp.md` (`codebase-memory-mcp`)

---

## 4. CLI Provider Commands

```bash
# List all registered providers and current active configuration
python3 -m specharness provider-list --root .

# Verify binary availability and health for a provider
python3 -m specharness provider-check --root . --provider open-code-review

# Execute a declared action (e.g. index codebase via MCP provider)
python3 -m specharness provider-run --root . --provider codebase-memory-mcp --action index
```
