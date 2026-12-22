"""Taxonomy-composition development regression; no blind examples or target IDs."""
import subprocess, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
NODE_TEST=r"""
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const script=fs.readFileSync('index.html','utf8').match(/<script id="atlas-search-core">([\s\S]*?)<\/script>/);
assert(script);const s=vm.runInNewContext(script[1]+'; AtlasSearch;');
const rows=JSON.parse(fs.readFileSync('data/public_examples.json','utf8')).items;
const fixture=JSON.parse(fs.readFileSync('tests/search_taxonomy_fixture.json','utf8'));
const opts={category:'',license:'',archive:'',sort:'relevance'},meta=new Map();
for(const q of fixture.q){
 const actual=s.select(rows,q,opts,meta);
 assert(actual.length,q+' no source result');
 const reason=actual.slice(0,5).map(x=>s.matchEvidence(x,q).kind);
 assert(reason.every(kind=>kind.startsWith('partial_')),q+' category-only or non-partial');
}
for(const q of fixture.neg){
 assert(s.explicitIntent(q)?.blocked,q+' did not detect live trading assurance/execution');
 assert.equal(s.select(rows,q,opts,meta).length,0,q);
 assert.equal(s.suggestCategories(rows,q,{...opts,category:'Trading Research & Backtesting'},meta).length,0,q);
}
console.log('PASS '+fixture.q.length+' broad taxonomy composition queries and '+fixture.neg.length+' live trading guard cases');
"""
class SearchTaxonomyTest(unittest.TestCase):
 def test_taxonomy_composition(self):
  r=subprocess.run(['node','-e',NODE_TEST],cwd=ROOT,text=True,capture_output=True)
  self.assertEqual(r.returncode,0,r.stdout+'\n'+r.stderr)
  self.assertIn('PASS 20 broad taxonomy composition queries and 5 live trading guard cases',r.stdout)
if __name__=='__main__':
 unittest.main()

