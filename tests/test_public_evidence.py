import json
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from build_public_evidence import build_evidence
from build_tool_pages import build

class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.manifest=json.loads((ROOT/"data/public_examples.json").read_text())
        self.metadata=json.loads((ROOT/"data/source_metadata.json").read_text())
    def test_allowlisted_only_and_no_runtime_claim(self):
        bad={"id":"github:private/hidden","canonical_url":"https://github.com/private/hidden","license_spdx":"MIT","checked_at":"2026-12-22T10:00:00Z","private_secret":"must not export"}
        evidence=build_evidence(self.manifest,{"items":self.metadata["items"]+[bad]})
        ids={r["id"] for r in evidence["items"]}
        self.assertEqual(ids,{r["id"] for r in self.manifest["items"]})
        self.assertNotIn("github:private/hidden",ids)
        self.assertTrue(all(r["runtime"]=="NOT_RUN" and r["security"]=="NOT_RUN" and r["license_compliance"]=="NOT_RUN" for r in evidence["items"]))
        self.assertTrue(all(r["review_state"]=="SOURCE_LINK_VERIFIED_ONLY" for r in evidence["items"]))
    def test_missing_mismatch_and_unreviewed_remain_unknown(self):
        item=self.manifest["items"][0]
        bad={"id":item["id"],"canonical_url":"https://github.com/example/wrong","license_spdx":"MIT","checked_at":"2026-12-22T10:00:00Z"}
        row=build_evidence({"items":[item]},{"items":[bad]})["items"][0]
        self.assertIsNone(row["source_checked_at"])
        self.assertEqual(row["upstream_license"],"UNKNOWN")
        self.assertEqual(row["price"],"UNKNOWN")
    def test_deterministic_profiles_and_export(self):
        build()
        expected=build_evidence(self.manifest,self.metadata)
        actual=json.loads((ROOT/"data/public_evidence.json").read_text())
        self.assertEqual(expected,actual)
        for item in self.manifest["items"]:
            slug=item["id"][7:].replace("/","--").lower()
            text=(ROOT/"tools"/(slug+".html")).read_text()
            self.assertIn("Source link verified only",text)
            self.assertIn("Not run",text)
            self.assertIn("application/ld+json",text)
            self.assertIn("compare/index.html?tool=",text)
            self.assertIn("public_evidence.json",text)
        self.assertIn("data/public_evidence.json",(ROOT/".github/workflows/pages.yml").read_text())
if __name__=="__main__":unittest.main()
