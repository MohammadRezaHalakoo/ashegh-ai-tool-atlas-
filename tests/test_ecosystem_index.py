import json,re,unittest
from urllib.parse import urlsplit, parse_qs
from html import unescape
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def load(path):return json.loads((ROOT/path).read_bytes())
class PublicEcosystemIndex(unittest.TestCase):
 def test_generated_categories_and_navigation(self):
  p=ROOT/'ecosystem/index.html'; html=p.read_text()
  expected=Counter(x['category'] for x in load('data/public_examples.json')['items'])
  links=re.findall(r'<article class="card" data-category="([^"]+)"><h3><a href="([^"]+)">',html)
  self.assertEqual(len(links),len(expected))
  self.assertEqual({unescape(k) for k,_ in links},set(expected))
  for k,url in links:
   sig=urlsplit(unescape(url))
   self.assertEqual(sig.path,'../tools/')
   self.assertEqual(parse_qs(sig.query),{'category':[unescape(k)]})
  self.assertIn(f'id="public-count">{expected.total()}</strong>',html)
  self.assertIn('href="../assets/atlas.css"',html)
  self.assertIn('/ecosystem/',(ROOT/'sitemap.xml').read_text())
  self.assertIn('href="ecosystem/index.html"',(ROOT/'index.html').read_text())
  self.assertIn('href="../ecosystem/index.html"',(ROOT/'tools/index.html').read_text())
  self.assertIn('cp -r ecosystem _site/ecosystem',(ROOT/'.github/workflows/pages.yml').read_text())
  self.assertNotIn('ashegh-universal-agent-intelligence',html)
  self.assertNotIn('private-registry',html)
 def test_added_public_rows_use_pinned_public_only_sources(self):
  rr=load('docs/reviews/ECOSYSTEM_PUBLIC_SOURCES_2026-12-20.json')['records']
  self.assertEqual(len(rr),5)
  actual={x['id'].lower():x for x in load('data/public_examples.json')['items']}
  for x in rr:
   self.assertEqual(x['runtime'],'NOT_RUN')
   self.assertEqual(actual[x['id']]['url'],'https://github.com/'+x['canonical_repository'])
   self.assertRegex(x['source_pin'],r'^[a-f0-9]{40}$')
   self.assertEqual(len(x['evidence']),2)
   for e in x['evidence']:
    self.assertRegex(e['sha'],r'^[a-f0-9]{40}$')
    self.assertEqual(e['url'],actual[x['id']]['url']+'/blob/'+x['source_pin']+'/'+e['path'])
