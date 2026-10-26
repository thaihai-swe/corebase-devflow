# Compatibility matrix

| Environment | Status | Evidence |
|---|---|---|
| Python 3.13, local Linux/POSIX | Tested locally | 36 tests and benchmark |
| Python 3.11–3.12 | Intended by product requirement | Not executed in this packaging environment |
| Windows | Unsupported/unverified for current `fcntl` import | No compatibility validation |
| Claude Code | Planned host path | `host.plan` only, no live test |
| Codex | Planned host path | `host.plan` only, no live test |
| Cursor | Planned host path | `host.plan` only, no live test |
| Hosted CI | Not attested | No signed CI integration |

No listed planned host should be advertised as validated before a real environment test.
