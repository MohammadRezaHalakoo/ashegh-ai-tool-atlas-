import json
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
class FreeApiAtlasTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "data/free_ai_model_api.json").read_text(encoding="utf-8"))
    def test_reference_only(self):
        providers = {p["id"] for p in self.data["providers"]}
        self.assertEqual(len(providers), len(self.data["providers"]))
        ids = set()
        for row in self.data["providers"] + self.data["models"]:
            self.assertNotIn(row["id"], ids)
            ids.add(row["id"])
            self.assertTrue(row["source_url"].startswith("https://"))
            self.assertEqual(row["runtime_status"], "NOT_RUN")
            self.assertFalse(row["approved_for_execution"])
            self.assertEqual(row["privacy"], "UNVERIFIED")
        for model in self.data["models"]:
            self.assertIn(model["provider"], providers)
            self.assertEqual(model["id"], model["provider"] + ":" + model["model_id"])
            self.assertEqual(model["evidence"], "OFFICIAL_DOCUMENTATION")
        self.assertTrue(all(not r["approved_for_execution"] for r in self.data["routes"]))
    def test_new_domain_and_link(self):
        self.assertIn("topic:free-llm-api", (ROOT/"scripts/discover_candidates.py").read_text())
        self.assertIn('href="free-ai-api/index.html"', (ROOT/"index.html").read_text())
        self.assertIn("../data/free_ai_model_api.json", (ROOT/"free-ai-api/index.html").read_text())
        self.assertIn("cp -r free-ai-api _site/free-ai-api", (ROOT/".github/workflows/pages.yml").read_text())
        self.assertNotIn("ashegh-universal-agent-intelligence", json.dumps(self.data))
        self.assertTrue(all(x["evidence"]=="OFFICIAL_DOCUMENTATION" for x in self.data["providers"]))
        pending=json.loads((ROOT/"data/free_ai_api_provider_watchlist.json").read_text())
        self.assertTrue(all(x["evidence"]=="COMMUNITY_REPORT_ONLY" for x in pending["providers"]))
        self.assertFalse({x["id"] for x in pending["providers"]} & {x["id"] for x in self.data["providers"]})
        self.assertNotIn("free_ai_api_provider_watchlist.json",(ROOT/".github/workflows/pages.yml").read_text())
        self.assertNotIn("free_ai_api_discovery_candidates.json",(ROOT/".github/workflows/pages.yml").read_text())

    def test_phase_two_rubric_and_trial_separation(self):
        d = self.data
        self.assertEqual(sum(c["weight"] for c in d["evaluation"]["criteria"]), 100)
        self.assertIsNone(d["evaluation"]["score"])
        for model in d["models"]:
            self.assertIsNone(model["evaluation_score"])
            if model["provider"] in ("cerebras","alibaba"):
                self.assertIn(model["access"], ("TRIAL_CREDITS","NEW_USER_QUOTA"))
                self.assertNotIn("price_usd_per_million", model)
        self.assertTrue({"google-gemini","zai","cerebras","alibaba"} <= {p["id"] for p in d["providers"]})
