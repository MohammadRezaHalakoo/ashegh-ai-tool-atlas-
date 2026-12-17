"""Public curation receipts and committed live routes remain complete."""
import json,unittest
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class AdditionalPublicSourcesTest(unittest.TestCase):
 def test_catalogue_and_public_receipt(self):
  p=ROOT/'docs/reviews/ADDITIONAL_PUBLIC_SOURCE_RECONCILIATION_2026-12-17.json'
  receipt=json.loads(p.read_bytes())
  rows={x['id']:x for x in receipt['records']}
  self.assertEqual(len(rows),len(receipt['records']))
  self.assertEqual(Counter(x['decision'] for x in rows.values()),receipt['status_counts'])
  catalogue=json.loads((ROOT/'data/public_examples.json').read_bytes())['items']
  ids={x['id'] for x in catalogue}
  self.assertEqual(len(ids),len(catalogue))
  for id,x in rows.items():
   self.assertEqual(x['runtime'],'NOT_RUN')
   self.assertEqual(id in ids,x['decision']=='CURATED_SOURCE_LINK_ONLY')
   self.assertRegex(x['source_pin'],r'^[0-9a-f]{40}$')
  sitemap=(ROOT/'sitemap.xml').read_text()
  for id in ids:
   filename=id.removeprefix('github:').replace('/','--')+'.html'
   self.assertTrue((ROOT/'tools'/filename).is_file(),filename)
   self.assertIn('tools/'+filename+'</loc>',sitemap)
