"""Regression cases for lossless shared stylesheet URL pinning."""
import unittest
from prepare_astro_candidate import version_css

V=b'aa6c7ae0fc29'
BASE='https://mohammadrezahalakoo.github.io/ashegh-ai-tool-atlas-/'

class StylesheetVersion(unittest.TestCase):
    def test_existing_unversioned_and_versioned_links(self):
        for route,relative in [('',b'assets/atlas.css'),('ecosystem/',b'../assets/atlas.css'),('ecosystem/graph/',b'../../assets/atlas.css'),('tools/openai--whisper.html',b'../assets/atlas.css'),('compare/',b'/ashegh-ai-tool-atlas-/assets/atlas.css')]:
            for old in (b'',b'?v=9def69df3786',b'?v=aa6c7ae0fc29'):
                with self.subTest(route=route,old=old):
                    original=b'<html><link rel="stylesheet" href="'+relative+old+b'"><link rel="stylesheet" href="other.css"><a href="'+relative+b'">Docs</a></html>'
                    actual,count=version_css(original,BASE+route,V)
                    expected=original.replace(b'href="'+relative+old+b'"><link',b'href="'+relative+b'?v='+V+b'"><link',1)
                    self.assertEqual((actual,count),(expected,1))
                    self.assertEqual(version_css(actual,BASE+route,V),(actual,1))
    def test_no_matching_link_unchanged(self):
        original=b'<html><link rel="stylesheet" href="other.css?v=123"><a href="assets/atlas.css">asset</a></html>'
        self.assertEqual(version_css(original,BASE,V),(original,0))
    def test_unexpected_query_or_destination_fails_closed(self):
        for href in (b'assets/atlas.css?v=9def69df3786&x=3',b'../assets/atlas.css'):
            with self.subTest(href=href):
                with self.assertRaises(AssertionError):
                    version_css(b'<link rel="stylesheet" href="'+href+b'">',BASE,V)

if __name__=='__main__':unittest.main()
