# CoreBase DevFlow quickstart

Install the engineering kit with Bash and Python 3.9+. From the target project:

```bash
curl -fsSL https://thaihai-swe.github.io/corebase-devflow/downloads/bootstrap.sh | bash -s -- --target .
```

By default the installer adds skills and `.corebase-devflow/`, creates missing project starters (`AGENTS.md` and `docs/`) with `--docs foundation` (15 documents) on first install. Choose `--docs applicable --topic design` to add design starters or `--docs full` for all 26 documents. Only engineering work creates `artifacts/`. Existing project files are preserved. Product guides and visualizations stay on the [website](https://thaihai-swe.github.io/corebase-devflow/). See [installation and integrity checks](docs/guides/installation-and-setup.md) for a reviewed installation.

Alternatively, from a local checkout:

```bash
bash /path/to/corebase-devflow/install.sh --target /path/to/project
```

In a terminal, choose an operation, coding host and project documents by number. Press Enter for a marked default, then type `y` to confirm changes. Type `q` to cancel. For scripts, pass `--non-interactive` or explicit installer options.

## Start using DevFlow (skills only — no manual CLI required)

Try one request: “Inspect this existing project and propose only missing essentials” with `devflow-product-discover`, or “Check what changed and resume only the authorized task” with `devflow-development-implement`. See [adaptive work](docs/guides/adaptive-work.md) for small fixes, features and interrupted sessions.

Open the project in your host. Select a `devflow-*` skill using `$devflow-*` in Codex, `/devflow-*` in Claude Code or OpenCode’s skill interface. Skills run `./.corebase-devflow/bin/corebase-devflow` internally on your behalf.

- **New or existing repository:** invoke `devflow-product-discover` to inspect the workspace and reconcile `docs/project/project-profile.md`.
- **Unknown bug or incident:** invoke `devflow-engineering-investigate` with the symptom, stack trace, or incident file path to reproduce and isolate root cause into `investigation.md`.
- **Known bug or feature:** invoke `devflow-engineering-specify` with the objective or defect details to allocate a work ID (`FEAT-001` / `BUG-001`) and write measurable acceptance criteria in `requirements.md`.
- **Resume or check status:** ask in chat for work status or next step; the agent queries the internal runtime without you typing CLI commands.

For a bounded fix, give the expected behavior, the failing example and the files in scope. Reuse existing tests and decisions. For a brownfield change, name the interfaces that must stay compatible. To resume, ask “What did we finish, what still needs verification, and which decision do you need from me?” A failed review needs explicit rework permission; a blocked review needs its missing evidence or prerequisite.

| Developer intent | Use skill |
|---|---|
| Orient / discover codebase | `devflow-product-discover` |
| Brainstorm / define product | `devflow-product-define` |
| Debug / isolate root cause | `devflow-engineering-investigate` |
| Specify behavior & ACs | `devflow-engineering-specify` |
| Design interfaces / tests / tasks | `devflow-engineering-design` / `devflow-engineering-tests` / `devflow-development-tasks` |
| Implement (TDD) | `devflow-development-implement` |
| Review / verify / release | `devflow-quality-verify` / `devflow-quality-release` |

Invoke each subsequent skill separately (never auto-chained). If skills do not appear, reopen the host in the project folder and check the [installation & setup guide](docs/guides/installation-and-setup.md).

Try the [orders workshop](docs/guides/workshop.md) in a temporary project without a live model.

Try [your first workflow](docs/guides/first-workflow.md) or check [host compatibility](docs/guides/hosts/README.md). Continue with the [onboarding guide](docs/guides/onboarding.md) or [workflow playbook](docs/guides/workflows.md). See the [documentation index](docs/README.md) for reference and maintainer specifications.
