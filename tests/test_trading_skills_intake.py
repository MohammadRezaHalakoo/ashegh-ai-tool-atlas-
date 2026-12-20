import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
def data(p):return json.loads((ROOT/p).read_bytes())
class TestTradingSkillsIntake(unittest.TestCase):
    def test_each_of_44_source_and_comparison_records(self):
        d=data('docs/reviews/TRADING_AND_SKILLS_INTAKE_2026-12-21.json')
        self.assertNotIn('image_review',d)
        self.assertNotIn('image_sha256',d)
        self.assertNotIn('runtime_gate',d)
        self.assertEqual(len(d['records']),44)
        index={x['id']:x for x in data('data/public_examples.json')['items']}
        for row in d['records']:
            with self.subTest(row=row['title'],kind=row['kind']):
                self.assertEqual(row['runtime'],'NOT_RUN')
                st=row['public_disposition']
                if st in ('ALREADY_LISTED','ADDED_REFERENCE','COMPONENT_REFERENCE'):
                    self.assertIn(row['id'],index)
                    self.assertRegex(row['source_pin'],r'^[a-f0-9]{40}$')
                    for e in row['evidence']:
                        self.assertRegex(e['blob_sha'],r'^[a-f0-9]{40}$')
                        self.assertTrue(e['url'].endswith('/blob/'+row['source_pin']+'/'+e['path']))
                if st=='NOT_LISTED':
                    self.assertNotIn('evidence',row)
        self.assertEqual({x['id'] for x in d['records'] if x['public_disposition']=='ADDED_REFERENCE'},{
            'github:margbug01/openbar','github:openbq-org/openbb',
            'github:nautechsystems/nautilus_trader','github:eleven-trading/tradenote'})
    def test_guide_shows_trading_skills_and_roadmap(self):
        g=(ROOT/'ecosystem/ai-build-guide/index.html').read_text()
        self.assertEqual(g.count('data-claim='),22)
        self.assertEqual(len(data('docs/reviews/TRADING_AND_SKILLS_INTAKE_2026-12-21.json')['roadmap']),10)
        for anchor in ('trading-research','agent-skills','genai-roadmap'):
            self.assertIn(f'id="{anchor}"',g)
        self.assertIn('../../assets/atlas.css',g)
        self.assertNotIn('plugins/ralph-loop/',g)
