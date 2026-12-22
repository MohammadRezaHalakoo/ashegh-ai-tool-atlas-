import hashlib,json,re,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class SemanticContract(unittest.TestCase):
 def test_source_index_matches_frozen_public_manifest(self):
  p=ROOT/'semantic';m=json.loads((p/'atlas-semantic-index.json').read_text())
  rows=json.loads((p/'source_manifest.json').read_text())['items']
  self.assertEqual(m['manifest_sha256'],hashlib.sha256((p/'source_manifest.json').read_bytes()).hexdigest())
  self.assertEqual(m['ids'],[r['id'] for r in rows]);self.assertEqual(m['dimension'],384)
  b=(p/'atlas-semantic-vectors.bin').read_bytes();self.assertEqual(len(b),m['vector_bytes'])
  self.assertEqual(hashlib.sha256(b).hexdigest(),m['vectors_sha256'])
  current=json.loads((ROOT/'data/public_examples.json').read_text())['items']
  self.assertGreater(len({x['id'] for x in rows}&{x['id'] for x in current}),0)
 def test_ordinary_search_core_unchanged(self):
  s=(ROOT/'index.html').read_text();p=re.search(r'<script id="atlas-search-core">[\s\S]*?</script>',s).group()
  self.assertEqual(hashlib.sha256(p.encode()).hexdigest(),'8ea024eeb1dd4b9d0c657eee795779053101ee9fae13b67df19e8ea0eb98fb9f')
  self.assertIn('semantic/index.html',s)
  self.assertIn('../semantic/index.html',(ROOT/'tools/index.html').read_text())
 def test_no_model_weights_in_static_source(self):
  p=ROOT/'semantic';self.assertFalse(any(x.suffix in ('.onnx','.safetensors','.pt') for x in p.iterdir()))
  self.assertIn("credentials:'omit'",(p/'semantic-worker.js').read_text())
if __name__=='__main__':unittest.main()
