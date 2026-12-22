import json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from build_tool_pages import _public_claims
class DocumentedClaims(unittest.TestCase):
 def test_exact_scope_and_pins(self):
  manifest=json.loads((ROOT/"data/public_examples.json").read_text())["items"];ids={x["id"] for x in manifest}
  data=json.loads((ROOT/"data/public_documented_claims.json").read_text())["items"]
  result=_public_claims(data,ids);self.assertEqual(len(result),len(data));self.assertGreaterEqual(len(result),20)
  self.assertTrue(all(claim["independent_runtime"]=="NOT_RUN" for entry in data for claim in entry["claims"]))
  self.assertTrue(all(x["root_terms"]["status"]=="EXCERPT_READ_NOT_LEGAL_AUDIT" for x in data))
  self.assertEqual(len(set(result)),len(result))
 def test_bad_cross_repo_and_runtime_claim_rejected(self):
  data=json.loads((ROOT/"data/public_documented_claims.json").read_text())["items"];entry=json.loads(json.dumps(data[0]));ids={entry["id"]}
  entry["claims"][0]["source_url"]="https://github.com/unknown/source/blob/"+entry["source_pin"]+"/README.md"
  with self.assertRaises(ValueError):_public_claims([entry],ids)
  entry=json.loads(json.dumps(data[0]));entry["claims"][0]["independent_runtime"]="PASS"
  with self.assertRaises(ValueError):_public_claims([entry],ids)
 def test_rendered_profiles_and_exports(self):
  for f in ('public_pinned_evidence.json','public_documented_claims.json'):
   self.assertIn("data/"+f,(ROOT/".github/workflows/pages.yml").read_text())
  page=(ROOT/"tools/openai--whisper.html").read_text()
  self.assertIn("Documented characteristics",page);self.assertIn("FFmpeg",page);self.assertIn("Persian-specific accuracy",page);self.assertIn("Not run",page)
  self.assertIn("Pinned source documents",page);self.assertIn("Recorded evidence history",page)

 def test_compact_facet_index(self):
  source=json.loads((ROOT/"data/public_examples.json").read_text())["items"]
  index=json.loads((ROOT/"data/public_facet_index.json").read_text())
  self.assertEqual({x["id"] for x in index["items"]},{x["id"] for x in source})
  self.assertEqual(len(index["items"]),len(source))
  self.assertTrue(all(set(x)=={"id","pinned","documented","deploy","platform"} for x in index["items"]))
  self.assertIn("data/public_facet_index.json",(ROOT/".github/workflows/pages.yml").read_text())
