"""Compare externally observed CoreBase DevFlow pilot runs with multi-turn and cost breakdown.

Never infers host activity or causal superiority.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import statistics
from pathlib import Path

if __package__:
    from . import spec_study
else:
    import spec_study

TRIAL_SCHEMA = 'devflow-pilot-observations-v2'
TRIAL_FIELDS = (
    'input_tokens', 'output_tokens', 'cached_input_tokens', 'cache_write_tokens',
    'turns', 'cost_usd', 'output_cost_usd', 'elapsed_ms', 'tool_calls',
    'human_interventions', 'acceptance_passed', 'acceptance_total',
)
INTEGER_FIELDS = {
    'input_tokens', 'output_tokens', 'cached_input_tokens', 'cache_write_tokens',
    'turns', 'elapsed_ms', 'tool_calls', 'human_interventions',
    'acceptance_passed', 'acceptance_total', 'attempt_count',
}
METHOD_ARMS = ('baseline', 'devflow', 'superpowers', 'spec_kit', 'openspec', 'gsd')
PAIRED_ARMS = METHOD_ARMS + ('lightweight', 'structured', 'aidlc', 'bmad', 'ecc', 'gstack', 'beads')
INTEGRATION_ARMS = ('baseline', 'devflow', 'context_mode', 'gitnexus', 'external_review')
TRIAL_KEYS = ('scenario', 'task_id', 'baseline_revision', 'rubric_digest', 'environment', 'host_model', 'cache_condition')
REVIEW_OUTCOMES = ('ACCEPTED', 'REJECTED', 'NOT_REVIEWED')
TRIAL_STATES = ('COMPLETE', 'INCOMPLETE')


def _number(value, field: str):
    if value is None or value == 'NOT_MEASURED':
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f'{field} must be a nonnegative number or NOT_MEASURED')
    if field in INTEGER_FIELDS and not isinstance(value, int):
        raise ValueError(f'{field} must be a nonnegative integer')
    if not 0 <= value < float('inf'):
        raise ValueError(f'{field} must be finite and nonnegative')
    return value


def trial_observations(run: dict) -> dict:
    raw = run.get('observations')
    if not isinstance(raw, dict) or set(raw) - set(TRIAL_FIELDS):
        raise ValueError('Trial observations must use supported v2 measurement fields')
    observed = {key: _number(raw.get(key), key) for key in TRIAL_FIELDS}
    total = observed['acceptance_total']
    passed = observed['acceptance_passed']
    if not total or (passed is not None and passed > total):
        raise ValueError('A fixed positive rubric total is required and passed criteria cannot exceed it')
    if run['review_outcome'] == 'ACCEPTED' and (run['status'] != 'COMPLETE' or passed != total):
        raise ValueError('An accepted trial must be complete and cover every rubric criterion')
    known_cache = sum(observed[key] or 0 for key in ('cached_input_tokens', 'cache_write_tokens'))
    if observed['input_tokens'] is not None and known_cache > observed['input_tokens']:
        raise ValueError('Disjoint cache reads and writes cannot exceed normalized total input')
    if observed['output_cost_usd'] is not None and observed['cost_usd'] is not None and observed['output_cost_usd'] > observed['cost_usd']:
        raise ValueError('output_cost_usd cannot exceed total cost_usd')
    observed['uncached_input_tokens'] = (observed['input_tokens'] - observed['cached_input_tokens']
                                         if observed['input_tokens'] is not None and observed['cached_input_tokens'] is not None
                                         else None)
    return observed


def summarize_trials(runs: list[dict]) -> dict:
    accepted = sum(run['review_outcome'] == 'ACCEPTED' for run in runs)
    metrics = {}
    for field in (*TRIAL_FIELDS, 'uncached_input_tokens'):
        values = [run['observations'][field] for run in runs if run['observations'][field] is not None]
        metrics[field] = {'measured_trials': len(values), 'median': statistics.median(values) if values else 'NOT_MEASURED'}
    costs = [run['observations']['cost_usd'] for run in runs]
    total_cost = math.fsum(costs) if runs and all(v is not None for v in costs) else None
    out_costs = [run['observations']['output_cost_usd'] for run in runs]
    total_out_cost = math.fsum(out_costs) if runs and all(v is not None for v in out_costs) else None
    cache_ratios = [
        run['observations']['cache_write_tokens'] / run['observations']['input_tokens']
        for run in runs
        if run['observations']['cache_write_tokens'] is not None and run['observations']['input_tokens']
    ]
    return {
        'trial_count': len(runs),
        'first_pass_acceptance_rate': sum(r['review_outcome'] == 'ACCEPTED' and r['attempt_count'] == 1
                                          for r in runs) / len(runs) if runs else 'NOT_MEASURED',
        'review_coverage': sum(r['review_outcome'] != 'NOT_REVIEWED' for r in runs) / len(runs) if runs else 'NOT_MEASURED',
        'review_independence': 'NOT_VERIFIED_BY_RUNTIME',
        'acceptance_rate': accepted / len(runs) if runs else 'NOT_MEASURED',
        'extra_attempts': sum(run['attempt_count'] - 1 for run in runs),
        **{field + '_per_accepted_task': (
            sum(run['observations'][field] for run in runs) / accepted
            if accepted and metrics[field]['measured_trials'] == len(runs) else 'NOT_MEASURED'
        ) for field in ('elapsed_ms', 'human_interventions', 'tool_calls', 'uncached_input_tokens',
                       'input_tokens', 'output_tokens')},
        'attempt_count': sum(run['attempt_count'] for run in runs),
        'states': {state: sum(run['status'] == state for run in runs) for state in TRIAL_STATES},
        'review_outcomes': {outcome: sum(run['review_outcome'] == outcome for run in runs) for outcome in REVIEW_OUTCOMES},
        'metrics': metrics,
        'turns_per_task_median': metrics['turns']['median'],
        'cache_write_overhead_ratio_median': round(statistics.median(cache_ratios), 6) if cache_ratios else 'NOT_MEASURED',
        'output_to_input_cost_share': round(total_out_cost / total_cost, 6) if total_cost and total_out_cost is not None else 'NOT_MEASURED',
        'total_cost_usd': total_cost if total_cost is not None else 'NOT_MEASURED',
        'cost_usd_per_accepted_task': total_cost / accepted if total_cost is not None and accepted else 'NOT_MEASURED',
    }


def evaluate(data: dict) -> dict:
    if not isinstance(data, dict) or data.get('schema') != TRIAL_SCHEMA:
        raise ValueError(f'Expected schema {TRIAL_SCHEMA}')
    runs = data.get('runs')
    source = data.get('observation_source', 'external')
    if not isinstance(runs, list) or not runs or source not in ('external', 'synthetic'):
        raise ValueError('Expected nonempty v2 trials and an external or synthetic observation source')
    if 'competitive_repeats' in data:
        return competitive_report(data)
    arms = data.get('paired_methods')
    if 'paired_methods' in data and not (isinstance(arms, list) and len(arms) == 2 and arms[0] != arms[1]
                                         and all(a in PAIRED_ARMS for a in arms)):
        raise ValueError('Expected two distinct paired methods')
    keys = TRIAL_KEYS + ('project', 'pair_id') if arms else TRIAL_KEYS
    versions, pairs, seen, budgets = {}, [], set(), {}
    groups, ids, rubric_totals = {}, set(), {}
    for run in runs:
        if not isinstance(run, dict):
            raise ValueError('Each trial must be an object')
        run = dict(run)
        run.setdefault('cache_condition', 'NOT_MEASURED')
        for field in (*keys, 'run_id'):
            if not isinstance(run.get(field), str) or not run[field].strip():
                raise ValueError('Trial requires ' + field)
        if run['run_id'] in ids:
            raise ValueError('Duplicate run ID: ' + run['run_id'])
        ids.add(run['run_id'])
        if not re.fullmatch(r'sha256:[a-f0-9]{64}', run['rubric_digest']):
            raise ValueError('rubric_digest must be sha256:<64 hex>')
        if run.get('approach') not in INTEGRATION_ARMS + PAIRED_ARMS or (run.get('approach') in ('aidlc', 'bmad', 'ecc', 'gstack', 'beads') and not arms):
            raise ValueError('Unknown pilot approach')
        if run.get('status') not in TRIAL_STATES or run.get('review_outcome') not in REVIEW_OUTCOMES:
            raise ValueError('Invalid trial status or review_outcome')
        attempts = _number(run.get('attempt_count', 1), 'attempt_count')
        if not attempts or attempts < 1:
            raise ValueError('attempt_count must be positive')
        obs = trial_observations(run)
        prev_total = rubric_totals.setdefault(run['rubric_digest'], obs['acceptance_total'])
        if prev_total != obs['acceptance_total']:
            raise ValueError('Conflicting acceptance_total for rubric_digest ' + run['rubric_digest'])
        if arms:
            arm = run['approach']
            version = run.get('method_revision')
            if arm not in arms or not isinstance(version, str) or not version.strip():
                raise ValueError('Paired trials require a declared method and revision')
            if versions.setdefault(arm, version) != version or 'attempt_count' not in run:
                raise ValueError('Pin each method revision and supply attempt_count')
            identity = run['pair_id'], arm
            if identity in seen:
                raise ValueError('Duplicate method for pair_id')
            seen.add(identity)
            limits = run.get('limits', {})
            if not isinstance(limits, dict) or set(limits) - {'human_interventions', 'cost_usd'}:
                raise ValueError('Invalid diagnostic limits')
            run['limits'] = {f: _number(limits.get(f), f) for f in ('human_interventions', 'cost_usd')}
            if budgets.setdefault(run['rubric_digest'], run['limits']) != run['limits']:
                raise ValueError('Limits must be frozen with the rubric')
            spec_study.check_audit(run)
        key = tuple(run[k] for k in keys)
        groups.setdefault(key, {}).setdefault(run['approach'], []).append(
            dict(run, attempt_count=attempts, observations=obs)
        )
    matched, unmatched = [], []
    for key, approaches in sorted(groups.items()):
        label = dict(zip(keys, key))
        required = {'baseline', 'devflow'}
        if {'lightweight', 'structured'} & approaches.keys():
            required = {'baseline', 'lightweight', 'structured'}
        if set(INTEGRATION_ARMS[2:]) & approaches.keys():
            required.update(INTEGRATION_ARMS)
        if set(METHOD_ARMS[2:]) & approaches.keys():
            required.update(METHOD_ARMS)
        if arms:
            required = set(arms)
        if not required.issubset(approaches):
            unmatched.append(dict(label, **{name + '_trials': len(approaches.get(name, []))
                                            for name in sorted(required | approaches.keys())}))
            continue
        if arms:
            pairs.append(approaches)
        matched.append(dict(label, **{name: summarize_trials(trials) for name, trials in approaches.items()}))
    study = {}
    if arms:
        study = {'paired_methods': arms, 'method_revisions': versions, 'matched_pairs': len(pairs),
                 'comparison_status': 'UNMATCHED' if unmatched else 'DESCRIPTIVE_ONLY',
                 'all_trials': {arm: dict(summarize_trials(rows), **spec_study.audit_summary(rows))
                                for arm in arms if (rows := [r for group in groups.values() for r in group.get(arm, [])])}}
        if not unmatched:
            study['first_minus_second'] = {
                'first_review_spec': spec_study.paired_effect(pairs, arms, spec_study.spec_pass),
                'first_pass_delivery': spec_study.paired_effect(
                    pairs, arms, lambda r: r['review_outcome'] == 'ACCEPTED' and r['attempt_count'] == 1),
            }
    return {
        **study,
        'schema': 'devflow-pilot-comparison-v2',
        'observation_source': source,
        'basis': 'caller-reported external observations; not host-verified',
        'input_trials': len(runs),
        'matched_groups': matched,
        'unmatched_groups': unmatched,
        'causal_effect': 'NOT_ESTABLISHED',
        'independent_review': 'NOT_ESTABLISHED',
    }


def competitive_sheet(repeats):
    sheet = spec_study.worksheet(TRIAL_SCHEMA, METHOD_ARMS, repeats, cases=spec_study.COMPETITIVE_CASES)
    del sheet['paired_methods']
    sheet['competitive_repeats'] = repeats
    for row in sheet['runs']:
        row['observations'] = dict.fromkeys(TRIAL_FIELDS)
    return sheet


def competitive_report(data):
    """Validate a complete scheduled matrix, then reuse the pinned paired-study checks."""
    repeats = data['competitive_repeats']
    cases = spec_study.COMPETITIVE_CASES
    runs = data['runs']
    if ('paired_methods' in data or type(repeats) is not int or repeats < 1
            or len(runs) != repeats * len(cases) * len(METHOD_ARMS)):
        raise ValueError('Expected every scheduled trial, including incomplete attempts')
    expected = {(case, f'{case}-{i}', arm) for case in cases for i in range(1, repeats + 1) for arm in METHOD_ARMS}
    for row in runs:
        if not isinstance(row, dict):
            raise ValueError('Invalid trial')
        key = tuple(row.get(f) for f in ('scenario', 'pair_id', 'approach'))
        if not all(isinstance(x, str) for x in key) or key not in expected:
            raise ValueError('Unexpected or duplicate scheduled trial')
        expected.remove(key)
    if len({r.get('run_id') for r in runs}) != len(runs):
        raise ValueError('Duplicate run ID')
    comparisons = {}
    for arm in METHOD_ARMS:
        if arm == 'devflow':
            continue
        methods = ['devflow', arm]
        pair = evaluate(dict(schema=TRIAL_SCHEMA, observation_source=data.get('observation_source', 'external'),
                             paired_methods=methods, runs=[r for r in runs if r['approach'] in methods]))
        if pair['unmatched_groups']:
            raise ValueError('Unmatched conditions for ' + arm)
        comparisons[arm] = {key: pair[key] for key in ('matched_pairs', 'all_trials', 'first_minus_second')}
    return {'schema': 'devflow-competitive-report-v1', 'input_trials': len(runs),
            'observation_source': data.get('observation_source', 'external'), 'comparison_status': 'DESCRIPTIVE_ONLY',
            'independent_review': 'NOT_ESTABLISHED', 'causal_effect': 'NOT_ESTABLISHED',
            'devflow_vs': comparisons}


def dry_run_fixture() -> dict:
    digest = 'sha256:' + 'a' * 64
    runs = []
    for host in ('codex', 'claude'):
        for scenario, task_id in (('quick-bug', 'BUG-001'), ('brownfield-feature', 'FEAT-001'), ('resumed-work', 'FEAT-002')):
            for approach, idx, status, outcome, in_tok, out_tok, cw_tok, turns, cost, out_cost in (
                ('baseline', 1, 'COMPLETE', 'ACCEPTED', 12000, 2400, 1500, 8, 0.12, 0.04),
                ('devflow', 1, 'COMPLETE', 'ACCEPTED', 8000, 2000, 1200, 6, 0.09, 0.03),
                ('devflow', 2, 'INCOMPLETE', 'NOT_REVIEWED', 4000, 800, 600, 3, 0.04, 0.01),
            ):
                runs.append({
                    'run_id': f'{host}-{scenario}-{approach}-{idx:02d}',
                    'scenario': scenario, 'task_id': task_id, 'baseline_revision': 'synthetic-snapshot',
                    'rubric_digest': digest, 'environment': 'synthetic-ci', 'host_model': f'{host}-synthetic',
                    'cache_condition': 'warm', 'approach': approach, 'status': status,
                    'review_outcome': outcome, 'attempt_count': 1,
                    'observations': {
                        'acceptance_total': 2, 'acceptance_passed': 2 if outcome == 'ACCEPTED' else 0,
                        'input_tokens': in_tok, 'output_tokens': out_tok, 'cached_input_tokens': in_tok // 2,
                        'cache_write_tokens': cw_tok, 'turns': turns, 'cost_usd': cost, 'output_cost_usd': out_cost,
                        'elapsed_ms': 45000, 'tool_calls': turns * 2, 'human_interventions': 1,
                    },
                })
    return {'schema': TRIAL_SCHEMA, 'observation_source': 'synthetic', 'runs': runs}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--input', help='Path to devflow-pilot-observations-v2 JSON')
    mode.add_argument('--dry-run', action='store_true', help='Exercise comparator with synthetic v2 data')
    mode.add_argument('--competitive', action='store_true', help='Blank randomized 12-case six-method worksheet')
    mode.add_argument('--worksheet', nargs=2, choices=PAIRED_ARMS,
                      help='Generate a blank five-scenario paired study in randomized order')
    parser.add_argument('--engineering', action='store_true', help='Use the engineering workflow benchmark cases')
    parser.add_argument('--summary', action='store_true', help='Print a paired study Markdown summary instead of raw JSON')
    parser.add_argument('--repeats', type=int, default=3)
    parser.add_argument('--output')
    args = parser.parse_args(argv)
    if args.engineering and not args.worksheet:
        parser.error('--engineering requires --worksheet')
    if args.summary and not args.input:
        parser.error('--summary requires --input')
    if args.competitive:
        result = competitive_sheet(args.repeats)
    elif args.worksheet:
        if args.repeats < 1 or len(set(args.worksheet)) != 2:
            parser.error('Expected two different methods and positive repeats')
        result = spec_study.worksheet(TRIAL_SCHEMA, args.worksheet, args.repeats,
                                      cases=spec_study.ENGINEERING_CASES if args.engineering else spec_study.CASES)
    else:
        data = dry_run_fixture() if args.dry_run else json.loads(Path(args.input).read_text(encoding='utf-8'))
        result = evaluate(data)
    rendered = spec_study.summary(result) if args.summary else json.dumps(result, indent=2) + '\n'
    if args.output:
        Path(args.output).write_text(rendered, encoding='utf-8')
    print(rendered, end='')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
