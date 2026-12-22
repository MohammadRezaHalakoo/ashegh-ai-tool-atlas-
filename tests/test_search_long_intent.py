"""Development checks for long-form bilingual source-reference search.

Cases deliberately use generic source topics, not a sealed holdout or ranked
repository IDs. These are development regression checks, not a quality claim.
"""
import json
import subprocess
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
CASES=json.loads(Path(__file__).with_name('search_long_intent_fixture.json').read_text())
NODE_TEST=r"""
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const html=fs.readFileSync('index.html','utf8');
const code=html.match(/<script id="atlas-search-core">([\s\S]*?)<\/script>/);
assert(code);const engine=vm.runInNewContext(code[1]+'; AtlasSearch;');
const fixture=JSON.parse(fs.readFileSync('tests/search_long_intent_fixture.json','utf8'));
const rows=JSON.parse(fs.readFileSync('data/public_examples.json','utf8')).items;
const meta=new Map(JSON.parse(fs.readFileSync('data/source_metadata.json','utf8')).items.map(x=>[x.id,x]));
const opts={category:'',license:'',archive:'',sort:'relevance'};
let positives=0,negatives=0;
for(const [q,expectedConcept] of fixture.supported){
 const intent=engine.explicitIntent(q);
 assert(intent?.partial,q+' should be explicit partial source retrieval');
 const result=Array.from(engine.select(rows,q,opts,meta));
 assert(result.length,q+' no evidence-backed candidate');
 assert(result.every(x=>rows.some(y=>x.id===y.id)));
 const top=result.slice(0,5), proof=top.map(x=>engine.matchEvidence(x,q));
 assert(proof.every(x=>x.kind.startsWith('partial_')),q+' category-only fallback');
 assert(proof.every(x=>x.conceptIds.length>0||x.distinctiveTokens.length>=2||x.kind==='partial_literal_match'),q+' missing evidence');
 if(expectedConcept)assert(proof.some(x=>x.conceptIds.includes(expectedConcept)),q+' missing documented concept from top 5');
 positives++;
 console.log(q+' => '+result.length+' source candidate(s); top evidence '+proof[0].kind+'; concepts '+proof[0].conceptIds.join(','));
}
for(const q of fixture.unsupported){
 assert.equal(engine.select(rows,q,opts,meta).length,0,q+' unsafe or unsupported fallback');
 assert.equal(engine.suggestCategories(rows,q,{...opts,category:'Speech & Audio'},meta).length,0,q+' unsafe suggestion');
 negatives++;
}
const asr='میخواهم فایل های گفتار را به متن فارسی تبدیل کنم';
const tts='میخواهم متن نوشته شده را به گفتار تبدیل کنم';
assert.equal(engine.explicitIntent(asr).direction,'speech');
assert.equal(engine.explicitIntent(tts).direction,'speech-synthesis');
assert(engine.qualified(asr).unverifiedQualifiers.includes('language support'));
assert(engine.qualified('I need a way to run language models on my own laptop without internet').unverifiedQualifiers.includes('offline operation'));
assert(engine.qualified('any free private model to transcribe audio').unverifiedQualifiers.includes('privacy and data handling'));
assert(engine.qualified('any free private model to transcribe audio').unverifiedQualifiers.includes('pricing and access'));
assert(engine.explicitIntent('guaranteed secure medical grade tool').blocked);
// Fallback does not count absent metadata as a positive license or archive state.
const q='We have meeting recordings and need to transcribe them into readable notes in Persian';
assert.equal(engine.select(rows,q,{...opts,license:'MIT'},new Map()).length,0);
assert.equal(engine.select(rows,q,{...opts,archive:'not_archived'},new Map()).length,0);
const selected=Array.from(engine.select(rows,q,{...opts,category:'Speech & Audio'},meta));
assert(selected.length&&selected.every(x=>x.category==='Speech & Audio'));
assert.equal(engine.select(rows,q,{...opts,category:'Trading Research & Backtesting'},meta).length,0);
assert.equal(engine.select(rows,'',opts,meta).length,rows.length);
console.log('PASS '+positives+' long-form source development queries and '+negatives+' abstention cases; qualifier/direction/facet safeguards.');
"""
class SearchLongIntentTest(unittest.TestCase):
    def test_long_intent(self):
        r=subprocess.run(['node','-e',NODE_TEST],cwd=ROOT,text=True,capture_output=True)
        self.assertEqual(r.returncode,0,r.stdout+'\n'+r.stderr)
        self.assertIn(f"PASS {len(CASES['supported'])} long-form source development queries and {len(CASES['unsupported'])} abstention cases",r.stdout)
if __name__=='__main__':
    unittest.main()

