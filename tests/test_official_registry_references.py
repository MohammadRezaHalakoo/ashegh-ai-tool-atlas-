import json,re,unittest
from pathlib import Path
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parents[1]
class OfficialRegistryReferencesTests(unittest.TestCase):
 def setUp(self):
  self.items=json.loads((ROOT/'data/official_registry_references.json').read_text())['items']
  self.html=(ROOT/'ecosystem/index.html').read_text()
 def test_identity_and_non_operational_scope(self):
  ids={x['id'] for x in self.items}
  self.assertEqual(len(ids),len(self.items))
  github={x['id'] for x in json.loads((ROOT/'data/public_examples.json').read_text())['items']}
  self.assertTrue(ids.isdisjoint(github))
  for x in self.items:
   self.assertEqual(x['runtime'],'NOT_RUN')
   self.assertTrue(x['verified_registry_metadata'])
   if x['kind']=='model':
    self.assertFalse(x['weights_downloaded'])
    self.assertFalse(x['weights_entitlement_verified'])
    self.assertRegex(x['revision'],r'^[a-f0-9]{40,64}$')
    self.assertTrue(x['model_card_evidence'])
    for e in x['model_card_evidence']:
     self.assertRegex(e['sha256'],r'^[a-f0-9]{64}$')
   else:
    self.assertFalse(x['package_downloaded'])
    self.assertFalse(x['artifact_digest_independently_recomputed'])
    self.assertTrue(x['version'])
    self.assertTrue(x['release_digest'])
 def test_rendered_independent_section(self):
  self.assertIn('id="official-registry-references"',self.html)
  self.assertIn('not additional GitHub tool profiles',self.html)
  import html
  for x in self.items:
   url=x.get('pinned_source_url') or x.get('version_url')
   self.assertEqual(urlparse(url).scheme,'https')
   self.assertIn('data-registry-id="'+html.escape(x['id'],quote=True)+'"',self.html)
   self.assertIn(html.escape(url,quote=True),self.html)
  self.assertIn('Official service references',self.html)
