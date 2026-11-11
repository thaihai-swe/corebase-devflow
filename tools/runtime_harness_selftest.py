"""Regression checks for central, host-independent DevFlow harness installation.

Kept in tools/: the adopter intentionally does not receive a tests/ directory.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from install_skills import (KIT, MANIFEST, SHARED_HOME, RUNTIME_SOURCES, install)
from context_harness import (assure_plan, bounded_json, context_metrics,
                             handoff_preflight, inspect_excerpt, plan, safe_file)
from validate_artifacts import check_context_metrics


class CentralRuntimeTests(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        (self.root/'milestones/M1-core-runtime/features/M1-F01-lifecycle').mkdir(parents=True)
        (self.root/'src').mkdir()
        (self.root/'src/auth.py').write_text('def expire_session():\n    return 42\n', encoding='utf-8')
        (self.root/'milestones/M1-core-runtime/features/M1-F01-lifecycle/feature.md').write_text('REQ-01\nAC-01\n')
        self.request = {'objective': 'Design session expiration', 'bindings': {
            'feature_specification': {'paths': ['milestones/M1-core-runtime/features/M1-F01-lifecycle/feature.md'], 'reason': 'Feature scope'},
            'acceptance_criteria': {'paths': ['milestones/M1-core-runtime/features/M1-F01-lifecycle/feature.md'], 'reason': 'Acceptance criteria'},
            'architecture_constraints': {'applicable': False},
            'existing_code_and_tests': {'applicable': False}}}

    def launcher(self, *args, cwd=None):
        return subprocess.run([str(self.root/'.corebase-devflow/bin/corebase-devflow'), *args],
                              cwd=str(cwd or self.root), text=True, capture_output=True, timeout=15)

    def apply(self, host='codex'):
        return install(self.root, host, 'apply', initialize=False)

    def test_allowlisted_runtime_and_central_manifest(self):
        self.apply()
        state=json.loads((self.root/MANIFEST).read_text())
        self.assertEqual(state['schema'], 2)
        self.assertEqual(set(state['hosts']), {'.agents'})
        self.assertEqual(len(state['shared']['files']), len(RUNTIME_SOURCES) + len(list((KIT/'shared').rglob('*.*'))))
        for name in RUNTIME_SOURCES:
            locator=f'.corebase-devflow/{name}'
            self.assertEqual(state['shared']['files'][locator], hashlib.sha256((self.root/locator).read_bytes()).hexdigest())
        self.assertFalse((self.root/'.agents/tools').exists())
        self.assertFalse((self.root/'.agents/shared').exists())
        self.assertFalse((self.root/'.agents/skills/devflow-product-init/agents/openai.yaml').exists())
        self.assertFalse((self.root/'tests').exists())
        self.assertTrue(os.access(self.root/'.corebase-devflow/bin/corebase-devflow', os.X_OK))
        self.assertFalse((self.root/'.corebase-devflow/validators/install_skills.py').exists())
        install(self.root, 'codex', 'validate', initialize=False)
        install(self.root, 'codex', 'uninstall', initialize=False)
        self.assertFalse((self.root/MANIFEST).exists())
        self.assertFalse((self.root/'.corebase-devflow/context_harness/cli.py').exists())

    def test_launcher_context_plan_inspect_symbol_metrics_validate(self):
        self.apply()
        (self.root/'request.json').write_text(json.dumps(self.request))
        r=self.launcher('context','plan','--skill','devflow-engineering-design',
                        '--work-id','M1-F01','--request','request.json')
        self.assertEqual(r.returncode, 0, r.stdout+r.stderr)
        receipt=json.loads(r.stdout)
        self.assertEqual(receipt['context_assurance']['coverage_status'], 'READY_AS_DECLARED')
        (self.root/'receipt.json').write_text(json.dumps(receipt))
        self.assertEqual(self.launcher('context','assure','--record','receipt.json').returncode, 0)
        self.assertEqual(self.launcher('context','inspect','--file','src/auth.py','--lines','2').returncode, 0)
        self.assertEqual(self.launcher('context','symbol','--file','src/auth.py','--name','expire_session').returncode, 0)
        (self.root/'sel.json').write_text(json.dumps({'excerpts':[{'path':'src/auth.py','start_line':1,'end_line':2}]}))
        m=self.launcher('context','metrics','--selection','sel.json')
        self.assertEqual(m.returncode, 0, m.stdout+m.stderr)
        self.assertEqual(json.loads(m.stdout)['host_reported_input_tokens'], 'NOT_MEASURED')
        self.assertEqual(self.launcher('validate','artifacts','--help').returncode, 0)
        self.assertEqual(self.launcher('--help').returncode, 0)
        self.assertEqual(self.launcher('unknown').returncode, 2)

    def test_second_host_uses_shared_runtime(self):
        self.apply('codex')
        self.apply('claude')
        state=json.loads((self.root/MANIFEST).read_text())
        self.assertEqual(set(state['hosts']), {'.agents','.claude'})
        self.assertTrue((self.root/'.claude/skills/devflow-product-init/SKILL.md').is_file())
        self.assertFalse((self.root/'.claude/tools').exists())
        self.assertEqual(self.launcher('context','symbol','--file','src/auth.py','--name','expire_session').returncode, 0)
        install(self.root,'codex','uninstall',initialize=False)
        self.assertTrue((self.root/'.corebase-devflow/context_harness/cli.py').is_file())
        self.assertTrue((self.root/'.claude/skills/devflow-product-init/SKILL.md').is_file())
        self.assertEqual(self.launcher('context','plan','--skill','devflow-engineering-design',
                          '--work-id','M1-F01','--request','request.json').returncode, 1)  # missing request
        install(self.root,'claude','validate',initialize=False)
        install(self.root,'claude','uninstall',initialize=False)
        self.assertFalse((self.root/MANIFEST).exists())

    def test_modified_owned_file_blocks_uninstall_and_upgrade(self):
        self.apply()
        f=self.root/'.corebase-devflow/context_harness/cli.py'
        f.write_text(f.read_text()+'\n# project change\n')
        for mode in ('uninstall','apply'):
            with self.assertRaisesRegex(ValueError, 'Installation blocked'):
                install(self.root,'codex',mode,initialize=False)
        self.assertTrue((self.root/MANIFEST).exists())

    def test_unowned_shared_file_and_path_symlink_block(self):
        (self.root/'.corebase-devflow/context_harness').mkdir(parents=True)
        (self.root/'.corebase-devflow/context_harness/cli.py').write_text('project owned')
        with self.assertRaisesRegex(ValueError, 'Installation blocked'):
            self.apply()
        (self.root/'.corebase-devflow/context_harness/cli.py').unlink()
        (self.root/'.agents').symlink_to(self.root/'.corebase-devflow')
        with self.assertRaises(ValueError): self.apply()

    def test_dry_run_and_no_host_mutation(self):
        before=set(self.root.rglob('*'))
        result=install(self.root,'codex','dry-run',initialize=False)
        self.assertIn('.corebase-devflow/bin/corebase-devflow', {e['path'] for e in result['files']})
        self.assertEqual(set(self.root.rglob('*')),before)

    def test_bad_manifest_rejected(self):
        (self.root/'.corebase-devflow').mkdir()
        (self.root/MANIFEST).write_text('{"schema":2,"hosts":{".agents":{"files":{"../bad":"deadbeef"}}},"shared":{"files":{}}}')
        with self.assertRaises(ValueError): self.apply()

    def test_legacy_host_migration_only_owned_files(self):
        host=self.root/'.agents'; (host/'tools').mkdir(parents=True)
        (host/'skills').mkdir()
        legacy=host/'tools/context_harness.py'
        legacy.write_text('legacy helper')
        record={'.agents/tools/context_harness.py': hashlib.sha256(legacy.read_bytes()).hexdigest()}
        (host/'.devflow-skills.json').write_text(json.dumps({'files':record}))
        self.apply()
        self.assertFalse(legacy.exists())
        self.assertFalse((host/'.devflow-skills.json').exists())
        self.assertTrue((self.root/'.corebase-devflow/bin/corebase-devflow').exists())

    def test_legacy_modified_blocks_migration(self):
        host=self.root/'.agents'; (host/'tools').mkdir(parents=True)
        legacy=host/'tools/context_harness.py'; legacy.write_text('modified')
        (host/'.devflow-skills.json').write_text(json.dumps({'files': {'.agents/tools/context_harness.py': '0'*64}}))
        with self.assertRaisesRegex(ValueError,'Installation blocked'): self.apply()

    def test_executes_read_only_with_no_bytecode(self):
        self.apply()
        before={str(p.relative_to(self.root)):hashlib.sha256(p.read_bytes()).hexdigest()
                for p in self.root.rglob('*') if p.is_file()}
        r=self.launcher('context','inspect','--file','src/auth.py')
        self.assertEqual(r.returncode,0,r.stderr)
        after={str(p.relative_to(self.root)):hashlib.sha256(p.read_bytes()).hexdigest()
               for p in self.root.rglob('*') if p.is_file()}
        self.assertEqual(before,after)
        self.assertFalse(list((self.root/'.corebase-devflow').rglob('__pycache__')))

    def test_blocked_context_and_bad_paths(self):
        self.apply()
        self.request['bindings'].pop('acceptance_criteria')
        (self.root/'request.json').write_text(json.dumps(self.request))
        r=self.launcher('context','plan','--skill','devflow-engineering-design',
                        '--work-id','M1-F01','--request','request.json')
        self.assertEqual(r.returncode,2,r.stdout+r.stderr)
        r=self.launcher('context','inspect','--file','../outside')
        self.assertEqual(r.returncode,1,r.stdout+r.stderr)

    def test_short_name_via_opt_in_path(self):
        self.apply()
        env=os.environ.copy()
        env['PATH']=str(self.root/'.corebase-devflow/bin')+os.pathsep+env.get('PATH','')
        run=subprocess.run(['corebase-devflow','context','symbol','--file','src/auth.py',
                            '--name','expire_session'],cwd=self.root,env=env,
                           capture_output=True,text=True,timeout=10)
        self.assertEqual(run.returncode,0,run.stderr+run.stdout)
        self.assertEqual(json.loads(run.stdout)['retrieval'],'python-ast')

    def test_installed_skill_paths_resolve_to_shared_runtime(self):
        self.apply()
        skill=(self.root/'.agents/skills/devflow-development-implement/SKILL.md').read_text()
        self.assertIn('.corebase-devflow/shared/context-selection.md',skill)
        self.assertIn('.corebase-devflow/bin/corebase-devflow context',skill)
        self.assertNotIn('../../tools/context_harness.py',skill)

    def test_both_hosts_can_validate_and_reapply(self):
        self.apply('codex')
        self.apply('claude')
        install(self.root,'codex','validate',initialize=False)
        install(self.root,'claude','validate',initialize=False)
        self.apply('codex')
        state=json.loads((self.root/MANIFEST).read_text())
        self.assertEqual(len(state['hosts']),2)
        self.assertTrue((self.root/'.corebase-devflow/bin/corebase-devflow').is_file())

    def test_modified_secondary_host_blocks_only_its_uninstall(self):
        self.apply('codex')
        self.apply('claude')
        path=self.root/'.claude/skills/devflow-product-init/SKILL.md'
        path.write_text(path.read_text()+'\ncustom')
        with self.assertRaisesRegex(ValueError,'Installation blocked'):
            install(self.root,'claude','uninstall',initialize=False)
        install(self.root,'codex','uninstall',initialize=False)
        self.assertTrue((self.root/'.corebase-devflow/bin/corebase-devflow').exists())

    def test_launcher_from_other_cwd_uses_project_root(self):
        self.apply()
        r=self.launcher('context','symbol','--file','src/auth.py','--name','expire_session',cwd=self.root/'src')
        self.assertEqual(r.returncode,0,r.stdout+r.stderr)


if __name__=='__main__':
    unittest.main(verbosity=2)
