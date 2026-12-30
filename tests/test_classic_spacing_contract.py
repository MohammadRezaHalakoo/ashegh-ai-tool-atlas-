"""Static P0 regression contract; computed responsive and keyboard gates remain separate."""
from pathlib import Path
import re
import unittest

ROOT=Path(__file__).resolve().parents[1]
CSS=(ROOT/'assets/atlas.css').read_text(encoding='utf-8')

class ClassicSpacingContract(unittest.TestCase):
    def test_exact_classic_gutter(self):
        self.assertIn('.wrap{max-width:76rem;margin-inline:auto;padding-inline:24px}', CSS)
        self.assertNotIn('.wrap{max-width:76rem;margin-inline:auto;padding-inline:clamp(', CSS)
        self.assertRegex(CSS, r'@media\(max-width:680px\)\{\s*\.wrap\{padding-inline:12px\}')
    def test_existing_mobile_disclosure_remains_gated(self):
        self.assertIn('body.atlas-mobile-ready header.top .navlinks{display:none}', CSS)
        self.assertIn('body.atlas-mobile-ready header.top .navlinks.atlas-more-open{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))', CSS)
        self.assertIn('header.top .navlinks a{min-width:44px;min-height:44px;display:inline-flex;align-items:center;justify-content:center}', CSS)
    def test_classic_routes_use_shared_stylesheet(self):
        for path in ('index.html','tools/index.html','compare/index.html','project-bootstrap/index.html','ecosystem/index.html'):
            with self.subTest(path=path):
                markup=(ROOT/path).read_text(encoding='utf-8')
                self.assertRegex(markup,r'href="(?:\.\./)?assets/atlas\.css(?:\?[^"]*)?"')
                self.assertIn('class="wrap nav"',markup)

if __name__=='__main__': unittest.main()
