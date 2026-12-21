import json
import re
import unittest
from html import unescape
from pathlib import Path
from urllib.parse import urlsplit, parse_qs

ROOT=Path(__file__).resolve().parents[1]
class PublicDomainFilters(unittest.TestCase):
 def test_named_shortcuts_resolve_to_nonempty_actual_categories(self):
  data=json.loads((ROOT/'data/public_examples.json').read_bytes())['items']
  cats={x['category'] for x in data}
  for name in ('index.html','tools/index.html'):
   s=(ROOT/name).read_text()
   links=re.findall(r'data-domain-label="([^"]+)" href="([^"]+)"',s)
   self.assertEqual(len(links),11)
   self.assertEqual(len({n for n,_ in links}),11)
   for label,link in links:
    url=urlsplit(unescape(link))
    self.assertEqual(url.fragment,'catalogue')
    self.assertEqual(parse_qs(url.query),{'category':[unescape(label)]})
    self.assertIn(unescape(label),cats)
  trading={x['id'] for x in data if x['category']=='Trading Research & Backtesting'}
  self.assertTrue({'github:mementum/backtrader','github:matplotlib/mplfinance','github:ritonchain/opentick','github:margbug01/openbar','github:openbq-org/openbb','github:nautechsystems/nautilus_trader','github:eleven-trading/tradenote'} <= trading)
  self.assertTrue({'github:microsoft/qlib','github:stefan-jansen/zipline-reloaded','github:pmorissette/bt','github:stefan-jansen/machine-learning-for-trading','github:tradingview/lightweight-charts'} <= trading)
  self.assertIn('github:thu-maic/openmaic',{x['id'] for x in data if x['category']=='Learning & Education'})
 def test_public_crosswalk_preserves_private_boundary(self):
  s=(ROOT/'docs/PUBLIC_DOMAIN_CROSSWALK.md').read_text()
  self.assertEqual(len(re.findall(r'^\| [^|]+ \| [^|]+ \|$',s,re.M)),26)
  self.assertIn('historical research only',s)
  self.assertIn('no private ERP/workplace data',s)
