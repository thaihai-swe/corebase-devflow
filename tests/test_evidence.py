import json
import sys

from test_harness import ProjectCase
from specharness import engine
from specharness.check_inputs import stale_reason
from specharness.providers import run_provider
from specharness.state import ContractError, load, save
from specharness.verification_config import confirm, provider_inputs


class EvidenceTests(ProjectCase):
    def test_preupgrade_provider_evidence_remains_usable_for_legacy_task(self):
        self.task(legacy=True)
        db=load(self.root)
        db['tasks']['FEAT-01']['provider_checks']=[{'provider':'old','action':'run'}]
        db['evidence']['FEAT-01']={
            'unit':{'status':'PASS','verified':True,'source_sha256':{}},
            'provider:old:run':{'status':'PASS','verified':True,'source_sha256':{}}}
        save(self.root,db)
        self.assertEqual(engine.gate(self.root,'FEAT-01')['status'],'PASS')

    def configure(self, command=None, inputs=None, excludes=None):
        self.task()
        self.write('src/app.py', 'value = 1\n')
        self.command=command or [sys.executable, '-c', 'pass']
        confirm(self.root,'unit',self.command,'reviewer',inputs or ['src/**/*.py'],excludes)

    def execute(self):
        return engine.run_check(self.root,'FEAT-01','unit',self.command)

    def reason(self):
        db=load(self.root)
        return stale_reason(self.root,db,'FEAT-01','unit',db['evidence']['FEAT-01']['unit'])

    def test_strict_requires_inputs(self):
        self.task()
        with self.assertRaisesRegex(ContractError,'input patterns'):
            engine.run_check(self.root,'FEAT-01','unit',[sys.executable,'-c','pass'])

    def test_mutation_makes_evidence_stale(self):
        self.configure();self.execute()
        self.write('src/app.py','value = 2\n')
        self.assertIsNotNone(self.reason())

    def test_new_matching_file_makes_evidence_stale(self):
        self.configure();self.execute()
        self.write('src/new.py','value = 2\n')
        self.assertIsNotNone(self.reason())

    def test_deleted_input_makes_evidence_stale(self):
        self.configure();self.execute()
        (self.root/'src/app.py').unlink()
        self.assertIsNotNone(self.reason())

    def test_renamed_input_makes_evidence_stale(self):
        self.configure();self.execute()
        (self.root/'src/app.py').rename(self.root/'src/renamed.py')
        self.assertIsNotNone(self.reason())

    def test_unrelated_and_excluded_files_do_not_invalidate(self):
        self.configure(excludes=['src/generated.py']);self.execute()
        self.write('readme.md','changed');self.write('src/generated.py','generated')
        self.assertIsNone(self.reason())

    def test_recursive_exclusions_cover_root_and_nested_files(self):
        self.configure(excludes=['src/**/generated.py']);self.execute()
        self.write('src/generated.py','generated');self.write('src/nested/generated.py','generated')
        self.assertIsNone(self.reason())

    def test_project_directory_can_be_an_explicit_input(self):
        self.configure(inputs=['.']);self.execute()
        self.assertIsNone(self.reason())

    def test_input_change_during_execution_blocks_result(self):
        self.configure([sys.executable,'-c',"from pathlib import Path; Path('src/new.py').write_text('new')"])
        self.assertEqual(self.execute()['status'],'BLOCKED')
        self.assertFalse(load(self.root)['evidence']['FEAT-01']['unit']['verified'])

    def test_nonzero_exit_is_recorded_as_failure(self):
        self.configure([sys.executable,'-c','raise SystemExit(7)'])
        result=self.execute()
        self.assertEqual((result['status'],result['exit_code']),('FAIL',7))
        self.assertFalse(load(self.root)['evidence']['FEAT-01']['unit']['verified'])

    def test_timeout_is_recorded_as_blocked(self):
        self.configure([sys.executable,'-c','import time; time.sleep(2)'])
        result=engine.run_check(self.root,'FEAT-01','unit',self.command,timeout=1)
        self.assertEqual(result['status'],'BLOCKED')
        self.assertIn('run_id',result)

    def test_command_configuration_change_is_stale(self):
        self.configure();self.execute()
        confirm(self.root,'unit',[sys.executable,'-c','print(1)'],'reviewer',['src/**/*.py'])
        self.assertIsNotNone(self.reason())

    def test_missing_pattern_fails_before_execution(self):
        self.configure(inputs=['absent/*.py'])
        with self.assertRaisesRegex(ContractError,'matches no files'):self.execute()
        self.assertNotIn('FEAT-01',load(self.root)['evidence'])

    def test_unsafe_pattern_is_rejected(self):
        self.task()
        for pattern in ('../outside','/tmp/outside','.devflow/project.json'):
            with self.subTest(pattern=pattern), self.assertRaises(ContractError):
                confirm(self.root,'unit',[sys.executable,'-c','pass'],'reviewer',[pattern])

    def test_source_added_after_execution_is_stale(self):
        self.configure();self.execute()
        self.write('requirements.md','new')
        engine.add_source(self.root,'requirements.md','authoritative_project',['FEAT-01'])
        self.assertIsNotNone(self.reason())

    def test_execution_history_is_retained(self):
        self.configure();self.execute();self.execute()
        db=load(self.root)
        self.assertEqual(len(db['evidence_runs']),2)
        self.assertIn(db['evidence']['FEAT-01']['unit']['run_id'],db['evidence_runs'])

    def test_provider_uses_same_snapshot_and_detects_command_change(self):
        engine.add_task(self.root,'FEAT-01',checks=['unit'],provider_checks=['python:run'])
        self.write('src/app.py','value=1')
        provider_inputs(self.root,'FEAT-01','python','run',['src/**/*.py'])
        registry={'providers':[{'id':'python','category':'review','executable':sys.executable,
                               'actions':{'run':[sys.executable,'-c','pass']}}]}
        self.write('.devflow/providers.json',json.dumps(registry))
        result=run_provider(self.root,'python','run',task='FEAT-01')
        self.assertEqual(result['status'],'PASS')
        db=load(self.root);ev=db['evidence']['FEAT-01']['provider:python:run']
        self.assertIn('src/app.py',ev['input_sha256'])
        registry['providers'][0]['actions']['run']=[sys.executable,'-c','print(1)']
        self.write('.devflow/providers.json',json.dumps(registry))
        self.assertTrue(any('Provider command changed' in p for p in engine.gate(self.root,'FEAT-01')['problems']))

    def test_provider_change_during_run_blocks_result(self):
        engine.add_task(self.root,'FEAT-01',checks=['unit'],provider_checks=['python:run'])
        self.write('src/app.py','value=1')
        provider_inputs(self.root,'FEAT-01','python','run',['src/**/*.py'])
        command=[sys.executable,'-c',"from pathlib import Path; Path('src/extra.py').write_text('new')"]
        self.write('.devflow/providers.json',json.dumps({'providers':[{'id':'python','category':'review','executable':sys.executable,'actions':{'run':command}}]}))
        self.assertEqual(run_provider(self.root,'python','run',task='FEAT-01')['status'],'BLOCKED')
