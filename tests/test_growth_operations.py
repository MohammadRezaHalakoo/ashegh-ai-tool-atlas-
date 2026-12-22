import sys,unittest,json,re
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from check_health import parse_sitemap,verify_meta,freshness,BASE
from build_topic_guides import TOPICS
class GrowthOperations(unittest.TestCase):
    def test_sitemap_canonical_and_metadata(self):
        urls=parse_sitemap((ROOT/'sitemap.xml').read_text())
        self.assertIn(BASE+'ecosystem/topics/',urls)
        for url in urls:
            route=url.removeprefix(BASE)
            path=ROOT/(route+'index.html' if not route or route.endswith('/') else route)
            verify_meta(path.read_text(encoding='utf-8'),url)
        with self.assertRaises(ValueError):parse_sitemap('<urlset/>')
        with self.assertRaises(ValueError):verify_meta('<link rel="canonical" href="https://bad.example/">',BASE)
    def test_guide_public_links_and_intake(self):
        page=(ROOT/'ecosystem/topics/index.html').read_text()
        for key,*_ in TOPICS:self.assertIn(f'id="{key}"',page)
        references=re.findall(r'href="(../../tools/[^\"]+)"',page)
        self.assertEqual(len(references),18)
        for ref in references:self.assertTrue((ROOT/'ecosystem/topics'/ref).is_file(),ref)
        for p in ['index.html','tools/index.html','ecosystem/index.html']:
            self.assertIn('topics/',(ROOT/p).read_text())
        self.assertIn('no automatic catalogue promotion',page)
        recipe=(ROOT/'.github/ISSUE_TEMPLATE/tool-suggestion.yml').read_text()
        self.assertIn('Source revision or observation date',recipe)
        self.assertIn('required: true',recipe)
    def test_freshness_is_observation_based(self):
        now=datetime(2026,12,22,tzinfo=timezone.utc)
        self.assertEqual(freshness([{'source_checked_at':'2026-12-01T00:00:00+00:00'},{'source_checked_at':None},{'source_checked_at':'2026-12-20T00:00:00Z'}],now),{'dated':2,'unknown':1,'older_than_7d':1,'latest':'2026-12-20T00:00:00+00:00'})
        with self.assertRaises(ValueError):freshness([{'source_checked_at':'2026-12-23T00:00:00Z'}],now)
if __name__=='__main__':unittest.main()
