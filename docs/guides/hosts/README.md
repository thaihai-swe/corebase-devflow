# Host compatibility

Start with [installation](../installation-and-setup.md). Select the project root, not the kit source. A validated layout does not prove host discovery or invocation.

| Host | Selector | Discovery check |
|---|---|---|
| Codex | `codex` | Open `.agents/skills/` and look for `$devflow-product-discover` in the project session. |
| Claude Code | `claude` | Check `.claude/skills/` and explicitly select `/devflow-product-discover`. Manual invocation is intentional. |
| OpenCode | `opencode` | Check `.opencode/skills/` and select `devflow-product-discover` in the skill interface. |
| Copilot, Cursor, Kiro | [Preview layouts](../installation-and-setup.md#preview-host-layouts) | Check the exact client version. Kiro and Kiro CLI share one installation. |

Before adoption, validate with the same selector, reopen the project and confirm the skill can read its procedure. Request a read-only summary of one approved file; compare a cited fact with the original and inspect the diff. Record discovery, invocation and permissions separately. Stop at missing permission rather than broadening access. [Troubleshoot](../troubleshooting.md) if any step fails.
