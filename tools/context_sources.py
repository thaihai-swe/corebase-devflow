"""Compatibility entry point; implementation lives in runtime/."""
from _runtime_entry import load
_module = load(__name__, __file__, 'context_harness/context_sources.py')
