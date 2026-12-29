"""Hosted browser gate for the four compact bilingual comparison guides."""
import argparse,json,os
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from test_astro_migration_browser import serve
BASE={
 'agent-frameworks':(5,'چارچوب‌های ایجنت','Agent frameworks'),
 'rag-search':(3,'بازیابی دانش و جست‌وجو (RAG)','RAG and search'),
 'mcp':(2,'اکوسیستم MCP','MCP ecosystem'),
 'llm-serving':(4,'سرویس‌دهی و استنتاج مدل زبانی','LLM serving and inference')}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--candidate',type=Path,required=True);ap.add_argument('--receipt',type=Path,required=True);a=ap.parse_args()
 server,base=serve(a.candidate);rows=[];axe=os.getenv('ATLAS_AXE_PATH')
 try:
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=os.getenv('ATLAS_CHROMIUM'),args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
   for width in [320,360,390,768,1280]:
    for lang in ['fa','en']:
     page=browser.new_page(viewport={'width':width,'height':930},reduced_motion='reduce')
     errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
     for slug,(n,fa,en) in BASE.items():
      page.goto(base+f'compare/{slug}.html?lang={lang}',wait_until='domcontentloaded')
      expect(page.locator('html')).to_have_attribute('lang',lang)
      expect(page.locator('html')).to_have_attribute('dir','rtl' if lang=='fa' else 'ltr')
      expect(page.locator('h1')).to_have_text(fa if lang=='fa' else en)
      source=page.locator('.guide-source-card');expect(source).to_have_count(n,timeout=30000)
      expect(page.locator('#items')).to_have_attribute('aria-busy','false')
      expect(page.locator('.guide-criteria')).to_have_count(1)
      criteria=page.locator('.guide-criteria')
      assert criteria.evaluate('x=>x.open')==(width>680)
      # Native keyboard disclosure for both criteria and source description.
      criteria.locator('summary').focus();page.keyboard.press('Enter');assert criteria.evaluate('x=>x.open')!=(width>680)
      assert source.locator('details[open]').count()==0
      desc=source.first.locator('details');desc.locator('summary').focus();page.keyboard.press('Enter');assert desc.evaluate('x=>x.open')
      expect(desc.locator('p')).to_have_attribute('lang','en')
      expect(desc.locator('p')).to_have_attribute('dir','ltr')
      expect(source.first.locator('a.doclink')).to_have_attribute('rel','noopener noreferrer')
      assert all('lang='+lang in x for x in source.locator('h3 a').evaluate_all('a=>a.map(x=>x.href)'))
      assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
      if width<=680:
       expect(page.locator('.atlas-mobile-nav')).to_be_visible()
       assert page.locator('.atlas-mobile-nav a').evaluate_all('xs=>xs.every(e=>{let r=e.getBoundingClientRect();return r.width>=44&&r.height>=44})')
      if axe:
       page.add_script_tag(path=axe)
       violations=page.evaluate("async()=> (await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})).violations.filter(v=>v.impact==='critical'||v.impact==='serious').map(v=>v.id)")
       assert not violations,(width,lang,slug,violations)
      assert not errors,(width,lang,slug,errors)
      rows.append({'width':width,'lang':lang,'route':slug,'cards':n,'noOverflow':True,'keyboard':True,'axe':bool(axe)})
     # Failure/retry on one exact guide URL per width and language, no source changes.
     page.route('**/data/public_examples.json',lambda route:route.fulfill(status=503,body='unavailable'))
     page.goto(base+f'compare/mcp.html?lang={lang}',wait_until='domcontentloaded')
     retry=page.locator('.guide-retry');expect(retry).to_be_visible()
     page.unroute('**/data/public_examples.json');retry.click()
     expect(page.locator('.guide-source-card')).to_have_count(2,timeout=30000)
     page.close()
   browser.close()
  a.receipt.write_text(json.dumps({'scope':'four reference guides in actual package; no catalogue tool runtime claims','rows':rows},indent=2))
 finally:server.shutdown()
if __name__=='__main__':main()
