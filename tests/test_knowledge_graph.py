import json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class KnowledgeGraphTests(unittest.TestCase):
    def test_pinned_public_receipts(self):
        read=lambda p:json.loads((ROOT/p).read_text())
        graph=read('ecosystem/graph/relations.json')
        public={x['id']:x for x in read('data/public_examples.json')['items']}
        claims={x['id']:x for x in read('data/public_documented_claims.json')['items']}
        pins={x['id']:x for x in read('data/public_pinned_evidence.json')['items']}
        self.assertEqual(len(graph['nodes']),33)
        self.assertEqual(len(graph['edges']),30)
        for e in graph['edges']:
            self.assertIn(e['from'],public)
            candidates=[]
            if e['from'] in claims:
                x=claims[e['from']]
                candidates.extend((x['source_pin'],c['blob_sha'],c['source_url']) for c in x['claims'])
            if e['from'] in pins:
                x=pins[e['from']]
                candidates.extend((x['source_pin'],c['blob_sha'],c['url']) for c in x['documentation'])
            self.assertIn((e['source_pin'],e['source_blob'],e['source_url']),candidates,e['id'])
            self.assertEqual(e['runtime'],'NOT_RUN')
        self.assertIn('ecosystem/graph/',(ROOT/'scripts/build_tool_pages.py').read_text())
        self.assertIn('href="graph/"',(ROOT/'scripts/build_ecosystem.py').read_text())
    def test_filter_scope_and_export(self):
        script=r"""
const fs=require('fs'),assert=require('node:assert/strict'),m=require('./assets/knowledge-graph.js');
const raw=JSON.parse(fs.readFileSync('ecosystem/graph/relations.json')),manifest=JSON.parse(fs.readFileSync('data/public_examples.json')),g=m.validateGraph(raw,manifest);
assert.equal(g.edges.length,30);assert.equal(g.nodes.size,33);
const whisper=m.filterGraph(g,'github:openai/whisper');assert.equal(whisper.length,4);
const requires=m.filterGraph(g,'github:openai/whisper','requires');assert.equal(requires.length,2);
assert.equal(m.filterGraph(g,'','conditional-prerequisite').length,2);
assert.equal(m.filterGraph(g,'','', 'guaranteed profit live').length,0);
const exp=m.exportGraph(g,requires);assert.equal(exp.nodes.length,3);assert.equal(exp.edges.length,2);
const bad=structuredClone(raw);bad.nodes[0].url='https://evil.test';assert.throws(()=>m.validateGraph(bad,manifest));
const bad2=structuredClone(raw);bad2.edges[0].source_pin='a'.repeat(40);assert.throws(()=>m.validateGraph(bad2,manifest));
const bad3=structuredClone(raw);bad3.edges[0].from='github:private/hidden';assert.throws(()=>m.validateGraph(bad3,manifest));
"""
        subprocess.run(['node','-e',script],cwd=ROOT,check=True)
if __name__=='__main__':unittest.main()
