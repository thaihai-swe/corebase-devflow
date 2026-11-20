"""Deterministic repository-native task operations. Python 3.9+."""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
try:
    import ruamel.yaml
except ImportError:
    project = Path(__file__).resolve().parent.parent
    if project.name == 'runtime' and (project.parent / 'pyproject.toml').is_file():
        project = project.parent
    raise SystemExit('Missing YAML dependency. Set up the DevFlow virtual environment: '
                     'uv sync --locked --project "' + str(project) + '"') from None
