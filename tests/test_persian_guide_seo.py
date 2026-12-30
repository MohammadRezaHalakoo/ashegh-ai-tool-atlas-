import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin,urlsplit
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
BASE='https://mohammadrezahalakoo.github.io/ashegh-ai-tool-atlas-/'
URL=BASE+'ecosystem/fa-guide.html'
class Page(HTMLParser):
 def __init__(self):super().__init__();self.tags=[]
 def handle_starttag(self,t,a):self.tags.append((t,dict(a)))
class PersianGuideSEO(unittest.TestCase):
 def test_metadata_sitemap_and_crawlable_links(self):
  p=Page();p.feed((ROOT/'ecosystem/fa-guide.html').read_text(encoding='utf-8'));meta=[a for t,a in p.tags if t=='meta'];links=[a for t,a in p.tags if t=='link'];anchors=[a['href'] for t,a in p.tags if t=='a' and 'href' in a]
  self.assertIn(('html',{'lang':'fa','dir':'rtl'}),p.tags);self.assertEqual(sum(t=='h1' for t,_ in p.tags),1)
  self.assertEqual([x.get('href') for x in links if x.get('rel')=='canonical'],[URL]);self.assertFalse(any('hreflang' in x for x in links));self.assertEqual([x.get('content') for x in meta if x.get('name')=='robots'],['index,follow'])
  desc=[x.get('content','') for x in meta if x.get('name')=='description'];self.assertEqual(len(desc),1);self.assertIn('فارسی',desc[0])
  loc=[x.text for x in ET.parse(ROOT/'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')];self.assertEqual(loc.count(URL),1);self.assertEqual(len(loc),len(set(loc)))
  for href in anchors:
   if href.startswith('#'):continue
   u=urlsplit(urljoin(URL,href));self.assertIn(u.scheme+'://'+u.netloc+u.path,loc,href)
  self.assertIn('ecosystem/fa-guide.html',(ROOT/'scripts/build_tool_pages.py').read_text(encoding='utf-8'));self.assertIn('ecosystem/fa-guide.html',(ROOT/'src/components/DiscoveryStudio.tsx').read_text(encoding='utf-8'))
