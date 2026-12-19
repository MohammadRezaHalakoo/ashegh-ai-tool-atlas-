"""Check uai has one canonical source reference, not runtime approval."""
import json,re,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(path):
 return json.loads((ROOT/path).read_bytes())
class TestUaiIntake(unittest.TestCase):
 def test_source_reference(self):
  r=read("docs/reviews/UAI_2026-12-19_SOURCE_RECEIPT.json")
  rows=[x for x in read('data/public_examples.json')['items'] if x["id"]==r["id"]]
  self.assertEqual(len(rows),1)
  self.assertEqual(rows[0]["url"],r["url"])
  self.assertEqual(r["runtime"],"NOT_RUN")
  self.assertFalse(r["installation_approved"])
  self.assertEqual(r["observed_root_license"],"MIT")
  self.assertEqual(r["model_and_dependency_licenses"],"NOT_REVIEWED")
  self.assertEqual({e["path"] for e in r["evidence"]},{"README.md","LICENSE"})
  self.assertRegex(r["source_pin"],r"^[a-f0-9]{40}$")
  for e in r["evidence"]:
   self.assertRegex(e["blob_sha"],r"^[a-f0-9]{40}$")
   self.assertEqual(e["url"],r["url"]+"/blob/"+r["source_pin"]+"/"+e["path"])
  self.assertEqual(rows[0]["category"],"Local Inference")
