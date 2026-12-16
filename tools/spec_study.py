"""Generate blinded-review worksheets and score paired specification trials. No host calls."""
from __future__ import annotations

import random
import statistics

CASES = ('new-feature', 'ambiguous-request', 'bounded-fix', 'compatibility', 'revised-requirement')
SPEC = ('correctness', 'completeness', 'ambiguity', 'testability')
DELIVERY = ('conformance', 'regression', 'evolution', 'traceability')
WEIGHTS = dict(zip(SPEC + DELIVERY, (15, 10, 10, 10, 20, 10, 10, 5)))
COUNTS = ('predictions_correct', 'predictions_total', 'escaped_defects', 'spec_mismatches', 'unnecessary_artifacts',
          'seeded_detected', 'seeded_total', 'recoveries', 'interruptions', 'integrity_violations')


def worksheet(schema, arms, repeats=3, seed=1):
    if repeats < 1:
        raise ValueError('Specify at least one repetition')
    rng = random.Random(seed)
    runs = []
    for scenario in CASES:
        for index in range(repeats):
            order = rng.sample(arms, len(arms))
            pair = f'{scenario}-{index + 1}'
            for arm in order:
                runs.append({
                    'scenario': scenario, 'pair_id': pair, 'run_id': f'{pair}-{arm}', 'approach': arm,
                    'project': '', 'task_id': '', 'baseline_revision': '', 'rubric_digest': '', 'environment': '',
                    'host_model': '', 'cache_condition': '', 'method_revision': '', 'attempt_count': None,
                    'status': 'INCOMPLETE', 'review_outcome': 'NOT_REVIEWED',
                    'audit': {'spec_evidence': '', 'delivery_evidence': '',
                              **dict.fromkeys(SPEC + DELIVERY, 'NOT_REVIEWED'), **dict.fromkeys(COUNTS)},
                    'limits': {'human_interventions': None, 'cost_usd': None},
                    'observations': dict.fromkeys(('acceptance_total', 'acceptance_passed', 'cost_usd', 'elapsed_ms',
                                                   'human_interventions', 'input_tokens', 'cached_input_tokens')),
                })
    return {'schema': schema, 'observation_source': 'external', 'paired_methods': list(arms), 'runs': runs}


def check_audit(run):
    audit = run.get('audit')
    if not isinstance(audit, dict):
        raise ValueError('Missing paired trial audit')
    for field in SPEC + DELIVERY:
        if audit.get(field) not in ('PASS', 'FAIL', 'NOT_REVIEWED'):
            raise ValueError('Invalid audit verdict: ' + field)
    for field in COUNTS:
        value = audit.get(field)
        if value is not None and (type(value) is not int or value < 0):
            raise ValueError('Invalid audit count: ' + field)
    for first, total in [('predictions_correct', 'predictions_total'), ('recoveries', 'interruptions'),
                         ('seeded_detected', 'seeded_total')]:
        x, n = audit.get(first), audit.get(total)
        if (x is None) != (n is None) or (x is not None and x > n):
            raise ValueError('Inconsistent audit counts: ' + first)
    for phase, fields in [('spec', SPEC), ('delivery', DELIVERY)]:
        ref = audit.get(phase + '_evidence')
        if any(audit[f] != 'NOT_REVIEWED' for f in fields) and not (isinstance(ref, str) and ref.strip()):
            raise ValueError('Missing evidence reference: ' + phase)
    if run['review_outcome'] == 'ACCEPTED' and (
        any(audit[f] != 'PASS' for f in DELIVERY) or audit.get('integrity_violations') != 0
        or audit.get('spec_mismatches') != 0 or audit.get('escaped_defects') != 0
    ):
        raise ValueError('Accepted delivery requires passing review and zero defects, mismatches and violations')


def spec_pass(run):
    a = run['audit']
    return (all(a[f] == 'PASS' for f in SPEC) and bool(a.get('predictions_total'))
            and a['predictions_correct'] == a['predictions_total'])


def diagnostic_score(run):
    audit = run['audit']
    if audit.get('integrity_violations'):
        return 'DISQUALIFIED'
    if (audit.get('integrity_violations') is None or not audit.get('predictions_total')
            or any(audit[f] == 'NOT_REVIEWED' for f in WEIGHTS)):
        return 'NOT_MEASURED'
    points = sum(weight for field, weight in WEIGHTS.items() if audit[field] == 'PASS')
    for field in ('human_interventions', 'cost_usd'):
        limit = run['limits'][field]
        value = run['observations'][field]
        if limit is None or value is None:
            return 'NOT_MEASURED'
        if value <= limit:
            points += 5
    return points


def audit_summary(runs):
    def total(field):
        values = [r['audit'].get(field) for r in runs]
        return sum(values) if None not in values else 'NOT_MEASURED'

    counts = {f: total(f) for f in COUNTS}
    counts['diagnostic_scores'] = {r['run_id']: diagnostic_score(r) for r in runs}
    for field, num, den in [('prediction_accuracy', 'predictions_correct', 'predictions_total'),
                            ('recovery_rate', 'recoveries', 'interruptions'),
                            ('defect_detection_rate', 'seeded_detected', 'seeded_total')]:
        counts[field] = counts[num] / counts[den] if isinstance(counts[den], int) and counts[den] else 'NOT_MEASURED'
    return dict(counts, first_review_spec_acceptance_rate=sum(map(spec_pass, runs)) / len(runs),
                review_pass_rates={f: sum(r['audit'][f] == 'PASS' for r in runs) / len(runs) for f in SPEC + DELIVERY})


def paired_effect(pairs, arms, endpoint):
    # Resample whole projects, not repeated sessions as independent evidence.
    projects = {}
    for pair in pairs:
        left, right = (pair[arm][0] for arm in arms)
        projects.setdefault(left['project'], []).append(int(endpoint(left)) - int(endpoint(right)))
    means = [statistics.mean(values) for values in projects.values()]
    interval = 'NOT_MEASURED'
    if len(means) >= 2:
        rng = random.Random(42)
        samples = sorted(statistics.mean(rng.choices(means, k=len(means))) for _ in range(2000))
        interval = [samples[49], samples[1949]]
    return {'projects': len(means), 'project_mean_difference': statistics.mean(means),
            'exploratory_project_bootstrap_95': interval}
