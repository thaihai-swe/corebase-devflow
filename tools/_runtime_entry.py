"""Single implementation of the legacy tools/ to runtime/ compatibility boundary.

Keep public tool filenames importable as well as executable. Do not alter the
underlying runtime module's name: callers may import its exported functions.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path


def load(caller_name, caller_file, runtime_relative):
    """Load one packaged runtime module using the wrapper's public identity."""
    root = Path(caller_file).resolve().parent.parent
    target = root / 'runtime' / runtime_relative
    # Paths are fixed by the package; reject accidental traversal in a wrapper.
    if not target.resolve().is_relative_to((root / 'runtime').resolve()):
        raise ValueError('Runtime target escapes package')
    spec = importlib.util.spec_from_file_location(caller_name, target)
    if spec is None or spec.loader is None:
        raise ImportError('Unable to load runtime module: ' + runtime_relative)
    module = importlib.util.module_from_spec(spec)
    sys.modules[caller_name] = module
    spec.loader.exec_module(module)
    return module
