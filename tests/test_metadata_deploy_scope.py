import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from scripts import refresh_source_metadata as refresh


class MetadataDeployScope(unittest.TestCase):
    def run_case(self, argv, existing, ids, failures=()):
        with tempfile.TemporaryDirectory() as tmp:
            source, dest = Path(tmp)/'source.json', Path(tmp)/'dest.json'
            source.write_text(json.dumps({'items':[{'id':i} for i in ids]}))
            dest.write_text(json.dumps({'items':existing}))
            def snapshot(key):
                if key in failures:
                    raise TimeoutError('fixture unavailable')
                return {'id':key,'checked_at':'fresh','stars':2}
            with patch.object(refresh,'SOURCE',source), patch.object(refresh,'DEST',dest), patch.object(refresh,'snapshot',side_effect=snapshot) as mock, patch.object(refresh.time,'sleep'):
                refresh.main(argv)
                called = [c.args[0] for c in mock.call_args_list]
            return called, {r['id']:r for r in json.loads(dest.read_text())['items']}

    def test_existing_observation_preserved_and_failed_unknown(self):
        prior={'id':'github:a/a','checked_at':'historic','stars':1,'review_status':'METADATA_ONLY_NOT_AUDITED'}
        called, out=self.run_case(['--missing-only'],[prior],['github:a/a','github:b/b','github:c/c'],['github:b/b'])
        self.assertEqual(called,['github:b/b','github:c/c'])
        self.assertEqual(out['github:a/a'],prior)
        self.assertNotIn('github:b/b',out)
        self.assertEqual(out['github:c/c']['checked_at'],'fresh')

    def test_bounded_and_no_duplicate_requests(self):
        ids=[f'github:x/i{i}' for i in range(90)]
        called,out=self.run_case(['--missing-only','--max-requests','80'],[],ids+[ids[0]])
        self.assertEqual(called,ids[:80]); self.assertEqual(len(out),80)

    def test_daily_stays_full_and_retains_prior_on_failure(self):
        prior={'id':'github:a/a','checked_at':'historic'}
        called,out=self.run_case([], [prior], ['github:a/a','github:b/b'],['github:a/a'])
        self.assertEqual(called,['github:a/a','github:b/b']); self.assertEqual(out['github:a/a'],prior)

    def test_no_missing_skips_all(self):
        prior={'id':'github:a/a','checked_at':'historic'}
        called,out=self.run_case(['--missing-only'],[prior],['github:a/a'])
        self.assertEqual(called,[]); self.assertEqual(out['github:a/a'],prior)
