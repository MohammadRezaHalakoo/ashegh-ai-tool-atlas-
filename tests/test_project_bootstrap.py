import json, subprocess, unittest, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class BootstrapTests(unittest.TestCase):
    def test_build_and_scope(self):
        c=json.loads((ROOT/'bootstrap/config.json').read_text())
        script=ROOT/('collectors/build_project_bootstrap.py' if c['private'] else 'scripts/build_project_bootstrap.py')
        subprocess.run([sys.executable,str(script)],check=True)
        page=(ROOT/('dashboard/project-bootstrap.html' if c['private'] else 'project-bootstrap/index.html')).read_text()
        self.assertIn('Atlas Universal Project Bootstrap',page)
        self.assertIn('id="language"',page)
        self.assertIn('id="commands"',page)
        self.assertIn('id="prompt"',page)
        if c['private']:
            manifest=json.loads((ROOT/'releases/atlas-codex-skills/v1.1/manifest.json').read_text())
            self.assertEqual(c['profiles'],manifest['profiles'])
            self.assertEqual(len(c['registry']),13)
        else:
            for forbidden in ('ashegh-universal-agent-intelligence','TRUST Service Hub','registry/tools.json','8035bda2699f02843'):
                self.assertNotIn(forbidden,page)
            self.assertIn('project-bootstrap/',(ROOT/'scripts/build_tool_pages.py').read_text())
            self.assertIn('cp -r project-bootstrap _site/project-bootstrap',(ROOT/'.github/workflows/pages.yml').read_text())
    def test_real_js_runtime(self):
        subprocess.run(['node',str(ROOT/'bootstrap/test-ui.cjs')],check=True)
if __name__=='__main__':unittest.main()
