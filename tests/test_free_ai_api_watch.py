import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch
ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("watch", ROOT / "scripts/discover_free_ai_api.py")
watch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(watch)

class FreeApiWatchTests(unittest.TestCase):
    def fixtures(self):
        return ({"nvidia":{"models":{"new-model":{"cost":{"input":0,"output":0}},
                   "paid":{"cost":{"input":0,"output":1}},
                   "unknown":{"cost":{"input":0}}}}},
                {"data":[{"id":"lab/test:free","pricing":{"prompt":"0","completion":"0"}},
                           {"id":"lab/paid:free","pricing":{"prompt":"0","completion":"1"}},
                           {"id":"lab/other","pricing":{"prompt":"0","completion":"0"}}]},
                {"catalog_updated_at":"2026-12-13","providers":[{"slug":"nvidia-nim","free_models_count":80}]})
    def test_only_explicit_zero_both_sides_and_free_router_suffix(self):
        result = watch.collect(*self.fixtures())
        self.assertEqual([x["id"] for x in result["models"]], ["nvidia:new-model","openrouter:lab/test:free"])
        self.assertTrue(all(not x["approved_for_execution"] and x["runtime_status"]=="NOT_RUN" for x in result["models"]))
        self.assertEqual(result["provider_reports"][0]["state"],"COMMUNITY_REPORT_ONLY")
    def test_malformed_source_fails_closed(self):
        models, router, community = self.fixtures()
        with self.assertRaises(ValueError):
            watch.collect(models, {}, community)
        self.assertFalse(watch.zero(None))
        self.assertFalse(watch.zero(False))
    def test_source_failure_does_not_write(self):
        with patch.object(watch, "read_source", side_effect=ValueError("test")):
            with patch.object(watch, "OUT") as output:
                with self.assertRaises(ValueError):
                    watch.main()
                output.with_suffix.assert_not_called()
    def test_unapproved_source_rejected_without_network(self):
        with patch.object(watch.urllib.request, "urlopen") as opener:
            with self.assertRaises(ValueError):
                watch.read_source("https://example.com/")
            opener.assert_not_called()

    def test_curated_dedup_and_recheck(self):
        models, router, community = self.fixtures()
        router["data"][0]["architecture"] = {"input_modalities":["text","image","unknown"]}
        router["data"][0]["supported_parameters"] = ["tools"]
        result = watch.collect(models, router, community, {"models":[{"id":"nvidia:new-model"},{"id":"openrouter:lab/gone:free"}]})
        self.assertEqual(result["reviewed_matches"], ["nvidia:new-model"])
        self.assertEqual(result["recheck_required"], ["openrouter:lab/gone:free"])
        self.assertEqual(len(result["models"]), 1)
        self.assertEqual(result["models"][0]["reported_input_modalities"], ["image","text"])
        self.assertTrue(result["models"][0]["reported_tool_calling"])
