"""Public packaged mobile UI evidence: original page state and source records retained."""
import argparse,json,os
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from test_astro_migration_browser import serve

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--candidate',type=Path,required=True);ap.add_argument('--receipt',type=Path,required=True);ap.add_argument('--widths',default='320,360,390,768,1280');ap.add_argument('--screens',type=Path);a=ap.parse_args()
 server,base=serve(a.candidate);rows=[];axe=os.getenv('ATLAS_AXE_PATH')
 try:
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=os.getenv('ATLAS_CHROMIUM'),args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
   for width in map(int,a.widths.split(',')):
    mobile=width<=680
    for lang in ['fa','en']:
     p=browser.new_page(viewport={'width':width,'height':930},reduced_motion='reduce')
     errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
     def go(route):
      p.goto(base+route+'?lang='+lang,wait_until='domcontentloaded');expect(p.locator('body')).to_have_class(__import__('re').compile('atlas-mobile-ready'),timeout=30000)
     def nav(route,tab):
      go(route);bar=p.locator('.atlas-mobile-nav');expect(bar.locator('a')).to_have_count(4);expect(bar.locator('a[aria-current=page]')).to_have_count(1);expect(bar.locator('a[aria-current=page]')).to_have_attribute('data-mobile-tab',tab)
      if mobile:
       expect(bar).to_be_visible();assert bar.evaluate('e=>getComputedStyle(e).position')=='fixed'
       assert bar.locator('a').evaluate_all('xs=>xs.every(e=>{let r=e.getBoundingClientRect();return r.width>=44&&r.height>=44})')
      else:expect(bar).to_be_hidden()
     def audit(route):
      assert p.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),(width,lang,route)
      assert not errors,(width,lang,route,errors)
      if axe:
       p.add_script_tag(path=axe);violations=p.evaluate("async()=> (await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})).violations.filter(v=>v.impact==='critical'||v.impact==='serious').map(v=>({id:v.id,targets:v.nodes.map(n=>n.target)}))")
       assert not violations,(width,lang,route,violations)
      if a.screens and width in [390,1280] and lang=='fa':
       p.evaluate('window.scrollTo(0,0)');p.screenshot(path=str(a.screens/f'after-{route.replace("/","-") or "home"}-{width}.png'))
      rows.append({'width':width,'lang':lang,'route':route,'height':p.evaluate('document.documentElement.scrollHeight'),'visibleCards':p.locator('#cards article:visible').count(),'firstCardY':p.locator('#cards article:visible').first.evaluate('e=>Math.round(e.getBoundingClientRect().top+scrollY)') if p.locator('#cards article:visible').count() else None,'errors':errors[:]})
     go('');studio=p.locator('.atlas-studio-shell .studio-nav');expect(studio).to_be_visible();expect(studio.locator('button.current')).to_have_count(1);expect(p.locator('.atlas-mobile-nav')).to_be_hidden()
     if mobile:
      assert studio.evaluate('e=>getComputedStyle(e).position')=='fixed';assert studio.locator('button').evaluate_all('xs=>xs.every(e=>{let q=e.getBoundingClientRect();return q.width>=44&&q.height>=44})')
      assert p.evaluate("()=>{let g=document.querySelector('.atlas-guide-trigger').getBoundingClientRect();return [...document.querySelectorAll('.studio-nav button')].every(e=>{let b=e.getBoundingClientRect();return g.right<=b.left||g.left>=b.right||g.bottom<=b.top||g.top>=b.bottom})}")
     j=p.locator('.atlas-journey');j.scroll_into_view_if_needed();motion=j.locator('.semantic-card');expect(motion).to_be_visible(timeout=30000);motion.locator('[data-control=next]').click();expect(motion).to_have_attribute('data-stage','1');audit('')
     nav('tools/','discover');cards=p.locator('#cards article');expect(cards).to_have_count(24,timeout=30000);expect(p.locator('#cards article:visible')).to_have_count(8 if mobile else 24)
     first=cards.first.locator('h3').inner_text();audit('tools/')
     if mobile:
      sheet=p.locator('.atlas-filter-sheet');expect(sheet.locator(':scope > summary')).to_be_visible();assert not sheet.evaluate('e=>e.open');sheet.locator(':scope > summary').focus();p.keyboard.press('Enter');assert sheet.evaluate('e=>e.open');expect(p.locator('#category')).to_be_visible();p.locator('#category').select_option('Agent Frameworks');expect(p.locator('#count')).to_contain_text('matching' if lang=='en' else 'منطبق');assert 'category=Agent+Frameworks' in p.url or 'category=Agent%20Frameworks' in p.url;
      if width==390:
       p.set_viewport_size({'width':1280,'height':930});expect(p.locator('.atlas-filter-sheet')).to_have_count(0);expect(p.locator('#category')).to_have_value('Agent Frameworks');assert p.locator('#filters').evaluate("e=>Array.from(e.children).map(x=>x.id||x.querySelector('input,select')?.id).join(',')==='search,category,sort,reset,advanced-filters'");p.set_viewport_size({'width':390,'height':930});expect(p.locator('.atlas-filter-sheet')).to_have_count(1);expect(p.locator('#category')).to_have_value('Agent Frameworks')
      p.locator('#reset').click();expect(p.locator('#category')).to_have_value('');assert not sheet.evaluate('e=>e.open')
     if mobile:
      more=p.locator('#cards + .atlas-compact-more button');expect(more).to_be_visible();more.click();expect(p.locator('#cards article:visible')).to_have_count(16);more.click();expect(p.locator('#cards article:visible')).to_have_count(24)
      p.locator('.atlas-mobile-more').click();expect(p.locator('header.top .navlinks')).to_be_visible();p.locator('.atlas-mobile-more').click();expect(p.locator('header.top .navlinks')).to_be_hidden()
     p.locator('#atlas-next').click();expect(cards).to_have_count(24);assert cards.first.locator('h3').inner_text()!=first;expect(p.locator('#cards article:visible')).to_have_count(8 if mobile else 24);assert 'page=2' in p.url
     p.locator('#filters input[name=q]').fill('Whisper');expect(p.locator('#cards article:visible').first).to_be_visible();assert 'q=Whisper' in p.url or 'q=whisper' in p.url;assert 'page=2' not in p.url
     assert p.locator('#cards article:visible').count()<=8 if mobile else p.locator('#cards article:visible').count()<=24
     nav('ecosystem/','graph');groups=p.locator('#map-groups details');expect(groups).to_have_count(24);expect(p.locator('#map-groups details:visible')).to_have_count(6 if mobile else 24);audit('ecosystem/')
     if mobile:
      more=p.locator('#map-groups + .atlas-compact-more button');more.click();expect(p.locator('#map-groups details:visible')).to_have_count(12)
     p.locator('#map-query').fill('Whisper');expect(p.locator('#map-groups [data-map-tool-id]:visible').first).to_be_visible();assert p.locator('#map-groups details[data-compact-hidden]').count()==0
     nav('free-ai-api/','discover');expect(p.locator('#models article').first).to_be_visible(timeout=30000);expect(p.locator('#models article:visible')).to_have_count(8);audit('free-ai-api/')
     if mobile:
      assert p.locator('#providers article:visible').count()==0;p.locator('.atlas-mobile-disclosure').filter(has=p.locator('#providers')).locator(':scope > summary').click();expect(p.locator('#providers article:visible').first).to_be_visible()
     p.locator('#provider-filter').select_option('zai');expect(p.locator('#providers article')).to_have_count(1);expect(p.locator('#providers article:visible')).to_have_count(1)
     p.locator('#modality-filter').select_option('text');expect(p.locator('#providers article')).to_have_count(0);expect(p.locator('#models article:visible').first).to_be_visible()
     for route,tab in [('compare/','compare'),('project-bootstrap/','build'),('tools/openai--whisper.html','discover'),('ecosystem/freshness/','graph')]:
      nav(route,tab);audit(route)
     print('PASS',width,lang,flush=True);p.close()
   browser.close()
  a.receipt.write_text(json.dumps({'scope':'packaged public UX, not runtime tools','rows':rows},indent=2))
 finally:server.shutdown()
if __name__=='__main__':main()
