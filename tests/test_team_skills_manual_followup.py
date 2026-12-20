"""Follow-up card coverage, aliases and source-only catalogue boundaries."""
import json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def data(path):return json.loads((ROOT/path).read_bytes())
class TestTeamSkillsFollowup(unittest.TestCase):
 def test_card_source_reconciliation(self):
  r=data('docs/reviews/TEAM_SKILLS_FOLLOWUP_2026-12-20_SOURCE_RECEIPT.json')
  a={x['title'] for x in data(r['prior_receipt'])['records']}
  b={x['title']:x for x in r['records']}
  self.assertEqual(len(r['cards']),60)
  self.assertEqual(len(b),53)
  self.assertEqual(len(a & b.keys()),32)
  self.assertEqual(len(a | b.keys()),81)
  for c in r['cards']:self.assertIn(c['canonical_title'],b)
  registry=data('data/public_examples.json')['items']
  actual={k['id']:k for k in registry}
  for x in b.values():
   with self.subTest(tool=x['title']):
    self.assertEqual(x['runtime'],'NOT_RUN')
    if x.get('source_pin'):
     self.assertRegex(x['source_pin'],r'^[0-9a-f]{40}$')
     for e in x.get('evidence',[]):
      self.assertRegex(e['blob_sha'],r'^[0-9a-f]{40}$')
      self.assertEqual(e['url'],x['url']+'/blob/'+x['source_pin']+'/'+e['path'])
    if x["public"] in ("ADDED_REFERENCE","ALREADY_LISTED"):
     self.assertIn(x["id"],actual)
    else:
     self.assertNotIn("url",x)
    self.assertNotIn("private_registry_id",x)
