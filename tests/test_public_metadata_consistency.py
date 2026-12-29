"""One public identity gate in every browser consumer; no status promotion."""
import collections,html,json,re,subprocess,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from build_public_evidence import build_evidence
from build_tool_pages import profile

class MetadataConsistency(unittest.TestCase):
 def test_actual_identity_and_dates_match_authoritative_evidence(self):
  manifest=json.loads((ROOT/'data/public_examples.json').read_text())
  metadata=json.loads((ROOT/'data/source_metadata.json').read_text())
  evidence=build_evidence(manifest,metadata)['items']
  js="""const fs=require('fs'),api=require('./assets/atlas-public-metadata.js');const m=JSON.parse(fs.readFileSync('data/public_examples.json')),s=JSON.parse(fs.readFileSync('data/source_metadata.json'));process.stdout.write(JSON.stringify([...api.index(m.items,s.items).values()]));"""
  rows=json.loads(subprocess.check_output(['node','-e',js],cwd=ROOT)); index={r['id']:r for r in rows}
  self.assertEqual(set(index),{r['id'] for r in evidence if r['metadata_status']=='GITHUB_METADATA_ONLY'})
  for r in evidence:
   if r['id'] in index:
    x=index[r['id']]; self.assertEqual((x['license_spdx'],x['checked_at'],x['archived'],x['last_push']),(r['upstream_license'],r['source_checked_at'],r['archived'],r['maintenance_last_push']))
   else:self.assertEqual((r['upstream_license'],r['archived']),('UNKNOWN',None))
  for f in ['index.html','compare/index.html','semantic/index.html']:
   self.assertIn('atlas-public-metadata.js',(ROOT/f).read_text())
 def test_all_profile_titles_unique_without_renaming_registry_identity(self):
  manifest=json.loads((ROOT/'data/public_examples.json').read_text())
  evidence={r['id']:r for r in build_evidence(manifest,{})['items']}
  counts=collections.Counter(x['name'].strip().casefold() for x in manifest['items']); titles=set()
  for item in manifest['items']:
   duplicate=counts[item['name'].strip().casefold()]>1
   p=profile('',item,evidence[item['id']],disambiguate=duplicate)
   title=html.unescape(re.search(r'<title>(.*?)</title>',p).group(1));self.assertNotIn(title.casefold(),titles);titles.add(title.casefold())
   self.assertIn('<h1>'+html.escape(item['name'],quote=True)+'</h1>',p)
   self.assertEqual(item['id'][7:] in title,duplicate)
   self.assertIn('AtlasPublicMetadata?.index',p)
if __name__=='__main__':unittest.main()
