"""Catalogue-driven compare autocomplete and home footer source routing."""
import subprocess, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class CompareSearchTests(unittest.TestCase):
    def test_public_search_exact_limit_alias_and_duplicates(self):
        script=r"""
const assert=require('node:assert/strict'),fs=require('node:fs');
const base=require('./assets/compare-tools.js'),search=require('./assets/compare-search.js');
const rows=JSON.parse(fs.readFileSync('./data/public_examples.json')), catalog=base.catalogIndex(rows);
assert.equal(catalog.size,rows.items.length);
assert.equal(search.rankCatalogue(catalog,'openai/whisper').items[0].id,'github:openai/whisper');
assert.equal(search.rankCatalogue(catalog,'SYSTRAN/faster-whisper').items[0].id,'github:systran/faster-whisper');
assert.equal(search.rankCatalogue(catalog,'').items.length,10);
assert.equal(search.rankCatalogue(catalog,'').total,catalog.size);
assert.equal(search.rankCatalogue(catalog,'never-found-987XYZ').total,0);
const excluded=['github:openai/whisper','github:systran/faster-whisper'];
const persian=search.rankCatalogue(catalog,'تشخيص گفتار',excluded);
assert.ok(persian.total>0);assert.ok(persian.items.length<=10);
assert.ok(persian.items.every(x=>catalog.has(x.id)&&!excluded.includes(x.id)));
assert.equal(search.normalize('كاربردِ يک'),'کاربرد یک');
assert.equal(search.rankCatalogue(catalog,'',[],999).items.length,20);
assert.ok(search.rankCatalogue(catalog,'whisper').items.every(x=>catalog.has(x.id)));
"""
        subprocess.run(['node','-e',script],cwd=ROOT,check=True)
    def test_routes_and_generated_footer(self):
        for path in ('index.html','tools/index.html'):
            html=(ROOT/path).read_text()
            for id in ('footer-topics','footer-freshness','footer-suggest-label','footer-suggest'):
                self.assertEqual(html.count('id="'+id+'"'),1)
            self.assertIn("write('#footer-topics','AI engineering topic guides'",html)
            self.assertIn("write('#footer-freshness','Source freshness'",html)
            self.assertNotIn("write('footer a:first-child'",html)
            self.assertIn('ecosystem/topics/index.html',html)
            self.assertIn('ecosystem/freshness/index.html',html)
        compare=(ROOT/'compare/index.html').read_text()
        self.assertIn('../assets/compare-search.js',compare)
        self.assertIn('id="compare-lang"',compare)
        self.assertIn('id="compare-language-note"',compare)
        self.assertEqual(compare.count('id="compare-tool-'),3)
if __name__=='__main__':unittest.main()
