"""Shared minimal ledger; deep-copy before modifying."""

SAMPLE_LEDGER = {
    'schema_version': '2',
    'work_id': 'FEAT-001',
    'plan': {
        'revision': 1,
        'approval': 'NOT_APPROVED',
        'sources': {'requirements': 'requirements.md', 'design': None, 'tests': None},
    },
    'tasks': [
        {
            'id': 'T001',
            'title': 'Add validator',
            'spec': {
                'objective': 'Validate input payload',
                'ac': ['AC-001'],
                'tests': ['TEST-001'],
                'depends_on': [],
                'targets': ['src/app.py'],
                'preserve': ['Existing public API'],
                'exclude': ['migrations/'],
                'completion': ['Unit test passes'],
                'stop_conditions': ['Scope expands'],
            },
            'execution': {
                'status': 'pending',
                'changed_files': [],
                'checks': [],
                'blockers': [],
                'revision': None,
            },
            'verification': {'status': 'not_run', 'report': None, 'revision': None},
        }
    ],
}
