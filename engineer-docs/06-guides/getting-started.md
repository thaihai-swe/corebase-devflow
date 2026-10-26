# Getting started (verified local workflow)

Requires Python **3.11+**. Commands below run from extracted DevFlow root; state lives in a separate target directory.

```bash
python -m unittest discover -s tests -v
python -m specharness skills
python -m specharness benchmark
python -m specharness demo --root /tmp/devflow-demo
python -m specharness compile --root /tmp/devflow-demo --task M04-S01 --skill devflow-engineering-specify
```

The `demo` scenario intentionally includes `NOT_RUN` and `BLOCKED` evidence. Its exit code can indicate blocked readiness; that is expected, not a successful completed feature. The benchmark uses a temporary local demonstration and prints a JSON result, not an independently certified production test.

For a real project, start in a disposable clone with reviewed commands and documented data handling. Register only relevant source paths. See [installation](installation.md), [configuration](configuration.md), [CLI](cli-reference.md), and [project integration](project-integration.md).
