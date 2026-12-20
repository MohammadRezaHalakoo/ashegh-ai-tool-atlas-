import json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_bytes())
class CreativeIntakeReceipt(unittest.TestCase):
 def test_source_dispositions_are_bound_and_nonoperational(self):
  r=read('docs/reviews/CREATIVE_INTAKE_AND_DOMAINS_2026-12-20.json')
  self.assertEqual(len(r['records']),13)
  self.assertEqual(sum(x['scope']=='images' for x in r['records']),10)
  rows=read('data/public_examples.json')
  actual={x['id'].lower():x for x in (rows['items'] if isinstance(rows,dict) else rows)}
  for x in r['records']:
   self.assertEqual(x['runtime'],'NOT_RUN')
   d=x['public']
   if d.startswith('EXCLUDED_') or d.endswith('NO_REVIEW') or ('public'=='public' and d=='HOLD'):
    self.assertFalse(set(x)&{'url','source_pin','evidence','id'})
    continue
   self.assertIn(x['id'],actual)
   self.assertRegex(x['source_pin'],r'^[a-f0-9]{40}$')
   self.assertTrue(any(e['path'].startswith('LICENSE') for e in x['evidence']))
   self.assertTrue(any(e['path'].startswith('README') for e in x['evidence']))
   for e in x['evidence']:
    self.assertRegex(e['blob_sha'],r'^[a-f0-9]{40}$')
    self.assertEqual(e['url'],x['url']+'/blob/'+x['source_pin']+'/'+e['path'])
   if 'public'=='private' and d.startswith('ADDED_'):
    self.assertEqual(actual[x['id']]['status'],d.removeprefix('ADDED_'))
    self.assertFalse(actual[x['id']]['review']['install_approved'])
