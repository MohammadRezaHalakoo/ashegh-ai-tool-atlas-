"""Public packaged mobile UI evidence: original page state and source records retained."""
import argparse,hashlib,json,os
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from test_astro_migration_browser import serve

def first_paint(browser,base,width,lang):
 p=browser.new_page(viewport={'width':width,'height':930},reduced_motion='reduce')
 errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 def measure():
  return p.evaluate("""()=>{let n=document.querySelector('.studio-nav'),g=document.querySelector('.atlas-guide-trigger');let box=e=>{let b=e.getBoundingClientRect();return {x:b.x,y:b.y,w:b.width,h:b.height,right:b.right,bottom:b.bottom,position:getComputedStyle(e).position}};return {nav:box(n),guide:box(g),buttons:[...n.querySelectorAll('button')].map(box),overflow:document.documentElement.scrollWidth-innerWidth,ready:document.body.classList.contains('atlas-mobile-ready'),dir:document.documentElement.dir,labels:[...n.querySelectorAll('button>.studio-nav-compact')].map(e=>({h:e.clientHeight,scroll:e.scrollHeight,w:e.clientWidth,scrollw:e.scrollWidth}))}}""")
 def block(r):
  if r.request.resource_type in ('script','font'):r.abort()
  else:r.continue_()
 try:
  p.route('**/*',block);p.goto(base+'?lang='+lang,wait_until='load');cold=measure()
  p.unroute('**/*',block);p.reload(wait_until='load');p.wait_for_function("document.body.classList.contains('atlas-mobile-studio')&&!document.querySelector('.atlas-studio-shell astro-island[ssr]')&&!document.querySelector('astro-island[ssr] .atlas-guide-shell')")
  p.evaluate('document.fonts.ready');p.wait_for_timeout(150);live=measure()
  p.route('**/*',block);p.reload(wait_until='load');returning=measure()
  assert not cold['ready'] and not returning['ready'] and live['ready'],(width,lang,cold,live,returning)
  for state in [cold,live,returning]:
   assert state['overflow']==0 and len(state['buttons'])==4 and state['dir']==('rtl' if lang=='fa' else 'ltr'),(width,lang,state)
   assert all(b['w']>=44 and b['h']>=44 for b in state['buttons']),(width,lang,state)
   if width<=680:
    assert state['nav']['position']=='fixed' and abs(state['nav']['bottom']-930)<1,(width,lang,state)
    assert all(x['scroll']<=x['h']+1 and x['scrollw']<=x['w']+1 for x in state['labels']),(width,lang,state);q=state['guide'];assert all(q['right']<=b['x'] or q['x']>=b['right'] or q['bottom']<=b['y'] or q['y']>=b['bottom'] for b in state['buttons']),(width,lang,state)
   else:assert state['nav']['position']=='static',(width,lang,state)
  if width<=680:
   for state in [cold,returning]:
    for key in ['nav','guide']:
     assert all(abs(state[key][dim]-live[key][dim])<1.1 for dim in ('x','y','w','h')),(width,lang,key,state[key],live[key])
    for a,b in zip(state['buttons'],live['buttons']):
     assert all(abs(a[dim]-b[dim])<1.1 for dim in ('x','y','w','h')),(width,lang,a,b)
  assert not errors,(width,lang,errors)
  print('PASS prepaint',width,lang,flush=True)
  return {'width':width,'lang':lang,'cold':cold,'returning':returning,'hydrated':live}
 finally:p.close()

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--candidate',type=Path,required=True);ap.add_argument('--receipt',type=Path,required=True);ap.add_argument('--widths',default='320,360,390,768,1280');ap.add_argument('--screens',type=Path);a=ap.parse_args()
 server,base=serve(a.candidate);rows=[];prepaint=[];classic_geometry=[];css_version=hashlib.sha256((a.candidate/'assets/atlas.css').read_bytes()).hexdigest()[:12];css_pins=[];axe=os.getenv('ATLAS_AXE_PATH')
 try:
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=os.getenv('ATLAS_CHROMIUM'),args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
   for width in map(int,a.widths.split(',')):
    mobile=width<=680
    for lang in ['fa','en']:
     prepaint.append(first_paint(browser,base,width,lang))
     p=browser.new_page(viewport={'width':width,'height':930},reduced_motion='reduce')
     errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
     def go(route):
      p.goto(base+route+'?lang='+lang,wait_until='domcontentloaded');expect(p.locator('body')).to_have_class(__import__('re').compile('atlas-mobile-ready'),timeout=30000)
      pins=p.evaluate("""()=>[...document.querySelectorAll('link[rel="stylesheet"]')].map(e=>new URL(e.href)).filter(u=>u.pathname.endsWith('/assets/atlas.css')).map(u=>({path:u.pathname,query:u.search}))""")
      assert pins and all(x['path']=='/ashegh-ai-tool-atlas-/assets/atlas.css' and x['query']=='?v='+css_version for x in pins),(route,width,lang,pins)
      css_pins.append({'route':route,'width':width,'lang':lang,'links':pins})
     def nav(route,tab):
      go(route);bar=p.locator('.atlas-mobile-nav');expect(bar.locator('a')).to_have_count(4);expect(bar.locator('a[aria-current=page]')).to_have_count(1);expect(bar.locator('a[aria-current=page]')).to_have_attribute('data-mobile-tab',tab)
      if mobile:
       expect(bar).to_be_visible();assert bar.evaluate('e=>getComputedStyle(e).position')=='fixed'
       assert bar.locator('a').evaluate_all('xs=>xs.every(e=>{let r=e.getBoundingClientRect();return r.width>=44&&r.height>=44})')
      else:expect(bar).to_be_hidden()
      # Actual published package: check the visible classic header and main
      # wrapper (where present) without changing the existing route assertions.
      header=p.locator('header.top .nav.wrap');expect(header).to_be_visible()
      gutters=[{'element':'header',**header.evaluate("e=>({start:parseFloat(getComputedStyle(e).paddingInlineStart),end:parseFloat(getComputedStyle(e).paddingInlineEnd)})")}]
      main=p.locator('main.wrap:visible')
      if main.count():
       gutters.append({'element':'main',**main.first.evaluate("e=>({start:parseFloat(getComputedStyle(e).paddingInlineStart),end:parseFloat(getComputedStyle(e).paddingInlineEnd)})")})
      # Tools shell has the owner 768px gutter boundary; its navigation compactness still uses 680px.
      target=12 if width<=(768 if route=='tools/' else 680) else 24
      assert all(x['start']==target and x['end']==target for x in gutters),(route,width,lang,gutters)
      menu=header.locator('.navlinks');more=header.locator('.atlas-mobile-more')
      if mobile:
       expect(menu).to_be_hidden();expect(more).to_have_attribute('aria-expanded','false')
       more.focus();p.keyboard.press('Enter');expect(menu).to_be_visible();expect(more).to_have_attribute('aria-expanded','true')
       assert menu.evaluate("e=>getComputedStyle(e).display==='grid'&&getComputedStyle(e).gridTemplateColumns.trim().split(/\\s+/).length===2"),(route,width,lang)
      else:
       expect(menu).to_be_visible()
      links=menu.locator('a:visible').evaluate_all("xs=>xs.map(e=>{let b=e.getBoundingClientRect();return {w:b.width,h:b.height}})")
      assert links and all(x['w']>=44 and x['h']>=44 for x in links),(route,width,lang,links)
      assert p.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),(width,lang,route,'expanded nav')
      if mobile:
       more.focus();p.keyboard.press('Enter');expect(menu).to_be_hidden();expect(more).to_have_attribute('aria-expanded','false')
      classic_geometry.append({'route':route,'width':width,'lang':lang,'gutters':gutters,'linkRects':links,'expandedMenuColumns':2 if mobile else None,'keyboardToggle':'PASS' if mobile else 'NOT_APPLICABLE'})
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
     j=p.locator('.atlas-journey');j.scroll_into_view_if_needed();j.locator('.journey-replay-drawer>summary').click();motion=j.locator('.semantic-card');expect(motion).to_be_visible(timeout=30000);motion.locator('[data-control=next]').click();expect(motion).to_have_attribute('data-stage','1');audit('')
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
  a.receipt.write_text(json.dumps({'scope':'packaged public UX, not runtime tools','rows':rows,'prepaint':prepaint,'classicGeometry':classic_geometry,'sharedStylesheetVersion':css_version,'sharedStylesheetPins':css_pins},indent=2))
 finally:server.shutdown()
if __name__=='__main__':main()
