import json
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]
class BootstrapAcceptanceBoundary(unittest.TestCase):
 def test_bilingual_fixture_scope_and_token_limit(self):
  d=json.loads((ROOT/'bootstrap/config.json').read_bytes())
  m=[x for x in d['modules'] if x['title']['en']=='Acceptance: verify before activation']
  self.assertEqual(len(m),1)
  self.assertIn('do not prove model invocation',m[0]['text']['en'])
  self.assertIn('No token savings are claimed',m[0]['text']['en'])
  self.assertIn('کاهش مصرف ادعا نشده',m[0]['text']['fa'])
  s=(ROOT/'project-bootstrap/index.html').read_text()
  self.assertIn(m[0]['title']['en'],s)
  self.assertNotIn('atlas_runtime.fixture_acceptance',s)
  self.assertNotIn('fixture-acceptance-2026-12-20.json',s)
