"""Run the exact inline search core on the checked-in public manifest with Node.

These are deterministic source/intent and facet checks, not browser, deployment,
runtime, license-compliance, or language-capability acceptance.
"""
import subprocess
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
NODE_TEST=r"""
const fs=require('node:fs'), assert=require('node:assert/strict'), vm=require('node:vm');
const html=fs.readFileSync('index.html','utf8');
const code=html.match(/<script id="atlas-search-core">([\s\S]*?)<\/script>/);
assert(code,'inline search core exists');
const s=vm.runInNewContext(code[1]+'; AtlasSearch;');
const ui=html.match(/<script>\s*'use strict';([\s\S]*?)<\/script>/);
assert(ui,'main script exists');new vm.Script(ui[1]);
const data=JSON.parse(fs.readFileSync('data/public_examples.json','utf8')).items;
const meta=new Map(JSON.parse(fs.readFileSync('data/source_metadata.json','utf8')).items.map(x=>[x.id,x]));
const options={category:'',license:'',archive:'',sort:'relevance'};
const ids=q=>Array.from(s.select(data,q,options,meta),x=>x.id);
const fixtures=[
 ['recognition whisper',['github:openai/whisper','github:ggml-org/whisper.cpp']],
 ['Persian ASR',['github:openai/whisper','github:ggml-org/whisper.cpp']],
 ['تشخيص گفتار',['github:openai/whisper','github:ggml-org/whisper.cpp']],
 ['تبدیل گفتار به متن',['github:m-bain/whisperx','github:openai/whisper']],
 ['local LLM',['github:ollama/ollama','github:ggml-org/llama.cpp']],
 ['مدل زباني محلي',['github:ollama/ollama','github:ggml-org/llama.cpp']],
 ['RAG framework',['github:run-llama/llama_index','github:microsoft/graphrag']],
 ['بازیابی دانش',['github:run-llama/llama_index','github:microsoft/graphrag']],
 ['Text-to-SQL',['github:canner/wrenai']],
 ['تبدیل متن به SQL',['github:canner/wrenai']],
 ['MCP servers',['github:modelcontextprotocol/servers','github:modelcontextprotocol/python-sdk']],
 ['سرور ام سی پی',['github:modelcontextprotocol/servers']],
 ['agent skills',['github:addyosmani/agent-skills']],
 ['مهارت های ایجنت',['github:addyosmani/agent-skills']],
 ['سئو',['github:agricidaniel/claude-seo']],
 ['بک‌تست',['github:mementum/backtrader','github:matplotlib/mplfinance']],
 ['فاین تیونینگ',['github:unslothai/unsloth']],
 ['کوانتیزه سازی مدل',['github:modelcloud/gptqmodel']],
 ['vector database',['github:qdrant/qdrant','github:chroma-core/chroma']],
 ['دیتابیس برداری',['github:qdrant/qdrant','github:chroma-core/chroma']],
 ['No-such-atlas-tool-921',[]],
 ['Persian ASR medical diagnosis',[]]
];
for(const [q,expected] of fixtures){
  const actual=ids(q);
  if(expected.length)for(const id of expected)assert(actual.includes(id),q+': '+id+' missing');
  else assert.equal(actual.length,0,q+' should not return unrelated tools');
  assert.equal(new Set(actual).size,actual.length,q+' duplicated records');
  assert(actual.every(id=>data.some(x=>x.id===id)),q+' returned non-public row');
  console.log(q+': '+actual.length+' candidate(s)');
}
// Explicit evidence filters use only metadata and neither missing nor NOASSERTION is MIT.
assert.equal(s.qualified('Persian ASR').languageUnverified,true);
assert.equal(s.qualified('تشخیص گفتار فارسی').languageUnverified,true);
assert.equal(s.qualified('تشخیص گفتار').languageUnverified,false);
assert.equal(s.licenseValue({license_spdx:'NOASSERTION'}),'unknown');
assert.equal(s.licenseValue({license_spdx:'MIT'}),'MIT');
assert.equal(s.archiveValue({archived:false}),'not_archived');
assert.equal(s.archiveValue({}),'unknown');
assert.match(s.evidence(undefined),/Unknown.*Not evaluated/);
assert.match(s.evidence({license_spdx:'MIT',archived:false,checked_at:'2026-12-22T10:00:00Z'}),/MIT.*Not archived.*2026-12-22/);
assert.equal(ids('').length,data.length);
assert.equal(new Set(ids('')).size,data.length);
const category='Speech & Audio';
const filtered=Array.from(s.select(data,'whisper',{...options,category},meta));
assert(filtered.length&&filtered.every(x=>x.category===category));
for(const licence of ['MIT','unknown']){
 const actual=Array.from(s.select(data,'',{...options,license:licence},meta),x=>x.id).sort();
 const expected=data.filter(x=>s.licenseValue(meta.get(x.id))===licence).map(x=>x.id).sort();
 assert.deepEqual(actual,expected);
}
for(const archive of ['archived','not_archived','unknown']){
 const actual=Array.from(s.select(data,'',{...options,archive},meta),x=>x.id).sort();
 const expected=data.filter(x=>s.archiveValue(meta.get(x.id))===archive).map(x=>x.id).sort();
 assert.deepEqual(actual,expected);
}
assert.equal(s.select(data,'',{...options,license:'MIT'},new Map()).length,0);
assert.equal(s.select(data,'',{...options,archive:'unknown'},new Map()).length,data.length);
assert.equal(s.select(data,'',{...options,license:'unknown'},new Map()).length,data.length);
const joint=Array.from(s.select(data,'',{...options,category,license:'MIT',archive:'not_archived'},meta),x=>x.id).sort();
assert.deepEqual(joint,data.filter(x=>x.category===category&&s.licenseValue(meta.get(x.id))==='MIT'&&s.archiveValue(meta.get(x.id))==='not_archived').map(x=>x.id).sort());
for(const id of ['license','archive','sort','search-note','metadata-note'])assert(html.includes('id="'+id+'"'));
assert(html.includes('Persian-language support has not been verified'));
assert(html.includes('history.replaceState'));
assert(html.includes("['license',license.value],['archive',archive.value]"));
assert(html.includes("license.value='';archive.value=''"));
console.log('PASS '+fixtures.length+' query fixtures, public ID preservation, independent metadata facet and unknown/failure cases.');
"""

class SearchIntentTest(unittest.TestCase):
    def test_source_backed_intent_and_facets(self):
        completed=subprocess.run(['node','-e',NODE_TEST],cwd=ROOT,text=True,capture_output=True,check=False)
        self.assertEqual(completed.returncode,0,completed.stdout+'\n'+completed.stderr)
        self.assertIn('PASS 22 query fixtures',completed.stdout)

if __name__=='__main__':
    unittest.main()

