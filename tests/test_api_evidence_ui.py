import json,re,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class APIEvidenceUi(unittest.TestCase):
    def test_scope_and_syntax(self):
        page=(ROOT/'free-ai-api/index.html').read_text()
        for field in ('Provider-specific model ID','not a model-specific endpoint','Dynamic or unresolved','Unknown / not verified','After-quota token price','Provider quota','Privacy verification','id="kind"'):
            self.assertIn(field,page)
        js=re.search(r'<script>([\s\S]*?)</script>',page).group(1)
        subprocess.run(['node','--check'],input=js,text=True,check=True)
    def test_no_approval(self):
        d=json.loads((ROOT/'data/free_ai_model_api.json').read_text())
        self.assertTrue(all(r.get('approved_for_execution') is False for k in ('providers','models','routes') for r in d[k]))
if __name__=='__main__':unittest.main()
