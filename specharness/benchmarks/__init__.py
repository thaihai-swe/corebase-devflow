"""Empirical benchmark suite for evaluating repository-native AI software engineering harnesses."""

def run_benchmark(*args, **kwargs):
    from .runner import run_benchmark as _run
    return _run(*args, **kwargs)

__all__ = ['run_benchmark']
