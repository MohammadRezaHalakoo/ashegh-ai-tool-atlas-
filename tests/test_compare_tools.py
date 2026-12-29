import subprocess
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class CompareToolsTests(unittest.TestCase):
    def test_existing_and_new_routes(self):
        page=(ROOT/'compare/index.html').read_text()
        for path in ('../assets/atlas.css','../assets/compare-tools.js','agent-frameworks.html','rag-search.html','mcp.html','llm-serving.html'):
            self.assertIn(path,page)
        for required in ('compare-tool-1','compare-tool-2','compare-tool-3','compare-share','compare-table','compare-retry'):
            self.assertIn('id="'+required+'"',page)
        self.assertIn('aria-live="polite"',page)
    def test_selection_metadata_and_unknowns(self):
        script=r"""
const assert=require('node:assert/strict'),fs=require('node:fs'),m=require('./assets/compare-tools.js');
const manifest=JSON.parse(fs.readFileSync('./data/public_examples.json','utf8')), index=m.catalogIndex(manifest);
assert.equal(index.size,manifest.items.length);
const ids=Array.from(index.keys()).slice(0,4);
const incoming='?tool='+encodeURIComponent(ids[1].toUpperCase())+'&tool='+encodeURIComponent(ids[0]);
assert.deepEqual(m.readSelection(incoming,index),{ids:[ids[1],ids[0]],invalid:[]});
const url=m.writeSelection('https://example.test/compare/?tools=old&x=1',ids.slice(0,3));
assert.deepEqual(m.readSelection(new URL(url).search,index),{ids:ids.slice(0,3),invalid:[]});
assert.equal(new URL(url).searchParams.get('x'),'1');
assert.equal(new URL(url).searchParams.has('tools'),false);
assert.deepEqual(m.readSelection('?tools='+ids[0]+','+ids[1],index).ids,ids.slice(0,2));
const selection=m.validateSelection([ids[0],ids[0],'github:private/unknown',ids[1],ids[2],ids[3]],index);
assert.equal(selection.invalid.length,3);assert.deepEqual(selection.ids,ids.slice(0,3));
assert.equal(m.readSelection(new URL(m.writeSelection(url,[])).search,index).ids.length,0);
assert.equal(m.safeRepoUrl('javascript:alert(1)'),'');assert.equal(m.safeRepoUrl('https://github.com.evil.test/a/b'),'');
assert.equal(m.profileHref(ids[0]),'../tools/'+ids[0].slice(7).replace('/','--')+'.html');
const unknown=m.evidenceCells(index.get(ids[0]),undefined,manifest.review_status);
assert.equal(unknown.license,m.UNKNOWN);assert.equal(unknown.archived,m.UNKNOWN);assert.equal(unknown.price,m.UNKNOWN);assert.equal(unknown.runtime,m.NOT_ASSESSED);assert.equal(unknown.security,m.NOT_ASSESSED);
const known=m.evidenceCells(index.get(ids[0]),{license_spdx:'MIT',archived:false,checked_at:'2026-12-21',last_push:'2026-12-20',review_status:'METADATA_ONLY_NOT_AUDITED'},manifest.review_status);
assert.match(known.license,/MIT.*GitHub-reported repository SPDX/);assert.match(known.archived,/No/);assert.equal(known.checked,'2026-12-21');
assert.equal(m.evidenceCells(index.get(ids[0]),{license_spdx:'NOASSERTION'}).license,m.UNKNOWN);
const raw={id:ids[0],canonical_url:index.get(ids[0]).url,checked_at:'2026-12-21T00:00:00Z',license_spdx:'MIT'};assert.equal(m.metadataIndex({items:[raw,{id:'github:private/not-public'}]},index).size,1);assert.equal(m.metadataIndex({items:[{...raw,canonical_url:'https://github.com/example/wrong'},raw]},index).size,0);assert.equal(m.metadataIndex({items:[{...raw,checked_at:'2026-12-21'}]},index).size,0);
assert.throws(()=>m.catalogIndex({items:[]}));
"""
        subprocess.run(['node','-e',script],cwd=ROOT,check=True)
if __name__=='__main__':unittest.main()
