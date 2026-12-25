"""Actual homepage/directory EN/FA, facets, overflow and keyboard browser gate."""
import functools,json,os,threading,subprocess
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
def main():
 rows=json.loads((ROOT/'data/public_examples.json').read_text())['items']
 f=json.loads((ROOT/'data/public_facet_index.json').read_text())['items']
 source={x['id']:x for x in f}
 node="""const fs=require('fs'),vm=require('vm');const s=vm.runInNewContext(fs.readFileSync('index.html','utf8').match(/<script id="atlas-search-core">([\s\S]*?)<\/script>/)[1]+';AtlasSearch;');const rows=JSON.parse(fs.readFileSync('data/public_examples.json')).items;console.log(JSON.stringify(s.select(rows,'',{category:'',license:'',archive:'',sort:'name'},new Map()).map(x=>x.id)));"""
 baseline=json.loads(subprocess.check_output(['node','-e',node],cwd=ROOT))
 assert len(baseline)==len(rows)
 slug=lambda x:x[7:].replace('/','--').lower()+'.html'
 server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT.parent)))
 threading.Thread(target=server.serve_forever,daemon=True).start()
 base=f'http://127.0.0.1:{server.server_port}/{ROOT.name}/';failures=[];observations=[]
 def exhaust(page):
  while page.locator('#atlas-load-more').is_visible():page.locator('#atlas-load-more').click()
  return page.locator('#cards h3 a').evaluate_all("(xs)=>xs.map(x=>new URL(x.href).pathname.split('/').pop())")
 try:
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=os.getenv('ATLAS_CHROMIUM'),args=['--no-sandbox'])
   for width in (320,390,768,1440):
    for route in ('','tools/index.html'):
     for lang in ('en','fa'):
      page=browser.new_page(viewport={'width':width,'height':920})
      page.goto(base+route+'?lang='+lang,wait_until='networkidle')
      expect(page.locator('html')).to_have_attribute('lang',lang)
      expect(page.locator('html')).to_have_attribute('dir','rtl' if lang=='fa' else 'ltr')
      expect(page.locator('#cards article')).to_have_count(min(36,len(rows)))
      expect(page.locator('#footer-topics')).to_have_text('راهنماهای موضوعی مهندسی هوش مصنوعی' if lang=='fa' else 'AI engineering topic guides')
      expect(page.locator('#footer-freshness')).to_have_text('تازگی منابع' if lang=='fa' else 'Source freshness')
      assert page.locator('#footer-topics').get_attribute('href').endswith('ecosystem/topics/index.html')
      assert page.locator('#footer-freshness').get_attribute('href').endswith('ecosystem/freshness/index.html')
      if lang=='fa':assert 'lang=fa' in page.locator('.navlinks a').nth(1).get_attribute('href')
      page.add_script_tag(path=os.environ['ATLAS_AXE_PATH'])
      axe=page.evaluate("async()=>await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})")
      overflow=page.evaluate('document.documentElement.scrollWidth>innerWidth')
      if axe['violations'] or overflow:failures.append({'route':route,'lang':lang,'width':width,'overflow':overflow,'axe':[(v['id'],[n['target'] for n in v['nodes']][:6]) for v in axe['violations']]})
      observations.append({'route':route,'lang':lang,'width':width,'overflow':overflow,'violations':len(axe['violations'])})
      if width==1440:
       assert exhaust(page)==[slug(x) for x in baseline]
       for value,predicate in [('documented',lambda x:x['documented']),('unknown',lambda x:not x['pinned'])]:
        page.locator('#basis').select_option(value)
        expected=[slug(x) for x in baseline if predicate(source[x])]
        assert exhaust(page)==expected,(route,lang,value)
        page.reload();expect(page.locator('#basis')).to_have_value(value)
       page.locator('#basis').select_option('')
      page.close()
   # Hold actual source metadata and facet responses independently; verify
   # the precise focused action is retained across each card replacement.
   metadata_body=(ROOT/'data/source_metadata.json').read_text()
   facet_body=(ROOT/'data/public_facet_index.json').read_text()
   for route_name in ('','tools/index.html'):
    for lang in ('en','fa'):
     page=browser.new_page(viewport={'width':390,'height':844})
     pending={}
     page.route('**/source_metadata.json',lambda route:pending.update(metadata=route))
     page.route('**/public_facet_index.json',lambda route:pending.update(facets=route))
     page.goto(base+route_name+'?lang='+lang,wait_until='domcontentloaded')
     expect(page.locator('#cards article')).to_have_count(min(36,len(rows)))
     for _ in range(100):
      if len(pending)==2:break
      page.wait_for_timeout(50)
     assert set(pending)=={'metadata','facets'},(route_name,lang,'delayed requests missing')
     focus=page.locator('#cards article').first.locator('[data-focus-action="compare"]')
     focus.focus();expect(focus).to_be_focused()
     identity=page.evaluate("document.activeElement.closest('article').dataset.cardId")
     for key,body in [('metadata',metadata_body),('facets',facet_body)]:
      page.evaluate("document.activeElement.dataset.qaOldFocus='1'")
      pending[key].fulfill(status=200,content_type='application/json',body=body)
      expect(page.locator('[data-qa-old-focus]')).to_have_count(0)
      assert page.evaluate("document.activeElement?.closest('article')?.dataset.cardId")==identity
      assert page.evaluate("document.activeElement?.dataset.focusAction")=='compare'
      assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
     # When focus is outside the card list, normal refresh must not steal it.
     page.locator('#filters input[name=q]').focus();page.evaluate('render()');expect(page.locator('#filters input[name=q]')).to_be_focused()
     observations.append({'route':route_name,'lang':lang,'width':390,'async_card_focus':'PASS'})
     page.close()
   # If an active unknown-license result disappears when metadata arrives,
   # return focus to search rather than losing it to document.body.
   page=browser.new_page(viewport={'width':390,'height':844})
   pending={}
   page.route('**/source_metadata.json',lambda route:pending.update(metadata=route))
   page.route('**/public_facet_index.json',lambda route:route.fulfill(status=200,content_type='application/json',body=facet_body))
   page.goto(base+'?license=unknown',wait_until='domcontentloaded')
   expect(page.locator('#cards article')).to_have_count(min(36,len(rows)))
   for _ in range(100):
    if 'metadata' in pending:break
    page.wait_for_timeout(50)
   assert 'metadata' in pending
   active=page.locator('#cards article').first.locator('[data-focus-action="title"]')
   active.focus();expect(active).to_be_focused()
   synthetic={'items':[{'id':x['id'],'license_spdx':'MIT','archived':False,'checked_at':'2026-12-25T00:00:00Z'} for x in rows]}
   pending['metadata'].fulfill(status=200,content_type='application/json',body=json.dumps(synthetic))
   expect(page.locator('#cards article')).to_have_count(0)
   expect(page.locator('#filters input[name=q]')).to_be_focused()
   observations.append({'route':'','lang':'en','width':390,'removed_result_focus':'PASS'})
   page.close()
   page=browser.new_page()
   page.route('**/public_facet_index.json',lambda route:route.fulfill(status=503,body='Unavailable'))
   page.goto(base+'?basis=unknown',wait_until='networkidle')
   expect(page.locator('#cards article')).to_have_count(0)
   expect(page.locator('#evidence-facet-status')).to_be_visible()
   page.locator('#basis').select_option('')
   expect(page.locator('#cards article')).to_have_count(36)
   page.close()
   browser.close()
 finally:server.shutdown()
 Path('ux-facet-browser-receipt.json').write_text(json.dumps({'observations':observations,'failures':failures,'scope':'Scoped lab only, not manual WCAG certification'},indent=2)+'\n')
 for f in failures:print('::error::'+json.dumps(f))
 if failures:raise SystemExit(1)
 print('PASS 16 route/locale/viewport checks; exact catalogue and strict facet order + fail closed')
if __name__=='__main__':
 try:main()
 except Exception:
  import traceback
  print('::error::UX facet browser error: '+' | '.join(traceback.format_exc().splitlines()[-12:]))
  raise
