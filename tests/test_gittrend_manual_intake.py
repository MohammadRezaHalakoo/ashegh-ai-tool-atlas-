"""Validate the static GitTrend intake boundary, provenance and catalogue integration."""
import json,re,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(path):
 return json.loads((ROOT/path).read_bytes())
class GitTrendManualIntake(unittest.TestCase):
 def test_catalogue_and_evidence(self):
  rows=read('docs/reviews/GITTREND_2026-12-19_SOURCE_RECEIPT.json')['records']
  self.assertEqual([x['position'] for x in rows],list(range(1,11)))
  self.assertEqual(len({x['id'] for x in rows}),10)
  catalogue=read('data/public_examples.json')['items']
  ids={x['id'] for x in catalogue}
  self.assertEqual(len(ids),len(catalogue))
  for x in rows:
   with self.subTest(id=x['id']):
    self.assertEqual(x['runtime'],'NOT_RUN')
    if x['source_pin']:
     self.assertRegex(x['source_pin'],r'^[a-f0-9]{40}$')
     self.assertGreaterEqual(len(x['evidence']),2)
     for y in x['evidence']:
      self.assertRegex(y['blob_sha'],r'^[a-f0-9]{40}$')
      self.assertEqual(y['url'],x['url']+'/blob/'+x['source_pin']+'/'+y['path'])
    self.assertEqual(x['id'] in ids,x['public'] in ['ALREADY_LISTED', 'CURATED_SOURCE_LINK_ONLY'])
