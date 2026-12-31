"""Actual reviewed-edge filter geometry in the Astro graph route; original data retained."""
import argparse,json,os
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from test_astro_migration_browser import serve
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--candidate',type=Path,required=True);ap.add_argument('--receipt',type=Path,required=True);a=ap.parse_args()
 server,base=serve(a.candidate);rows=[]
 try:
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=os.getenv('ATLAS_CHROMIUM'),args=['--no-sandbox'])
   for width in [390,768,1280]:
    for lang in ['fa','en']:
     for preference in ['reduce','no-preference']:
      page=browser.new_page(viewport={'width':width,'height':900},reduced_motion=preference,accept_downloads=True);errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
      page.goto(base+'ecosystem/graph/?lang='+lang);expect(page.locator('html')).to_have_attribute('data-atlas-react-graph','ready')
      track=page.locator('.graph-filter-track');fill=track.locator('.graph-filter-fill');ledger=page.locator('#graph-ledger article')
      expect(track).to_have_attribute('aria-hidden','true');expect(track).to_have_attribute('data-reviewed-edges','30')
      assert page.locator('#graph-status').get_attribute('role')=='status'
      assert page.locator('html').get_attribute('dir')==('rtl' if lang=='fa' else 'ltr')
      def geometry():
       return fill.evaluate("e=>({ratio:e.getBoundingClientRect().width/e.parentElement.getBoundingClientRect().width,animations:e.getAnimations().filter(a=>a.playState==='running').length,origin:getComputedStyle(e).transformOrigin,track:e.parentElement.getBoundingClientRect().width})")
      def exact(n):
       expect(track).to_have_attribute('data-visible-edges',str(n));expect(ledger).to_have_count(n)
       page.wait_for_function("(n)=>{let e=document.querySelector('.graph-filter-fill');return Math.abs(e.getBoundingClientRect().width/e.parentElement.getBoundingClientRect().width-n/30)<.003}",arg=n)
       res=geometry();assert res['animations']==0 or preference=='no-preference';return res
      initial=exact(30);track_width=initial['track'];assert abs(initial['ratio']-1)<.003
      node=page.locator('#graph-node');node.focus();node.select_option('github:openai/whisper');expect(track).to_have_attribute('data-visible-edges','4')
      if preference=='no-preference':
       # CSS transition runs only for this actual user-driven change; sample an intermediate width.
       page.wait_for_function("()=>{let e=document.querySelector('.graph-filter-fill');let x=e.getBoundingClientRect().width/e.parentElement.getBoundingClientRect().width;return x>4/30+.01 && x<.99 && e.getAnimations().some(a=>a.playState==='running')}")
       middle=geometry()['ratio'];assert 4/30<middle<1,middle
      else: middle=None;assert geometry()['animations']==0
      four=exact(4);assert abs(four['track']-track_width)<1
      kind=page.locator('#graph-kind');kind.focus();kind.select_option('requires');two=exact(2)
      assert page.locator('#graph-ledger').inner_text().find('PyTorch')>=0
      assert page.locator('#graph-ledger').inner_text().find('FFmpeg')>=0
      with page.expect_download() as dl:page.locator('#graph-export').click()
      export=json.loads(Path(dl.value.path()).read_text());assert len(export['nodes'])==3 and len(export['edges'])==2
      page.locator('#graph-query').fill('not a supported relationship xyz');zero=exact(0);expect(page.locator('#graph-empty')).to_be_visible()
      page.locator('#graph-reset').focus();page.keyboard.press('Enter');restored=exact(30)
      assert abs(restored['track']-track_width)<1
      assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
      assert not errors,errors
      if os.getenv('ATLAS_AXE_PATH'):
       page.add_script_tag(path=os.environ['ATLAS_AXE_PATH']);issues=page.evaluate("async()=> (await axe.run(document.querySelector('.graph-panel'),{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})).violations.map(v=>v.id)");assert not issues,issues
      rows.append({'width':width,'lang':lang,'motion':preference,'observed_ratios':[initial['ratio'],middle,four['ratio'],two['ratio'],zero['ratio'],restored['ratio']],'graph_export_edges':2,'errors':errors});page.close();print('PASS',width,lang,preference,flush=True)
   # Invalid source cannot render any fabricated ratio.
   page=browser.new_page();page.route('**/relations.json',lambda route:route.fulfill(status=200,content_type='application/json',body='{"schema_version":"1.0.0","nodes":[{"id":"github:private/not-public","type":"catalogue-tool","label":"Fake"}],"edges":[]}'));page.goto(base+'ecosystem/graph/');expect(page.locator('#graph-error')).to_be_visible();expect(page.locator('.graph-filter-track')).to_have_count(0);page.close();browser.close()
 finally:server.shutdown()
 a.receipt.write_text(json.dumps({'scope':'packaged public graph exact filtered share; source and export unchanged; scoped axe not WCAG certification','rows':rows,'invalid_source_no_meter':'PASS'},indent=2)+'\n')
if __name__=='__main__':main()
