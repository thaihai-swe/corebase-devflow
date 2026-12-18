"""Measure repeated bounded excerpts from one real Markdown file, without logging text."""
import argparse
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'runtime'))
from devflow_runtime.context.retrieval import retrieve_sources


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, default=ROOT)
    parser.add_argument('--file', default='docs/guides/full-architecture.md')
    args = parser.parse_args()
    for count in (1, 8, 32):
        requests = [dict(path=args.file, start_line=i + 1, lines=1, reason='benchmark') for i in range(count)]
        elapsed = []
        for _ in range(7):
            start = time.perf_counter()
            result = retrieve_sources(args.project, requests)
            elapsed.append((time.perf_counter() - start) * 1000)
        print(json.dumps(dict(selectors=count, median_ms=round(statistics.median(elapsed), 3),
                              status=result['status'], samples=len(elapsed))))


if __name__ == '__main__':
    main()
