import hashlib, json, subprocess, unittest, sys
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
    def test_design_system_and_rebuild(self):
        c=json.loads((ROOT/'bootstrap/config.json').read_text())
        script=ROOT/('collectors/build_project_bootstrap.py' if c['private'] else 'scripts/build_project_bootstrap.py')
        target=ROOT/('dashboard/project-bootstrap.html' if c['private'] else 'project-bootstrap/index.html')
        subprocess.run([sys.executable,str(script)],check=True)
        page=target.read_text()
        subprocess.run([sys.executable,str(script)],check=True)
        self.assertEqual(page,target.read_text())
        for marker in ('class="dark top"','class="wrap nav"','class="brand"','class="navlinks"','aria-current="page"','class="dark subhero bootstrap-hero"','class="wrap main bootstrap-main"','class="card field"','class="wrap foot"','href="#config"','id="language"'):
            self.assertIn(marker,page)
        self.assertNotIn('__NAV__',page)
        self.assertNotIn('#101b29',page)
        if c['private']:
            css=(ROOT/'bootstrap/atlas.css').read_text()
            self.assertIn(css,page)
            self.assertNotIn('rel="stylesheet"',page)
            self.assertIn('href="index.html"',page)
        else:
            css=(ROOT/'assets/atlas.css').read_text()
            self.assertIn('href="../assets/atlas.css?v='+hashlib.sha256((ROOT/'assets/atlas.css').read_bytes()).hexdigest()[:12]+'"',page)
            for route in ('../#catalogue','../compare/index.html','../tools/index.html','../project-bootstrap/index.html'):
                self.assertIn('href="'+route+'"',page)
        for marker in ('--forest-2:#102e27','--cream:#f7f6ed','--mint:#c3efaa','@media(max-width:540px)','[dir=rtl] .bootstrap-main #prompt'):
            self.assertIn(marker,css)
    def test_optional_overview_preserves_existing_contract(self):
        template=(ROOT/'bootstrap/template.html').read_text()
        if json.loads((ROOT/'bootstrap/config.json').read_text())['private']:
            return
        self.assertIn('<details class="bootstrap-overview" id="bootstrap-overview">',template)
        self.assertNotIn('id="bootstrap-overview" open',template)
        for anchor in ('config-title','blueprint-title','security-title','seo-title'):
            self.assertIn('href="#'+anchor+'"',template)
            self.assertIn('id="'+anchor+'"',template)
        self.assertIn('not installed tools or completed tests',template)
        self.assertIn('Required · release HOLD',template)
        self.assertIn('prefers-reduced-motion:reduce',template)
    def test_team_contract_preserves_bootstrap(self):
        c=json.loads((ROOT/'bootstrap/config.json').read_text())
        self.assertEqual(c['teamOverlay']['schema_version'],'atlas-team-ownership/v1')
        self.assertEqual(set(c['teamOverlay']['mapping']),{b['id'] for b in c['projectBlueprints']})
        self.assertEqual(len(c['securityOverlay']['common'])+sum(len(layer['gates']) for layer in c['securityOverlay']['layers']),25)
        self.assertIn('id="team-ownership"',(ROOT/'bootstrap/template.html').read_text())
    def test_real_js_runtime(self):
        subprocess.run(['node',str(ROOT/'bootstrap/test-ui.cjs')],check=True)
if __name__=='__main__':unittest.main()

