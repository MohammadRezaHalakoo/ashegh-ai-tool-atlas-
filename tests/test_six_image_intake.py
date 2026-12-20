import json
from pathlib import Path
import re
import unittest

ROOT=Path(__file__).resolve().parents[1]

class SixImageIntake(unittest.TestCase):
    def test_receipt_is_complete_and_public_only(self):
        d=json.loads((ROOT/'docs/reviews/SIX_IMAGE_AI_PROJECTS_2026-12-20.json').read_text())
        rows=d['records']
        self.assertEqual([x['item'] for x in rows],list(range(1,37)))
        self.assertNotIn('image_sha256',d)
        s={x['id']:x for x in json.loads((ROOT/'data/public_examples.json').read_text())['items']}
        for x in rows:
            self.assertEqual(x['runtime'],'NOT_RUN')
            self.assertNotIn('private_id',x)
            if x['outcome']=='NOT_LISTED':
                self.assertNotIn('id',x)
                continue
            self.assertIn(x['id'],s)
            self.assertTrue(any(e['path'].upper().startswith('LICENSE') for e in x['evidence']))
            self.assertRegex(x['source_pin'],r'^[a-f0-9]{40}$')
        self.assertIn('github:geeeekexplorer/nano-vllm',s)
        self.assertNotIn('github:geeekexplorer/nano-vllm',s)

    def test_guide_has_reviewed_assertions_and_navigation(self):
        p=ROOT/'ecosystem/ai-build-guide/index.html'
        data=p.read_text()
        self.assertEqual(re.findall(r'data-claim="(\d+)"',data),list(map(str,range(1,23))))
        self.assertIn('../../assets/atlas.css',data)
        self.assertIn('ai-build-guide/',(ROOT/'ecosystem/index.html').read_text())
        self.assertIn('ecosystem/ai-build-guide/',(ROOT/'sitemap.xml').read_text())
