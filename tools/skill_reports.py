"""Compare saved NVIDIA SkillEvaluator Tier 1 reports. No model, network or scanner invocation."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'runtime'))
from devflow_runtime.common import bounded_read, json_object, project_file  # noqa: E402
from devflow_runtime.validators.contracts import REQUIRED_SKILLS  # noqa: E402

SEVERITIES = ('critical', 'high', 'medium', 'low')
MAX_REPORT = 8 * 1024 * 1024


def observation(directory, name):
    path = project_file(directory.resolve(), f'{name}/skillevaluator-tier1.json')
    if not path.is_file():
        raise ValueError(f'{name}: missing report')
    raw = bounded_read(path, MAX_REPORT + 1)
    if len(raw) > MAX_REPORT:
        raise ValueError(f'{name}: report exceeds 8 MiB')
    report = json_object(raw)
    quality, = report['quality_summary']
    workflow = report['workflow']
    score = quality['overall_score']
    config = report['quality_config']
    counts = {key: report['severity_counts'][key] for key in SEVERITIES}
    checks = report['results']
    if (not all(isinstance(value, str) and value for value in
                (report['version'], report['policy']['digest'], config['digest']))
            or type(config['min_score']) is not int or not 0 <= config['min_score'] <= 100
            or quality['skill_name'] != name or Path(report['target_path']).name != name
            or workflow['tier'] != 1 or workflow['stages']['llm']['status'] != 'skipped'
            or report['overall_status'] not in ('passed', 'failed')
            or report['incomplete_scans'] or report['total_skipped'] != 0 or not checks
            or len(checks) != report['total_validators']
            or any(row['skipped'] or row['status'] not in ('passed', 'failed') for row in checks)
            or type(score) not in (int, float) or not 0 <= score <= 100
            or any(type(n) is not int or n < 0 for n in counts.values())):
        raise ValueError(f'{name}: incomplete or incompatible Tier 1 report')
    settings = (report['version'], report['policy']['digest'], config['digest'], config['min_score'],
                sorted(row['validator'] for row in checks))
    passed = (report['overall_passed'] is True and report['overall_status'] == 'passed'
              and all(r['passed'] is True and r['status'] == 'passed' for r in checks)
              and score >= config['min_score'] and not counts['critical'] and not counts['high'])
    return settings, {'score': score, 'findings': counts, 'passed': passed}


def compare(candidate, baseline=None):
    rows = {}
    settings = None
    for name in sorted(REQUIRED_SKILLS):
        config, current = observation(candidate, name)
        if settings is None:
            settings = config
        if settings != config:
            raise ValueError(f'{name}: mixed evaluation settings')
        row = {'candidate': current, 'review': not current['passed']}
        if baseline is not None:
            previous_config, previous = observation(baseline, name)
            if config != previous_config:
                raise ValueError(f'{name}: evaluator, policy, threshold or checks differ')
            increased = [k for k in SEVERITIES if current['findings'][k] > previous['findings'][k]]
            delta = round(current['score'] - previous['score'], 2)
            row.update(baseline=previous, score_change=delta, increased_severities=increased,
                       review=row['review'] or current['score'] < previous['score'] or bool(increased))
        rows[name] = row
    return {'scope': 'NVIDIA_TIER1_STATIC', 'version': settings[0], 'policy': settings[1],
            'quality_config': settings[2], 'min_score': settings[3], 'skills': rows,
            'status': 'REVIEW_REQUIRED' if any(r['review'] for r in rows.values()) else 'PASS',
            'behavioral_effect': 'NOT_MEASURED'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('--baseline', type=Path)
    args = parser.parse_args()
    try:
        result = compare(args.candidate, args.baseline)
    except (OSError, ValueError, KeyError, TypeError, RecursionError) as exc:
        parser.error(f'Cannot compare reports: {exc}')
    print(json.dumps(result, indent=2))
    return 3 if result['status'] == 'REVIEW_REQUIRED' else 0


if __name__ == '__main__':
    raise SystemExit(main())
