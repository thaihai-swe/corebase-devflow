# Getting started

Run from repository root with Python 3.11+:

```bash
python -m unittest discover -s tests -v
python -m specharness skills
python -m specharness benchmark
python -m specharness demo --root /tmp/specharness-demo
python -m specharness compile --root /tmp/specharness-demo --task M04-S01 --skill specharness-specify
```

Real project example:

```bash
python -m specharness init --root PROJECT_DIR
python -m specharness task --root PROJECT_DIR --id M04-S01 --scope step --check unit
python -m specharness source --root PROJECT_DIR --path docs/requirements.md --trust authoritative_project --required-for M04-S01
python -m specharness compile --root PROJECT_DIR --task M04-S01 --skill specharness-specify
python -m specharness run-check --root PROJECT_DIR --id M04-S01 --check unit -- python -m unittest discover -s tests
python -m specharness gate --root PROJECT_DIR --id M04-S01
```

Only run `run-check` on commands you trust. A gate may pass with declared evidence, but this does not attest the entire codebase or a human approval identity.
