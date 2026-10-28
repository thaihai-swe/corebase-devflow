"""Measure skill text and context delivery in a temporary project."""
import argparse
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from specharness.engine import add_source, add_task, init
from specharness.routes import SKILLS
from specharness.session import acknowledge, compile_delta


def size(text):
    return {'bytes': len(text.encode('utf-8')), 'characters': len(text),
            'estimated_tokens': (len(text) + 3) // 4}


def report():
    skills = []
    for name in SKILLS:
        folder = ROOT / 'skills' / ('devflow-' + name)
        files = [folder / 'SKILL.md', folder / 'references/procedure.md',
                 folder / 'references/quality-checklist.md']
        files += sorted((folder / 'templates').glob('*.md'))
        texts = [file.read_text(encoding='utf-8') for file in files]
        skills.append({'skill': 'devflow-' + name, 'entry': size(texts[0]),
                       'all_local_resources': size(''.join(texts)),
                       'files': [file.relative_to(ROOT).as_posix() for file in files]})

    with TemporaryDirectory(prefix='devflow-context-cost-') as directory:
        root = Path(directory)
        init(root)
        (root / 'docs').mkdir()
        request = root / 'docs/request.md'
        request.write_text('# Feature request\n\n## Request\n\nAdd a parser.\n\n'
                           '## Details\n\nKeep existing error behavior.\n', encoding='utf-8')
        add_task(root, 'FEAT-001', 'feature', checks=['unit'])
        add_source(root, 'docs/request.md', 'authoritative_project', ['FEAT-001'])
        deliveries = []

        def compile_step(label, skill='devflow-engineering-specify', conversation='chat-001', reset=False):
            context = compile_delta(root, 'FEAT-001', skill,
                                    conversation=conversation, reset=reset)
            if context['status'] != 'READY':
                raise ValueError('Fixture context is incomplete: ' + str(context))
            delivered = size(''.join(source['text'] for source in context['sources']))
            serialized = size(json.dumps(context, indent=2) + '\n')
            deliveries.append({'step': label, 'selected_bytes': context['used_bytes'],
                               'selected_estimated_tokens': context['estimated_tokens'],
                               'delivered_bytes': delivered['bytes'],
                               'delivered_estimated_tokens': delivered['estimated_tokens'],
                               'serialized_result_bytes': serialized['bytes'],
                               'serialized_result_estimated_tokens': serialized['estimated_tokens']})
            return context

        compile_step('First pack')
        pack = compile_step('Repeat before acknowledgment')
        acknowledge(root, 'FEAT-001', 'chat-001', pack['pack_id'])
        pack = compile_step('Repeat after acknowledgment')
        acknowledge(root, 'FEAT-001', 'chat-001', pack['pack_id'])
        pack = compile_step('Other skill reuses source', skill='devflow-product-discover')
        acknowledge(root, 'FEAT-001', 'chat-001', pack['pack_id'])
        compile_step('New conversation', conversation='chat-002')
        compile_step('Reset original conversation', reset=True)

    return {'estimator': 'ceil(characters / 4); not model billing',
            'skills': skills, 'delivery_fixture': deliveries}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    result = report()
    if args.json:
        print(json.dumps(result, indent=2))
        return
    print('| Skill | SKILL.md bytes | SKILL.md estimate | All local resources estimate |')
    print('|---|---:|---:|---:|')
    for row in result['skills']:
        print('| {} | {} | {} | {} |'.format(row['skill'], row['entry']['bytes'],
              row['entry']['estimated_tokens'], row['all_local_resources']['estimated_tokens']))
    print('\n| Fixture step | Selected bytes | Delivered bytes | Delivered estimate | JSON estimate |')
    print('|---|---:|---:|---:|---:|')
    for row in result['delivery_fixture']:
        print('| {} | {} | {} | {} | {} |'.format(row['step'], row['selected_bytes'],
              row['delivered_bytes'], row['delivered_estimated_tokens'],
              row['serialized_result_estimated_tokens']))


if __name__ == '__main__':
    main()
