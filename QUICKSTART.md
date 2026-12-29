# CoreBase DevFlow quickstart

Install the engineering kit with Bash and Python 3.9+. From the target project:

```bash
curl -fsSL https://thaihai-swe.github.io/corebase-devflow/downloads/bootstrap.sh | bash -s -- --target .
```

By default the installer adds skills and `.corebase-devflow/`, creates missing project starters (`AGENTS.md` and `docs/`) with `--docs foundation` (15 documents) on first install. Choose `--docs applicable --topic design` to add design starters or `--docs full` for all 26 documents. The installer initializes `artifacts/{work,milestones,releases,archive}/` as empty directories. Work records are created only as needed. Existing project files are preserved. Product guides and visualizations stay on the [website](https://thaihai-swe.github.io/corebase-devflow/). See [installation and integrity checks](docs/guides/installation-and-setup.md) for a reviewed installation.

Alternatively, from a local checkout:

```bash
bash /path/to/corebase-devflow/install.sh --target /path/to/project
```

In a terminal, choose an operation, coding host and project documents by number. Press Enter for a marked default, then type `y` to confirm changes. Type `q` to cancel. For scripts, pass `--non-interactive` or explicit installer options.

Code-change verification uses **OpenCodeReview delegation** with your coding host’s model. You can install or update the CLI globally via npm, use an existing executable, or skip setup; skipping leaves that review blocked but other work usable. Scripts can opt in with `--install-ocr`. No separate OCR API key is needed. See [OCR setup](docs/guides/installation-and-setup.md#opencodereview-delegation-setup).

## Start using DevFlow (skills only — no manual CLI required)

Open the target project in your host. Choose a skill explicitly using `$devflow-*` in Codex, `/devflow-*` in Claude Code or OpenCode’s skill interface. The local launcher is `./.corebase-devflow/bin/corebase-devflow`; no global install is needed.

Choose the row that matches what you need now. These are alternatives, not a sequence.

| Goal | Start with | Example request |
|---|---|---|
| Understand an existing repository | `devflow-product-discover` | “Inventory only. Show where retries are configured, cite the sources, and identify missing information. Do not write files.” |
| Deliver a change | `devflow-engineering-specify` | “Specify one retry for a timeout. Preserve the public interface and never retry a rejected payment. Write measurable acceptance criteria.” |
| Resume work | Ask for status in chat | “Inspect FEAT-001 without writing. What changed, what needs verification, and what decision or authorization is missing?” |

For an unexplained failure, choose `devflow-engineering-investigate` and provide the symptom and a failing example before specifying a fix. For a bounded change, name existing tests and in-scope files. A failed review needs explicit rework permission; a blocked review needs its missing evidence or prerequisite. See [adaptive work](docs/guides/adaptive-work.md).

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
