import ast
import json
import subprocess
import sys
from pathlib import Path

from test_harness import ProjectCase
from specharness import engine
from specharness.routes import HEADINGS

REPOSITORY=Path(__file__).resolve().parent.parent


class CLITests(ProjectCase):
    def cli(self,*args):
        return subprocess.run([sys.executable,'-B','-m','specharness',*args,'--root',str(self.root)],
                              cwd=REPOSITORY,capture_output=True,text=True)

    def test_context_commands_agree_for_same_budget(self):
        self.task(legacy=True);self.write('request.md','behavior')
        engine.add_source(self.root,'request.md','authoritative_project',['FEAT-01'])
        common=['--task','FEAT-01','--skill','devflow-engineering-specify','--budget','20000']
        left=self.cli('context',*common);right=self.cli('compile',*common)
        self.assertEqual((left.returncode,right.returncode),(0,0))
        self.assertEqual(json.loads(left.stdout),json.loads(right.stdout))

    def test_removed_skills_command_is_rejected(self):
        result=self.cli('skills')
        self.assertEqual(result.returncode,2)
        self.assertIn('invalid choice',result.stderr)

    def test_removed_doctor_command_is_rejected(self):
        result=self.cli('doctor')
        self.assertEqual(result.returncode,2)
        self.assertIn('invalid choice',result.stderr)

    def test_unknown_skill_is_accepted(self):
        self.task(legacy=True)
        result=self.cli('compile','--task','FEAT-01','--skill','custom-review')
        self.assertEqual(result.returncode,0,result.stdout)
        self.assertEqual(json.loads(result.stdout)['skill'],'custom-review')

    def test_visualizer_commands_are_removed(self):
        for action in ('visualize','product-page','docs'):
            result=self.cli(action)
            self.assertEqual(result.returncode,2)
            self.assertIn('invalid choice',result.stderr)

    def test_context_explain_does_not_mutate_state(self):
        self.task(legacy=True)
        before=(self.root/'.devflow/project.json').read_bytes()
        result=self.cli('context-explain','--task','FEAT-01','--skill','devflow-engineering-specify','--conversation','chat')
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual(before,(self.root/'.devflow/project.json').read_bytes())

    def test_cli_acknowledgment_and_sessions(self):
        self.task(legacy=True);self.write('request.md','behavior')
        engine.add_source(self.root,'request.md','authoritative_project',['FEAT-01'])
        common=['--task','FEAT-01','--skill','devflow-engineering-specify','--conversation','chat']
        result=self.cli('compile',*common);self.assertEqual(result.returncode,0,result.stderr)
        pack=json.loads(result.stdout)['pack_id']
        result=self.cli('context-ack','--task','FEAT-01','--conversation','chat','--pack',pack)
        self.assertEqual(result.returncode,0,result.stdout)
        result=self.cli('delta',*common)
        self.assertEqual(json.loads(result.stdout)['sources'],[])

    def test_cli_check_arguments_and_artifact_path(self):
        self.task()
        result=self.cli('artifact-register','--id','SPEC-1','--kind','feature_specification','--work-item','FEAT-01','--path','existing/spec.md')
        self.assertEqual(result.returncode,0,result.stdout)
        self.assertEqual(json.loads(result.stdout)['path'],'existing/spec.md')
        command=[sys.executable,'-B','-m','specharness','confirm-check','--root',str(self.root),'--name','unit',
                 '--actor','alice','--input','src/**/*.py','--exclude-input','src/generated.py','--',sys.executable,'-c','pass']
        result=subprocess.run(command,cwd=REPOSITORY,capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)

    def test_strict_workflow_plan_rejects_lightweight(self):
        self.task()
        result=self.cli('workflow-plan','--id','FEAT-01','--profile','lightweight')
        self.assertEqual(result.returncode,1)

    def test_coverage_markdown_is_advisory(self):
        self.task()
        result=self.cli('coverage','--id','FEAT-01','--format','markdown')
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertIn('Advisory only',result.stdout)


class PackageContractTests(ProjectCase):
    def test_delivery_templates_match_output_sections(self):
        from specharness.policy import DELIVERY, OUTPUTS
        from specharness.text_sections import headings
        for skill,kind in zip(DELIVERY,OUTPUTS):
            directory=REPOSITORY/'skills'/('devflow-'+skill)/'templates'
            texts=[p.read_text() for p in directory.glob('*.md')]
            self.assertTrue(any(set(HEADINGS[kind]).issubset({r[2] for r in headings(text)}) for text in texts),skill)

    def test_runtime_syntax_supports_python39(self):
        for file in (REPOSITORY/'specharness').glob('*.py'):
            with self.subTest(file=file.name):ast.parse(file.read_text(),feature_version=9)

    def test_local_documentation_references(self):
        result=subprocess.run([sys.executable,'-B','tools/check_contracts.py'],cwd=REPOSITORY,capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stdout)
