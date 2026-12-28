"""Typography source and deployment guard; no browser/network required."""
import hashlib, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class TypographyTests(unittest.TestCase):
    def test_exact_self_hosted_ofl_asset(self):
        font=ROOT/'assets/fonts/Vazirmatn-Variable.woff2'
        data=font.read_bytes()
        self.assertEqual(len(data),111152)
        self.assertEqual(data[:4],b'wOF2')
        self.assertEqual(hashlib.sha256(data).hexdigest(),'4e3fa217d38fdafc1fea4414ceb58ca5e662cf0ab5fa735a8c8c20e8b42cad92')
        self.assertIn('SIL OPEN FONT LICENSE', (ROOT/'assets/fonts/Vazirmatn-OFL.txt').read_text().upper())
        self.assertTrue((ROOT/'assets/fonts/Vazirmatn-AUTHORS.txt').is_file())
    def test_shared_css_and_generated_template(self):
        css=(ROOT/'assets/atlas.css').read_text()
        self.assertIn("url('fonts/Vazirmatn-Variable.woff2')",css)
        self.assertIn('font-weight:100 900',css)
        self.assertIn('font-display:swap',css)
        self.assertIn('font:16px/1.53 var(--atlas-ui-font)',css)
        self.assertNotIn('fonts.googleapis.com',css)
        self.assertNotIn('font-size:.72rem',css)
        for p in ['assets/atlas.css','assets/compare-studio.css','bootstrap/template.html']:
            self.assertNotIn('font-family:system-ui,sans-serif',(ROOT/p).read_text())
        self.assertIn('cp -r assets _site/assets',(ROOT/'.github/workflows/pages.yml').read_text())
if __name__=='__main__':unittest.main()
