import json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_bytes())
class FollowupSourceReceipt(unittest.TestCase):
 def test_followup_identity_scope_and_reclassification(self):
  r=read('docs/reviews/CREATIVE_FOLLOWUP_2026-12-20.json')
  self.assertEqual(len(r['records']),5)
  a=read('data/public_examples.json')
  actual={x['id'].lower():x for x in (a['items'] if isinstance(a,dict) else a)}
  by={x['title']:x for x in r['records']}
  self.assertIn('github:magnitudedev/magnitude',actual)
  self.assertEqual(by['OpenSEO']['public'],'ADDED_REFERENCE')
  for x in r['records']:
   self.assertEqual(x['runtime'],'NOT_RUN')
   for k in x.get('evidence',[]):
    self.assertRegex(k['blob_sha'],r'^[a-f0-9]{40}$')
    self.assertEqual(k['url'],x['url']+'/blob/'+x['source_pin']+'/'+k['path'])
  if 'public'=='public':
   self.assertNotIn('url',by['Vibe-Trading'])
   self.assertNotIn('github:hkuds/vibe-trading',actual)
   for i in ['github:every-app/open-seo']+r['recategorized_public_ids']:
    self.assertEqual(actual[i]['category'],'SEO & AI Visibility')
  else:
   self.assertEqual(actual['github:hkuds/vibe-trading']['status'],'HOLD')
   self.assertFalse(actual['github:every-app/open-seo']['review']['install_approved'])
