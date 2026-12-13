"""Offline context regression gate. No live models, billing or provider APIs."""
from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path

from skill_evaluation import ROOT, inventory
from devflow_runtime.context.formatters import render_slim
from devflow_runtime.context.retrieval import retrieve_sources


def profiles(encoder=None):
    core = (ROOT / 'shared/policies/core-protocol.md').read_bytes()
    rows = []
    for entry in inventory(ROOT)['skills']:
        root = ROOT / 'skills' / entry['skill']
        bodies = [core, (root / 'SKILL.md').read_bytes(), (root / 'references/procedure.md').read_bytes()]
        rows.append({'skill': entry['skill'], 'entry_bytes': sum(map(len, bodies)),
                     'templates_available_bytes': entry['template_bytes'],
                     'entry_tokens': sum(len(encoder.encode_ordinary(b.decode())) for b in bodies)
                     if encoder else 'NOT_MEASURED'})
    return rows


def benchmark(root, count):
    # Fixed selectors, scattered across a tree. Not a search or semantic relevance benchmark.
    expected = {0, count // 2, count - 1}
    for i in range(count):
        path = root / f'm{i}.py'
        path.write_text('def unrelated():\n    return 42\n' * 100 + f'def target_{i}():\n    return {i}\n')
    requests = [{'path': f'm{i}.py', 'symbol': f'target_{i}', 'reason': 'fixture'} for i in sorted(expected)]
    result = retrieve_sources(root, requests + requests)
    slim = render_slim(result)
    hits = sum(f'def target_{i}():' in slim and f'202:     return {i}\n' in slim + '\n' for i in expected)
    return {'repository_files': count, 'explicit_selector_recall': hits / len(expected),
            'deduplicated': len(result['deduplicated']), 'irrelevant_bodies': slim.count('def unrelated'),
            'slim_bytes': len(slim.encode()), 'complete': result['mandatory_context_complete']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--files', type=int, default=1000)
    parser.add_argument('--model', help='Optional locally installed tiktoken model mapping (may fetch encoding data)')
    args = parser.parse_args()
    if not 3 <= args.files <= 10000:
        parser.error('choose 3–10000 files')
    encoder = None
    if args.model:
        try:
            import tiktoken
            encoder = tiktoken.encoding_for_model(args.model)
        except (ImportError, KeyError) as exc:
            parser.error(str(exc))
    rows = profiles(encoder)
    with tempfile.TemporaryDirectory() as tmp:
        observed = benchmark(Path(tmp), args.files)
    ok = (len(rows) == 16 and max(r['entry_bytes'] for r in rows) <= 12288 and
          observed['complete'] and observed['explicit_selector_recall'] == 1 and
          observed['deduplicated'] == 3 and not observed['irrelevant_bodies'] and observed['slim_bytes'] <= 1024)
    print(json.dumps({'gate': 'PASS' if ok else 'FAIL', 'retrieval': observed, 'profiles': rows,
                      'tokenizer_model': args.model, 'host_tokens': 'NOT_MEASURED'}, indent=2))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
