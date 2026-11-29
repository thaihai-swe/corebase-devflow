# CoreBase DevFlow quickstart

Install the kit into an existing project with Python 3.9 or later.

```bash
bash /path/to/corebase-devflow/install.sh --target /path/to/project --host codex
cd /path/to/project
export PATH="$(pwd)/.corebase-devflow/bin:$PATH"
corebase-devflow doctor
corebase-devflow workflow init-work --type BUG --slug token-expiry
```

For Claude Code, install with `--host claude`. In Codex, open the adopter project and select `$devflow-engineering-specify`. In Claude Code, use `/devflow-engineering-specify`. If the skill is missing, reopen the host in the adopter project and check the [installation & setup guide](docs/guides/installation-and-setup.md).

Give the skill the work ID returned by `workflow init-work`, the observed defect, and the expected behavior. Ask it to write measurable acceptance criteria in the work item's `requirements.md`. Invoke each subsequent skill separately.

Continue with the [onboarding guide](docs/guides/onboarding.md) or [workflow playbook](docs/guides/workflows.md). See the [documentation index](docs/README.md) for reference and maintainer specifications.
