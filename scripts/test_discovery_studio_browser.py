"""New default Studio actual packaged runtime; original legacy fallback is tested separately."""
import argparse,json,os
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from test_astro_migration_browser import serve

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--candidate',type=Path,required=True);parser.add_argument('--receipt',type=Path,required=True);a=parser.parse_args()
 manifest=json.loads((a.candidate/'data/public_examples.json').read_text())['items'];side=json.loads((a.candidate/'data/discovery_studio_evidence.json').read_text())
 assert len({x['id'] for x in manifest})==len(manifest)==len(side['items']) and side['scope']=='PUBLIC_REFERENCE_ONLY'
 assert {x['id'] for x in manifest}=={x['id'] for x in side['items']}
 server,base=serve(a.candidate);rows=[];axe=os.getenv('ATLAS_AXE_PATH')
 try:
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=os.getenv('ATLAS_CHROMIUM'),args=['--no-sandbox'])
   for width in (320,360,390,768,1280):
    for lang in ('fa','en'):
     p=browser.new_page(viewport={'width':width,'height':900},reduced_motion='reduce')
     requests=[];errors=[];p.on('request',lambda r:requests.append(r.url));p.on('pageerror',lambda e: errors.append(str(e)))
     p.goto(base+'?lang='+lang);expect(p.locator('#atlas-studio-shell')).to_be_visible()
     expect(p.locator('#atlas-studio-shell astro-island')).not_to_have_attribute('ssr','')
     expect(p.locator('#atlas-studio-shell .tool-card')).to_have_count(6)
     expect(p.locator('#atlas-legacy-shell')).to_be_hidden()
     assert p.locator('html').get_attribute('dir')==('rtl' if lang=='fa' else 'ltr')
     assert not any('/data/public_examples.json' in x or '/data/discovery_studio_evidence.json' in x or '/ecosystem/graph/relations.json' in x for x in requests),requests
     assert p.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
     assert 'AtlasVazirmatn' in p.locator('#atlas-studio-shell h1').evaluate('(e)=>getComputedStyle(e).fontFamily')
     assert p.locator('#atlas-studio-shell h1').evaluate('(e)=>e.getBoundingClientRect().height')>0
     assert p.locator('#atlas-studio-shell .brand strong').evaluate('(e)=>getComputedStyle(e).color')=='rgb(24, 62, 49)'
     assert p.locator('#atlas-studio-shell a[href^="?view=legacy"]').get_attribute('href')=='?view=legacy&lang='+lang
     if axe:
      p.add_script_tag(path=axe);violations=p.evaluate("async()=> (await axe.run(document.querySelector('#atlas-studio-shell'),{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})).violations.filter(v=>v.impact==='critical'||v.impact==='serious').map(v=>({id:v.id,targets:v.nodes.map(n=>n.target)}))")
      assert not violations,(width,lang,violations)
     journey=p.locator('.atlas-journey');expect(journey).to_be_visible();journey.scroll_into_view_if_needed()
     expect(journey.locator('.journey-inline-figure')).to_be_visible();assert journey.locator('.semantic-card').count()==0;assert not journey.locator('.journey-replay-drawer').evaluate('e=>e.open')
     assert journey.locator('button').count()==2;assert journey.locator('.journey-inline-trace').evaluate('e=>getComputedStyle(e).animationName')=='none'
     compact_height=journey.bounding_box()['height'];assert compact_height<=340 if width<=680 else compact_height<=320,(width,lang,compact_height)
     toggle=journey.locator('.ambient-motion-toggle');assert toggle.evaluate('e=>e.getBoundingClientRect().width>=44&&e.getBoundingClientRect().height>=44');assert toggle.is_disabled()
     journey.locator('.journey-replay-drawer>summary').focus();p.keyboard.press('Enter')
     motion=journey.locator('.semantic-card');expect(motion).to_be_visible(timeout=30000)
     motion.locator('[data-control=next]').click();expect(motion).to_have_attribute('data-stage','1')
     motion.locator('[data-control=next]').click();expect(motion).to_have_attribute('data-stage','2')
     expect(motion.locator('.semantic-frame')).to_contain_text('qdrant')
     expect(motion.locator('.semantic-frame')).to_contain_text('LangChain')
     assert any('github.com/qdrant/qdrant' in link for link in motion.locator('.semantic-actions a').evaluate_all('(xs)=>xs.map(x=>x.href)'))
     motion.locator('[data-control=next]').click();expect(motion).to_have_attribute('data-stage','3')
     expect(motion.locator('.semantic-actions button')).to_be_visible()
     motion.locator('[data-control=next]').click();expect(motion).to_have_attribute('data-stage','4')
     expect(motion.locator('[data-control=next]')).to_be_disabled()
     motion.locator('[data-control=prev]').click();expect(motion).to_have_attribute('data-stage','3')
     motion.locator('.semantic-details summary').click();motion.locator('[data-control=reset]').click();expect(motion).to_have_attribute('data-stage','0');motion.locator('.semantic-details summary').click()
     motion.locator('[data-control=play]').click();expect(motion).to_have_attribute('data-stage','4')
     motion.locator('.semantic-details summary').click();motion.locator('[data-control=reset]').click();motion.locator('.semantic-details summary').click()
     journey.locator('.journey-replay-drawer>summary').click();journey.locator('.journey-inline-copy .primary-button').click()
     q=p.locator('#intent-query');expect(q).to_have_value('RAG');q.fill('تشخیص گفتار فارسی' if lang=='fa' else 'Persian ASR')
     expect(p.locator('#atlas-studio-shell .tool-card').first).to_be_visible(timeout=30000)
     expect(p.locator('#atlas-studio-shell .notice')).to_be_visible()
     assert sum('/data/public_examples.json' in x for x in requests)==1,requests
     assert sum('/data/discovery_studio_evidence.json' in x for x in requests)==1,requests
     q.fill('Whisper');expect(p.locator('#atlas-studio-shell .tool-card').first).to_be_visible()
     p.locator('#atlas-studio-shell .tool-card .icon-select').first.focus();p.keyboard.press('Enter')
     p.locator('#atlas-studio-shell .tool-card .icon-select').nth(1).click()
     p.locator('#atlas-studio-shell .studio-nav button').nth(1).click()
     expect(p.locator('#atlas-studio-shell .compare-card')).to_have_count(2)
     assert not any('/ecosystem/graph/relations.json' in x for x in requests)
     p.locator('#atlas-studio-shell .studio-nav button').nth(2).click()
     expect(p.locator('#atlas-studio-shell .network')).to_be_visible(timeout=30000)
     assert sum('/ecosystem/graph/relations.json' in x for x in requests)==1
     assert p.locator('#atlas-studio-shell .edge-draw').first.evaluate('(e)=>getComputedStyle(e).animationName')=='none'
     p.locator('#atlas-studio-shell .studio-nav button').nth(3).click()
     assert p.locator('#atlas-studio-shell .stage-flow code').all_text_contents()==['REFERENCE_SELECTED','NOT_RUN','NOT_RUN','HOLD']
     assert p.locator('#atlas-studio-shell .build-config select option').count()==14
     assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
     assert not errors,errors
     p.goto(base+'?view=legacy&lang='+lang);expect(p.locator('#home-guide')).to_be_visible();expect(p.locator('#atlas-studio-shell')).to_be_hidden()
     p.goto(base+'?q=whisper#catalogue');expect(p.locator('#cards article').first).to_be_visible();expect(p.locator('#atlas-studio-shell')).to_be_hidden()
     rows.append({'width':width,'lang':lang,'lazy_initial':'PASS','search':'PASS','compare':'PASS','graph':'PASS','bootstrap':'PASS','legacy':'PASS','compactInlineHeight':compact_height,'reducedMotionStatic':'PASS','intentionalReplay':'PASS','errors':errors});print('PASS',width,lang,flush=True);p.close()
   p=browser.new_page(viewport={'width':1280,'height':900},reduced_motion='no-preference')
   p.goto(base)
   journey=p.locator('.atlas-journey');journey.scroll_into_view_if_needed();expect(journey).to_have_attribute('data-ambient-playing','true')
   trace=journey.locator('.journey-inline-trace');a1=trace.evaluate('e=>getComputedStyle(e).strokeDashoffset');p.wait_for_timeout(450);a2=trace.evaluate('e=>getComputedStyle(e).strokeDashoffset');assert a1!=a2,(a1,a2)
   toggle=journey.locator('.ambient-motion-toggle');toggle.focus();p.keyboard.press('Enter');expect(journey).to_have_attribute('data-ambient-playing','false');assert toggle.get_attribute('aria-pressed')=='true';p.wait_for_timeout(100);frozen=trace.evaluate('e=>getComputedStyle(e).strokeDashoffset');p.wait_for_timeout(450);assert trace.evaluate('e=>getComputedStyle(e).strokeDashoffset')==frozen
   p.reload();journey=p.locator('.atlas-journey');journey.scroll_into_view_if_needed();toggle=journey.locator('.ambient-motion-toggle');expect(toggle).to_have_attribute('aria-pressed','true');expect(journey).to_have_attribute('data-ambient-playing','false');toggle.click();expect(journey).to_have_attribute('data-ambient-playing','true')
   p.set_viewport_size({'width':390,'height':420});p.evaluate("window.scrollTo({top:0,behavior:'instant'})");p.wait_for_function("()=>{let b=document.querySelector('.atlas-journey').getBoundingClientRect();return b.bottom<=0||b.top>=innerHeight}");expect(journey).to_have_attribute('data-ambient-playing','false');p.set_viewport_size({'width':1280,'height':900});journey.scroll_into_view_if_needed();expect(journey).to_have_attribute('data-ambient-playing','true');p.emulate_media(reduced_motion='reduce');expect(journey).to_have_attribute('data-ambient-playing','false');assert journey.locator('.journey-inline-trace').evaluate('e=>getComputedStyle(e).animationName')=='none';p.emulate_media(reduced_motion='no-preference');expect(journey).to_have_attribute('data-ambient-playing','true')
   journey.locator('.journey-replay-drawer>summary').click();expect(journey).to_have_attribute('data-ambient-playing','false');motion=journey.locator('.semantic-card');expect(motion).to_be_visible(timeout=30000)
   scene=motion.evaluate("""async card=>{const wait=ms=>new Promise(r=>setTimeout(r,ms));const b=card.querySelector('[data-control=play]'),s=card.querySelector('.semantic-frame svg');let initial=s.innerHTML,t0=performance.now(),move=false,elapsed=0;b.click();do{await wait(50);elapsed=performance.now()-t0;move=s.innerHTML!==initial}while(!move&&elapsed<2000);b.click();await wait(120);let paused=s.innerHTML;await wait(500);return {move,elapsed,stable:paused===s.innerHTML}}""")
   assert scene['move'] and scene['elapsed']<=2000 and scene['stable'],scene
   p.locator('#atlas-studio-shell .studio-nav button').nth(2).click();expect(p.locator('.network')).to_be_visible()
   p.locator('#atlas-studio-shell .graph-controls button').first.click()
   samples=p.locator('.edge-draw').first.evaluate('''async e=>{const out=[];for(let k=0;k<5;k++){out.push(getComputedStyle(e).strokeDashoffset);await new Promise(r=>setTimeout(r,450))}return out}''')
   assert len(set(samples))>=3,samples
   p.locator('.graph-controls button').nth(1).click();relation=p.locator('.graph-scene .semantic-card');expect(relation).to_be_visible(timeout=30000);expect(p.locator('.network')).to_have_count(0)
   relation.locator('[data-control=next]').click();expect(relation).to_have_attribute('data-stage','1')
   relation.locator('[data-control=next]').click();expect(relation).to_have_attribute('data-stage','2')
   relation.locator('[data-control=next]').click();expect(relation).to_have_attribute('data-stage','3')
   assert '86098128' in relation.locator('.semantic-actions a').get_attribute('href')
   relation.locator('[data-control=prev]').click();expect(relation).to_have_attribute('data-stage','2')
   p.locator('.graph-controls button').nth(1).click();expect(p.locator('.network')).to_be_visible()
   browser.close()
  a.receipt.write_text(json.dumps({'classification':'ACTUAL_PACKAGED_BROWSER_NOT_FIELD_PERFORMANCE','rows':rows,'motion':samples,'semantic_motion':scene,'ambient_inline':{'pause':'PASS','persistReload':'PASS','offscreen':'PASS','manualReplayDisablesAmbient':'PASS'}},indent=2))
 finally:server.shutdown()

if __name__=='__main__':main()
