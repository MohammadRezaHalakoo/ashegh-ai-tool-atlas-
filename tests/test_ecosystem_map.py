import json, unittest
from html.parser import HTMLParser
from pathlib import Path
from collections import Counter
from urllib.parse import urlsplit,parse_qs

ROOT=Path(__file__).resolve().parents[1]

class MapParser(HTMLParser):
    def __init__(self):
        super().__init__(); self.groups=[]; self.items=[]; self.map_category=None; self.pending=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="details" and "data-map-category" in a:
            self.map_category=a["data-map-category"]; self.groups.append(self.map_category)
        elif tag=="li" and "data-map-tool-id" in a:
            self.pending=(self.map_category,a["data-map-tool-id"])
        elif tag=="a" and self.pending:
            self.items.append((*self.pending,a["href"])); self.pending=None
    def handle_endtag(self,tag):
        if tag=="details":self.map_category=None

class EcosystemRelationshipMap(unittest.TestCase):
    def test_all_catalogue_memberships_and_profile_links(self):
        source=json.loads((ROOT/"data/public_examples.json").read_text())["items"]
        page=(ROOT/"ecosystem/index.html").read_text()
        parser=MapParser();parser.feed(page)
        expected={i["id"]:i["category"] for i in source}
        self.assertEqual(len(parser.items),len(expected))
        self.assertEqual({i:c for c,i,_ in parser.items},expected)
        self.assertEqual(Counter(parser.groups),Counter({i["category"]:1 for i in source}))
        for _,i,href in parser.items:
            self.assertEqual(href,"../tools/"+i.removeprefix("github:").replace("/","--").lower()+".html")
            self.assertTrue((ROOT/"ecosystem"/href).is_file())
        self.assertIn('aria-label="Filter map" hidden',page)
        self.assertIn('role="status"',page)
        self.assertIn("not integration, compatibility, endorsement",page)
        self.assertIn('src="../assets/ecosystem-map.js" defer',page)
        self.assertTrue((ROOT/"assets/ecosystem-map.js").is_file())
