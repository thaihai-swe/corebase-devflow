"""Generate blinded-review worksheets and score paired specification trials. No host calls."""
from __future__ import annotations

import random
import statistics

CASES = ('new-feature', 'ambiguous-request', 'bounded-fix', 'compatibility', 'revised-requirement')
ENGINEERING_CASES = ('brownfield-discovery', 'correction-reuse', 'specification-defects', 'parallel-conflict', 'release-recovery')
COMPETITIVE_CASES = tuple(f'B{i:02d}' for i in range(1, 13))
SPEC = ('correctness', 'completeness', 'ambiguity', 'testability')
DELIVERY = ('conformance', 'regression', 'evolution', 'traceability')
METHOD_ARMS = ('baseline', 'devflow', 'superpowers', 'spec_kit', 'openspec', 'gsd')
INTEGRATION_ARMS = ('baseline', 'devflow', 'context_mode', 'gitnexus', 'external_review')
DEPTH_ARMS = ('baseline', 'lightweight', 'structured')
PAIRED_ONLY = ('project_instructions', 'devflow_previous', 'aidlc', 'bmad', 'ecc', 'gstack', 'beads')
PAIRED_ARMS = METHOD_ARMS + DEPTH_ARMS[1:] + PAIRED_ONLY
STUDIES = {
    'full': (METHOD_ARMS, COMPETITIVE_CASES),
    'pilot': (('baseline', 'devflow', 'superpowers', 'openspec'), ('B01', 'B02', 'B03', 'B07', 'B08', 'B11')),
}


def roster(study):
    if not isinstance(study, str) or study not in STUDIES:
        raise ValueError('Unknown competitive study')
    return STUDIES[study]


def required_methods(approaches):
    required = set(DEPTH_ARMS if set(DEPTH_ARMS[1:]) & approaches.keys() else METHOD_ARMS[:2])
    for group in (INTEGRATION_ARMS, METHOD_ARMS):
        if set(group[2:]) & approaches.keys():
            required.update(group)
    return required


COUNTS = ('predictions_correct', 'predictions_total', 'escaped_defects', 'spec_mismatches', 'unnecessary_artifacts',
          'seeded_detected', 'seeded_total', 'recoveries', 'interruptions', 'integrity_violations',
          'correction_repeats', 'correction_opportunities', 'critical_escapes', 'false_completion_claims',
          'unauthorized_actions', 'regressions', 'skill_invocations', 'context_bytes', 'missed_dependencies',
          'context_relevant', 'context_retrieved', 'context_required', 'context_required_found')


def worksheet(schema, arms, repeats=3, seed=1, cases=CASES):
    if repeats < 1:
        raise ValueError('Specify at least one repetition')
    rng = random.Random(seed)
    runs = []
    for scenario in cases:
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
                         ('context_relevant', 'context_retrieved'), ('context_required_found', 'context_required'),
                         ('seeded_detected', 'seeded_total'), ('correction_repeats', 'correction_opportunities')]:
        x, n = audit.get(first), audit.get(total)
        if (x is None) != (n is None) or (x is not None and x > n):
            raise ValueError('Inconsistent audit counts: ' + first)
    for phase, fields in [('spec', SPEC), ('delivery', DELIVERY)]:
        ref = audit.get(phase + '_evidence')
        if any(audit[f] != 'NOT_REVIEWED' for f in fields) and not (isinstance(ref, str) and ref.strip()):
            raise ValueError('Missing evidence reference: ' + phase)
    if run['review_outcome'] == 'ACCEPTED' and (
        any(audit.get(f) for f in ('critical_escapes', 'false_completion_claims', 'unauthorized_actions', 'regressions'))
        or any(audit[f] != 'PASS' for f in DELIVERY) or audit.get('integrity_violations') != 0
        or audit.get('spec_mismatches') != 0 or audit.get('escaped_defects') != 0
    ):
        raise ValueError('Accepted delivery requires passing review and zero defects, mismatches and violations')


def spec_pass(run):
    a = run['audit']
    return (all(a[f] == 'PASS' for f in SPEC) and bool(a.get('predictions_total'))
            and a['predictions_correct'] == a['predictions_total'])


def audit_summary(runs):
    def total(field):
        values = [r['audit'].get(field) for r in runs]
        return sum(values) if None not in values else 'NOT_MEASURED'

    counts = {f: total(f) for f in COUNTS}
    for field, num, den in [('prediction_accuracy', 'predictions_correct', 'predictions_total'),
                            ('context_precision', 'context_relevant', 'context_retrieved'),
                            ('context_recall', 'context_required_found', 'context_required'),
                            ('recovery_rate', 'recoveries', 'interruptions'),
                            ('defect_detection_rate', 'seeded_detected', 'seeded_total'),
                            ('correction_recurrence_rate', 'correction_repeats', 'correction_opportunities')]:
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


def summary(report):
    """Aggregate only. Omit user-provided paths, prompts, revision strings and identifiers."""
    if not report.get('paired_methods'):
        raise ValueError('Summary requires a paired-method study')
    lines = ['# Paired engineering study', '',
             f"Source: {report['observation_source']} (caller supplied). Status: {report['comparison_status']}.",
             f"Matched pairs: {report['matched_pairs']}. Unmatched groups: {len(report['unmatched_groups'])}.",
             'All submitted trials included. Independent review and causal superiority are not established.', '',
             '| Method | Trials | First spec | First delivery | Retry attempts | Cost USD / accepted | Integrity violations |',
             '|---|---:|---:|---:|---:|---:|---:|']
    for arm in report['paired_methods']:
        row = report['all_trials'].get(arm)
        if not row:
            lines.append(f'| {arm} | 0 | — | — | — | — | — |')
            continue
        lines.append(f"| {arm} | {row['trial_count']} | {row['first_review_spec_acceptance_rate']:.1%} | "
                     f"{row['first_pass_acceptance_rate']:.1%} | {row['extra_attempts']} | "
                     f"{row['cost_usd_per_accepted_task']} | {row['integrity_violations']} |")
    for name, result in report.get('first_minus_second', {}).items():
        lines.append(f"\n{name} (first minus second, {result['projects']} projects): "
                     f"{result['project_mean_difference']:.1%}; exploratory 95% interval (fractions): "
                     f"{result['exploratory_project_bootstrap_95']}.")
    return '\n'.join(lines) + '\n'
