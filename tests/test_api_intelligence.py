import json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class ApiIntelligenceTests(unittest.TestCase):
    def test_scoped_evidence(self):
        d=json.loads((ROOT/'data/free_ai_model_api.json').read_text())
        self.assertEqual((len(d['providers']),len(d['models']),len(d['routes'])),(9,36,1))
        p={x['id']:x for x in d['providers']}
        self.assertEqual(p['alibaba']['access_review']['region'].split(' service')[0],'Singapore')
        self.assertIn('90 days',p['alibaba']['access_review']['expiry'])
        self.assertIsNone(p['openrouter']['access_review']['region'])
        self.assertIsNone(p['zai']['access_review']['quota'])
        self.assertEqual(sum(bool(x.get('price_rechecked_on')) for x in d['models']),2)
    def test_calculator(self):
        subprocess.run(['node','-e',"""const assert=require('node:assert/strict'),d=require('./data/free_ai_model_api.json'),a=require('./assets/api-intelligence.js');
const z=d.models.find(m=>m.id==='zai:glm-4.7-flash');assert.equal(a.scenarioPrice(z,100000,20000).amount,0);assert.equal(a.scenarioPrice(z,1,1).entitlement,'UNVERIFIED');
for(const m of d.models.filter(m=>m.provider==='alibaba'))assert.equal(a.scenarioPrice(m,100000,20000),null);
assert.equal(a.scenarioPrice(d.routes[0],100,100),null);assert.equal(a.scenarioPrice(z,-1,1),null);assert.equal(a.scenarioPrice(z,0.5,1),null);assert.equal(a.scenarioPrice(z,NaN,1),null);assert.equal(a.scenarioPrice({...z,price_source:undefined},1,1),null);
assert.equal(a.scenarioPrice({...z,price_usd_per_million:{input:1.5,output:4.5}},1000000,2000000).amount,10.5);
assert.equal(a.scenarioRows(d.models,[z.id,z.id,'invalid'],1,1).length,1);"""],cwd=ROOT,check=True)
