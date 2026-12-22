import subprocess, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class CompareStudioTests(unittest.TestCase):
    def test_public_sources_and_cohort_boundaries(self):
        script=r"""
const assert=require('node:assert/strict'),fs=require('node:fs'),m=require('./assets/compare-studio.js'),base=require('./assets/compare-tools.js');
const read=p=>JSON.parse(fs.readFileSync(p)),allowed=base.catalogIndex(read('data/public_examples.json')),source=read('compare/studio-evidence.json'),claims=m.claimsIndex(read('data/public_documented_claims.json'),allowed),r=m.validateStudio(source,allowed);
assert.equal(r.groups.length,2);assert.equal(r.cohorts.length,2);assert.equal(claims.size,JSON.parse(fs.readFileSync("data/public_documented_claims.json","utf8")).items.length);assert.equal(claims.get("github:github/spec-kit").size,3);
assert.equal(claims.get('github:openai/whisper').get('deployment').value,'Local inference reference');
assert.equal(m.safeSource('https://github.com.evil.test/a/b/blob/'+'a'.repeat(40)+'/README','a'.repeat(40)),'');
assert.equal(m.safeSource('https://github.com/a/b/blob/'+'b'.repeat(40)+'/README','a'.repeat(40)),'');
assert.deepEqual(r.cohorts[0].rows.map(r=>r.seconds),[143,65,63]);assert.deepEqual(r.cohorts[1].rows.map(r=>r.seconds),[418,125,157]);
const rows=m.cohortRows(r.cohorts[0],['github:openai/whisper','github:ollama/ollama','github:systran/faster-whisper']);
assert.equal(rows[1].row,null);assert.equal(rows[2].row.memory,4525);
const bad=structuredClone(source);bad.cohorts[0].rows.push({id:'github:private/not-public',version:'v1',seconds:1,memory:1});
assert.equal(m.validateStudio(bad,allowed).cohorts.length,1);
const invalid=structuredClone(source);invalid.cohorts[0].metrics[1].unit='tokens';
assert.equal(m.validateStudio(invalid,allowed).cohorts.length,1);
assert.equal(m.visibleRow('cost','hardware'),false);assert.equal(m.visibleRow('cost','price'),true);assert.equal(m.visibleRow('performance','hardware'),true);
"""
        subprocess.run(['node','-e',script],cwd=ROOT,check=True)
if __name__=='__main__':unittest.main()
