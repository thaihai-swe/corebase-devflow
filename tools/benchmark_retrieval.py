"""Measure repeated bounded excerpts from one real Markdown file, without logging text."""
import argparse
import json
import platform
import statistics
import subprocess
import tempfile
import tracemalloc
from unittest.mock import patch
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'runtime'))
from devflow_runtime.context import sources
from devflow_runtime.context.retrieval import retrieve_sources


def measure(project, requests, label):
    elapsed = []
    for _ in range(8):
        start = time.perf_counter()
        result = retrieve_sources(project, requests)
        elapsed.append((time.perf_counter() - start) * 1000)
        if len(elapsed) == 1:
            expected = [retrieve_sources(project, [item])['sources'][0] for item in requests]
            if any(not item.get('sha256') or item['status'] in ('MISSING', 'UNSUPPORTED', 'AMBIGUOUS') for item in expected):
                raise ValueError('Benchmark needs valid, available selectors')
        if result['truncated'] or result['sources'] != expected:
            raise AssertionError('Batch differs from independent retrievals')
    with patch.object(sources, '_read_source', wraps=sources._read_source) as reads:
        tracemalloc.start()
        try:
            retrieve_sources(project, requests)
            peak = tracemalloc.get_traced_memory()[1]
        finally:
            tracemalloc.stop()
    print(json.dumps(dict(workload=label, selectors=len(requests), first_ms=round(elapsed[0], 3),
                          warm_median_ms=round(statistics.median(elapsed[1:]), 3),
                          peak_python_bytes=peak, source_reads=reads.call_count,
                          status=result['status'], warm_samples=7)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, default=ROOT)
    parser.add_argument('--file', default='docs/guides/full-architecture.md')
    args = parser.parse_args()
    rev = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, capture_output=True, text=True)
    print(json.dumps(dict(python=platform.python_version(), platform=platform.platform(),
                          base_revision=rev.stdout.strip() or None)))
    for count in (1, 8, 32):
        requests = [dict(path=args.file, start_line=i + 1, lines=1, reason='benchmark') for i in range(count)]
        measure(args.project, requests, 'lines')
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / 'spec.md').write_text('# Behavior\nAC-001: expected outcome\n')
        (root / 'app.py').write_text('def first(): return 1\ndef second(): return 2\n')
        measure(root, [dict(path='spec.md', heading='Behavior', reason='benchmark'),
                       dict(path='spec.md', reference='AC-001', reason='benchmark'),
                       dict(path='app.py', symbol='first', reason='benchmark'),
                       dict(path='app.py', symbol='second', reason='benchmark')], 'mixed')


if __name__ == '__main__':
    main()
