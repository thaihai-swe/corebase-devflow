"""Compare externally observed, matched DevFlow pilot runs; never infer host activity."""
from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path

SCHEMA = 'devflow-pilot-observations-v1'
FIELDS = ('input_tokens', 'output_tokens', 'cached_input_tokens', 'cost_usd',
          'elapsed_ms', 'tool_calls', 'human_interventions', 'acceptance_passed', 'acceptance_total')
INTEGER = {'input_tokens','output_tokens','cached_input_tokens','elapsed_ms','tool_calls',
           'human_interventions','acceptance_passed','acceptance_total'}


def _number(value, field):
    if value is None or value == 'NOT_MEASURED':
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError('%s must be a nonnegative number or NOT_MEASURED' % field)
    if field in INTEGER and (not isinstance(value, int)):
        raise ValueError('%s must be a nonnegative integer' % field)
    if not 0 <= value < float('inf'):
        raise ValueError('%s must be finite and nonnegative' % field)
    return value


def evaluate(data):
    if not isinstance(data, dict) or data.get('schema') != SCHEMA or not isinstance(data.get('runs'), list):
        raise ValueError('Expected schema devflow-pilot-observations-v1 with runs array')
    runs = data['runs']
    if not runs:
        raise ValueError('At least one observed run is required')
    groups = {}
    for i, run in enumerate(runs):
        if not isinstance(run, dict):
            raise ValueError('run %s must be an object' % i)
        for k in ('scenario', 'baseline_revision', 'environment', 'host_model', 'approach'):
            if not isinstance(run.get(k), str) or not run[k].strip():
                raise ValueError('run %s missing %s' % (i, k))
        if run['approach'] not in ('baseline', 'devflow'):
            raise ValueError('run %s approach must be baseline or devflow' % i)
        if not isinstance(run.get('observations'), dict):
            raise ValueError('run %s missing observations object' % i)
        observed = {k: _number(run['observations'].get(k), k) for k in FIELDS}
        if (observed['cached_input_tokens'] is not None and observed['input_tokens'] is not None
                and observed['cached_input_tokens'] > observed['input_tokens']):
            raise ValueError('cached tokens exceed input tokens in run %s' % i)
        if (observed['acceptance_total'] is not None and observed['acceptance_passed'] is not None
                and observed['acceptance_passed'] > observed['acceptance_total']):
            raise ValueError('accepted criteria exceed total criteria in run %s' % i)
        key = tuple(run[k] for k in ('scenario', 'baseline_revision', 'environment', 'host_model'))
        groups.setdefault(key, {'baseline': [], 'devflow': []})[run['approach']].append(observed)
    matched = []
    unmatched = []
    for key, value in sorted(groups.items()):
        label = dict(zip(('scenario','baseline_revision','environment','host_model'),key))
        if not value['baseline'] or not value['devflow']:
            unmatched.append(dict(label, baseline_runs=len(value['baseline']), devflow_runs=len(value['devflow'])))
            continue
        measures = {}
        for k in FIELDS:
            counts = {a: [r[k] for r in value[a] if r[k] is not None] for a in ('baseline','devflow')}
            b = statistics.median(counts['baseline']) if counts['baseline'] else None
            d = statistics.median(counts['devflow']) if counts['devflow'] else None
            measures[k] = {'baseline_median': b, 'devflow_median': d,
                           'difference_devflow_minus_baseline': round(d-b,6) if b is not None and d is not None else 'NOT_MEASURED',
                           'measured_runs': {a: len(counts[a]) for a in ('baseline','devflow')}}
        matched.append(dict(label, baseline_runs=len(value['baseline']), devflow_runs=len(value['devflow']), metrics=measures))
    return {'schema':'devflow-pilot-comparison-v1', 'basis':'caller-reported external observations; not host-verified',
            'input_runs':len(runs), 'matched_groups':matched, 'unmatched_groups':unmatched,
            'causal_effect':'NOT_ESTABLISHED', 'independent_review':'NOT_ESTABLISHED'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, help='Read-only JSON observations file')
    parser.add_argument('--output', help='Optional JSON result; input is never modified')
    args = parser.parse_args()
    try:
        result = evaluate(json.loads(Path(args.input).read_text(encoding='utf-8')))
    except (ValueError, OSError, json.JSONDecodeError) as error:
        parser.exit(2, 'Pilot comparison rejected: %s\n' % error)
    rendered = json.dumps(result, indent=2, sort_keys=True) + '\n'
    if args.output:
        Path(args.output).write_text(rendered, encoding='utf-8')
    else:
        print(rendered, end='')


if __name__ == '__main__':
    main()
