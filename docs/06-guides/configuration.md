# Configuration reference

There is currently no comprehensive typed configuration resolver. Local settings are supplied as CLI arguments and entries in `.specharness/project.json`.

| Field | Origin | Notes |
|---|---|---|
| `schema` | initialized JSON | State schema marker (currently 2) |
| `tasks` | `task` command | Scope, checks, prerequisites, state, accepted flag |
| `sources` | `source` command | Relative paths, trust class, SHA-256, required task IDs |
| `evidence` | evidence/check runner | Trust and verification status vary by origin |
| `links` | `link` command | Typed relationships |
| `approvals` | `approve` command | Self-declared identity and source snapshots |
| context budget | `compile`/`delta` CLI | **Characters**, default 20,000; not model tokens |

Source trust classes: `authoritative_project`, `trusted_configuration`, `source_code`, `untrusted_external`. These are user-provided labels, not cryptographically verified identities. Do not place secrets into AI context indiscriminately.
