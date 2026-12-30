"""Five-width FA/EN actual packaged route and interaction gate."""
import argparse,json,os
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from test_astro_migration_browser import serve
def main():
 p=argparse.ArgumentParser();p.add_argument('--candidate',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True);a=p.parse_args()
 server,base=serve(a.candidate);rows=[];axe=os.getenv('ATLAS_AXE_PATH')
 try:
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=os.getenv('ATLAS_CHROMIUM'),args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
   for width in (390,320,360,768,1280):
    for lang in ('en','fa'):
     page=browser.new_page(viewport={'width':width,'height':900},reduced_motion='reduce')
     routes=('','tools/','compare/','project-bootstrap/','ecosystem/','ecosystem/freshness/','ecosystem/graph/','ecosystem/topics/','ecosystem/ai-build-guide/','free-ai-api/','semantic/') if width in (390,1280) else ('','tools/','compare/','project-bootstrap/')
     for route in routes:
      errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
      page.goto(base+route+'?lang='+lang,wait_until='domcontentloaded')
      page.wait_for_function("document.documentElement.lang === "+json.dumps(lang))
      if route=='':
       expect(page.locator('.atlas-journey')).to_be_visible();page.locator('.atlas-journey').scroll_into_view_if_needed();page.locator('.journey-replay-drawer>summary').click();motion=page.locator('.atlas-journey .semantic-card');expect(motion).to_be_visible(timeout=30000);motion.locator('[data-control=next]').click();expect(motion).to_have_attribute('data-stage','1')
      elif route=='tools/':expect(page.locator('#cards article').first).to_be_visible()
      elif route=='compare/':expect(page.locator('#compare-submit')).to_be_enabled()
      elif route=='project-bootstrap/':
       expect(page.locator('#config-title')).to_be_visible();expect(page.locator('#blueprint-title')).to_be_hidden();page.locator('#wizard-next').click();expect(page.locator('#blueprint-title')).to_be_visible()
      elif route=='ecosystem/':
       expect(page.locator('#map-controls')).to_be_visible();page.locator('#map-query').fill('Whisper');expect(page.locator('#map-groups [data-map-tool-id]:visible').first).to_be_visible()
      elif route=='ecosystem/freshness/':
       expect(page.locator('#freshness-checks article')).to_have_count(20)
       expect(page.locator('#freshness-checks article:visible')).to_have_count(6)
       first=page.locator('#freshness-checks article:visible').first.get_attribute('data-freshness-id')
       page.locator('.freshness-pagination button').nth(1).click()
       expect(page.locator('#freshness-checks article:visible')).to_have_count(6)
       assert page.locator('#freshness-checks article:visible').first.get_attribute('data-freshness-id')!=first
       page.locator('.freshness-pagination button').nth(2).click()
       expect(page.locator('#freshness-checks article:visible')).to_have_count(20)
       page.locator('#freshness-query').fill('zzzz-test-none');expect(page.locator('#freshness-checks article:visible')).to_have_count(0)
       page.locator('#freshness-query').fill('');expect(page.locator('#freshness-checks article:visible')).to_have_count(6)
      elif route=='ecosystem/graph/':expect(page.locator('#graph-ledger article')).to_have_count(30)
      elif route=='ecosystem/topics/':expect(page.locator('article#rag summary')).to_be_visible()
      elif route=='ecosystem/ai-build-guide/':expect(page.locator('.build-guide-disclosure').first).to_be_visible()
      elif route=='semantic/':expect(page.locator('#sem-lang')).to_be_visible()
      elif route=='free-ai-api/':
       expect(page.locator('#models article').first).to_be_visible();expect(page.locator('#models article:visible')).to_have_count(8);page.locator('#models .api-pagination button').last.click();expect(page.locator('#models article:visible')).to_have_count(8)
      assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),(route,width,lang)
      assert not errors,(route,width,lang,errors)
      violations=None
      if axe:
       page.add_script_tag(path=axe)
       violations=page.evaluate("async()=> (await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})).violations.filter(v=>v.impact==='critical'||v.impact==='serious').map(v=>({id:v.id,targets:v.nodes.map(n=>n.target)}))")
       assert not violations,(route,width,lang,violations)
      rows.append({'width':width,'lang':lang,'route':route,'interaction':'PASS','overflow':False,'errors':errors,'axe_serious_critical':violations})
      print('PASS',width,lang,route,flush=True)
     page.close()
   browser.close()
  a.receipt.write_text(json.dumps({'scope':'packaged browser, source-only no runtime approval','rows':rows},indent=2))
 finally:server.shutdown()
if __name__=='__main__':main()
