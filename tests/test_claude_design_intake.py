import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class ClaudeIntakeTests(unittest.TestCase):
    def test_receipt_scope_and_source_dispositions(self):
        packet = json.loads((ROOT / "docs/reviews/CLAUDE_DESIGN_AND_AUTOMATION_2026-12-20.json").read_text())
        data = json.loads((ROOT / "data/public_examples.json").read_text())
        items = data if isinstance(data, list) else data["items"]
        index = {x["id"]: x for x in items}
        records = packet["records"]
        self.assertEqual(len(records), 20)
        self.assertEqual(len({r["card"] for r in records}), 20)
        self.assertEqual(sum(packet["dispositions"].values()), 20)
        for row in records:
            self.assertEqual(row["runtime"], "NOT_RUN")
            if row.get("outcome") == "NOT_LISTED":
                self.assertFalse(set(row) & {"id", "source_pin", "evidence"})
                continue
            self.assertIn(row["id"], index)
            if row.get("private", "").startswith("ADDED_"):
                self.assertEqual(index[row["id"]]["status"], row["private"][6:])
                self.assertFalse(index[row["id"]]["review"]["install_approved"])
            if "source_pin" in row:
                self.assertRegex(row["source_pin"], r"^[a-f0-9]{40}$")
                for evidence in row["evidence"]:
                    self.assertRegex(evidence["blob_sha"], r"^[a-f0-9]{40}$")
                    self.assertTrue(evidence["url"].endswith("/blob/" + row["source_pin"] + "/" + evidence["path"]))
        official = [r for r in items if r["id"] == "github:anthropics/claude-plugins-official"]
        self.assertEqual(len(official), 1)
        if isinstance(data, dict):
            self.assertIn("frontend-design", official[0]["description"])
            self.assertNotIn("image_sha256", packet)
            self.assertNotIn("protected_discovery", packet)
        else:
            c = ROOT / "docs/atlas-intake/discovery-cursor-2026-12-20.json"
            import hashlib
            value = c.read_bytes()
            digest = hashlib.sha1(f"blob {len(value)}\0".encode() + value).hexdigest()
            self.assertEqual(digest, packet["protected_discovery"]["cursor_blob_sha"])
