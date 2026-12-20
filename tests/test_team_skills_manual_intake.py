"""All ten submitted groups have a traceable, bounded disposition."""
import json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def data(path):return json.loads((ROOT/path).read_bytes())
class TestTeamSkillsIntake(unittest.TestCase):
 def test_sixty_accounted_and_unique(self):
  receipt=data('docs/reviews/TEAM_SKILLS_2026-12-20_SOURCE_RECEIPT.json')
  rows=receipt['records']
  self.assertEqual(len(rows),60)
  self.assertEqual(len({r['title'] for r in rows}),60)
  self.assertEqual(set(r['position'] for r in rows),set(range(1,61)))
  self.assertEqual(len(receipt['groups']),10)
  for g in receipt['groups']:self.assertEqual(sum(r['group']==g for r in rows),6)
  self.assertEqual(sum(receipt['dispositions'].values()),60)
  registry=data('data/public_examples.json')['items']
  actual={k['id']:k for k in registry}
  for x in rows:
   with self.subTest(tool=x['title']):
    self.assertEqual(x['runtime'],'NOT_RUN')
    if x.get('source_pin'):
     self.assertRegex(x['source_pin'],r'^[0-9a-f]{40}$')
     for e in x.get('evidence',[]):
      self.assertRegex(e['blob_sha'],r'^[0-9a-f]{40}$')
      self.assertEqual(e['url'],x['url']+'/blob/'+x['source_pin']+'/'+e['path'])
    if x["public"] in ("ADDED_REFERENCE","ALREADY_LISTED"):
     self.assertIn(x["id"],actual)
    elif x.get("id"):
     self.assertNotIn(x["id"],actual)
    self.assertNotIn("private_registry_id",x)
