"""Static checks for all pages shipped in the public Atlas."""
import json
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import sys
import unittest
from urllib.parse import urlparse, unquote

ROOT = Path(__file__).resolve().parents[1]
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
    def handle_starttag(self, tag, attrs):
        href = dict(attrs).get('href')
        if href:
            self.links.append(href)

class MultiRouteTheme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        subprocess.run([sys.executable, str(ROOT/'scripts/build_tool_pages.py')], check=True)

    def test_curated_public_routes_share_one_theme_and_have_valid_local_links(self):
        items=json.loads((ROOT/'data/public_examples.json').read_text())['items']
        pages = [ROOT/'index.html', ROOT/'tools/index.html', *sorted((ROOT/'compare').glob('*.html'))]
        pages += [ROOT/'tools'/f"{x['id'][7:].replace('/','--').lower()}.html" for x in items]
        self.assertEqual(len(pages),len(items)+7)
        for page in pages:
            with self.subTest(page=page.relative_to(ROOT)):
                html=page.read_text()
                self.assertIn('assets/atlas.css',html)
                self.assertIn('aria-label="Site navigation"',html)
                self.assertNotIn('ashegh-universal-agent-intelligence',html)
                self.assertNotIn('discovery_candidates.json',html)
                parsed=Links()
                parsed.feed(html)
                for link in parsed.links:
                    url=urlparse(link)
                    if url.scheme or url.netloc or not url.path:
                        continue
                    target=(page.parent/unquote(url.path)).resolve()
                    if target.is_dir():
                        target=target/'index.html'
                    self.assertTrue(target.is_file(),f'{page.name}: {link}')

    def test_pages_artifact_copies_theme_asset(self):
        workflow=(ROOT/'.github/workflows/pages.yml').read_text()
        self.assertIn('cp -r assets _site/assets',workflow)
        self.assertTrue((ROOT/'assets/atlas.css').is_file())
