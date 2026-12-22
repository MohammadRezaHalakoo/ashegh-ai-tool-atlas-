"""Partial release must preserve production lexical search core byte-for-byte."""
import hashlib,re,unittest,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class Parity(unittest.TestCase):
 def test_original_core_unchanged(self):
  p=re.search(r'<script id="atlas-search-core">[\s\S]*?</script>',(ROOT/'index.html').read_text()).group(0)
  self.assertEqual(hashlib.sha256(p.encode()).hexdigest(),'8ea024eeb1dd4b9d0c657eee795779053101ee9fae13b67df19e8ea0eb98fb9f')
  self.assertIn('AtlasSearch.select(entries,q.value,filters,snapshots).filter(passesEvidence)',(ROOT/'index.html').read_text())
 def test_facet_coverage(self):
  rows=json.loads((ROOT/'data/public_examples.json').read_text())['items']
  f=json.loads((ROOT/'data/public_facet_index.json').read_text())
  self.assertEqual(f['scope'],'PUBLIC_DOCUMENTATION_FACETS_ONLY')
  self.assertEqual({x['id'] for x in rows},{x['id'] for x in f['items']})
  self.assertEqual(len(f['items']),len(rows))
if __name__=='__main__':unittest.main()
