import json,unittest,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from build_pinned_evidence import build_sidecar
A="a"*40;B="b"*40;C="c"*40;ID="github:example/project"
manifest={"items":[{"id":ID,"url":"https://github.com/Example/Project"},{"id":"github:example/unreviewed","url":"https://github.com/example/unreviewed"}]}
def record(path="README.md",blob=B,pin=A,**kw):
    return {**{"id":ID,"source_pin":pin,"runtime":"NOT_RUN","public":"ADDED_REFERENCE","evidence":[{"path":path,"blob_sha":blob}],"root_terms":"MIT"},**kw}
def receipt(*rows):return {"2026-12-22.json":{"records":list(rows)}}
class PinnedEvidenceTest(unittest.TestCase):
    def test_exact_membership_and_unknown_model_rights(self):
        out=build_sidecar(manifest,receipt(record(),record("LICENSE"),record("plugins/x/LICENSE")));row=out["items"][0]
        self.assertEqual(len(out["items"]),1);self.assertEqual(row["id"],ID);self.assertEqual(row["source_pin"],A);self.assertEqual(row["documentation"][0]["blob_sha"],B);self.assertEqual(row["root_terms"]["label"],"MIT");self.assertEqual(row["root_terms"]["files"][0]["path"],"LICENSE");self.assertEqual(row["other_evidence"][0]["kind"],"component_document");self.assertEqual(row["model_dependency_license_scope"],"NOT_REVIEWED");self.assertEqual(row["runtime"],"NOT_RUN");self.assertEqual(out["coverage"]["without_pinned_records"],1)
    def test_component_license_not_root(self):
        row=build_sidecar(manifest,receipt(record("plugins/x/LICENSE")))["items"][0]
        self.assertIsNone(row["root_terms"]["label"]);self.assertEqual(row["root_terms"]["status"],"NO_PINNED_ROOT_FILE")
    def test_negative_and_cross_source_rejection(self):
        out=build_sidecar(manifest,receipt(record(public="HOLD"),record(url="https://github.com/wrong/repo"),record(evidence=[{"path":"README.md","blob_sha":B,"url":"https://github.com/wrong/repo/blob/"+A+"/README.md"}]),record(path="../secret"),record(runtime="PASS"),record(id="github:unknown/private")))
        self.assertEqual(out["items"],[]);self.assertEqual(out["receipt_dispositions"]["negative_or_unknown_disposition"],1);self.assertEqual(out["receipt_dispositions"]["identity_mismatch"],1);self.assertEqual(out["receipt_dispositions"]["invalid_document_candidates"],2)
    def test_collision_rejects_revision_not_other_revision(self):
        out=build_sidecar(manifest,receipt(record(blob=B),record(blob=C),record(pin=C)))
        self.assertEqual(out["receipt_dispositions"]["rejected_pin_collisions"],1);self.assertEqual(out["items"][0]["source_pin"],C)
    def test_historical_path_not_fabricated_and_determinism(self):
        r=record(evidence=[],readme_blob=B,license_path="LICENSE",license_blob=C);x=build_sidecar(manifest,receipt(r))
        self.assertEqual(x["items"][0]["documentation"],[]);self.assertEqual(x["items"][0]["root_terms"]["files"][0]["blob_sha"],C)
        self.assertEqual(build_sidecar(manifest,receipt(record(),record("LICENSE"))),build_sidecar(manifest,receipt(record("LICENSE"),record())))
    def test_current_manifest_coverage(self):
        m=json.loads((ROOT/"data/public_examples.json").read_text());receipts={p.name:json.loads(p.read_text()) for p in (ROOT/"docs/reviews").glob("*.json")};x=build_sidecar(m,receipts)
        self.assertEqual(x["coverage"]["public_catalogue"],len(m["items"]));self.assertEqual(len(x["items"]),x["coverage"]["pinned_records"]);known={r["id"] for r in m["items"]};self.assertTrue(all(r["id"] in known for r in x["items"]));self.assertGreater(x["coverage"]["pinned_records"],0);self.assertEqual(x,build_sidecar(m,dict(reversed(list(receipts.items())))))
