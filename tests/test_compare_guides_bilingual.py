"""Static bilingual guide contract: original route/evidence links and exact IDs."""
import json,re,unittest
from html.parser import HTMLParser
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
GUIDES={
 'agent-frameworks':['langchain-ai/langchain','langchain-ai/langgraph','microsoft/autogen','crewaiinc/crewai','browser-use/browser-use'],
 'rag-search':['run-llama/llama_index','chroma-core/chroma','qdrant/qdrant'],
 'mcp':['modelcontextprotocol/servers','modelcontextprotocol/python-sdk'],
 'llm-serving':['vllm-project/vllm','ggml-org/llama.cpp','ollama/ollama','berriai/litellm']}
class GuideParser(HTMLParser):
 def __init__(self):super().__init__();self.tags=[]
 def handle_starttag(self,tag,attrs):self.tags.append((tag,dict(attrs)))
class BilingualGuides(unittest.TestCase):
 def test_original_ids_and_language_metadata(self):
  manifest=json.loads((ROOT/'data/public_examples.json').read_text())
  ids={x['id'].lower() for x in manifest['items']}
  for slug,original in GUIDES.items():
   with self.subTest(slug=slug):
    text=(ROOT/'compare'/f'{slug}.html').read_text()
    parser=GuideParser();parser.feed(text)
    tags=parser.tags
    container=next(a for t,a in tags if a.get('id')=='items')
    self.assertEqual(json.loads(container['data-guide-ids']),['github:'+x for x in original])
    self.assertEqual(container['data-manifest'],'../data/public_examples.json')
    self.assertTrue(set(json.loads(container['data-guide-ids'])) <= ids)
    self.assertEqual([a.get('href') for t,a in tags if t=='link' and a.get('rel')=='canonical'],['https://mohammadrezahalakoo.github.io/ashegh-ai-tool-atlas-/compare/'+slug+'.html'])
    for tag in ['h1','h2','li','summary']:
     rows=[a for t,a in tags if t==tag]
     self.assertTrue(rows)
     self.assertTrue(all(a.get('data-classic-en') and re.search('[\u0600-\u06ff]',a.get('data-classic-fa','')) for a in rows))
    self.assertEqual([a['src'] for t,a in tags if t=='script'],['../assets/atlas-classic.js','../assets/atlas-compare-guide.js'])
 def test_browser_behavior_contract(self):
  s=(ROOT/'assets/atlas-compare-guide.js').read_text()
  for token in ['textContent = item.description','p.lang = \'en\'','p.dir = \'ltr\'','noopener noreferrer','credentials:\'same-origin\'','aria-busy','button.addEventListener(\'click\', load','matchMedia(\'(max-width:680px)\')','localHref(\'../tools/']:
   self.assertIn(token,s)
  self.assertNotIn('innerHTML',s)
