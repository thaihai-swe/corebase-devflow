"""Compatibility entry point; implementation lives in runtime/."""
from _runtime_entry import load
_module = load(__name__, __file__, 'assurance/engineering_assurance.py')
if __name__ == '__main__':
    raise SystemExit(_module.main())
