"""Exact Discovery Studio theme preference and contrast; legacy pages excluded."""
import argparse,json,os
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from test_astro_migration_browser import serve

def main():
 p=argparse.ArgumentParser();p.add_argument('--candidate',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True);p.add_argument('--screens',type=Path);a=p.parse_args();server,base=serve(a.candidate);rows=[];axe=os.getenv('ATLAS_AXE_PATH')
 if a.screens:a.screens.mkdir(parents=True,exist_ok=True)
 try:
  with sync_playwright() as pw:
   b=pw.chromium.launch(executable_path=os.getenv('ATLAS_CHROMIUM'),args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
   for width in (320,390,768,769,1280):
    for lang in ('fa','en'):
     for theme in ('dark','light'):
      page=b.new_page(viewport={'width':width,'height':800},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
      def background():return page.evaluate("getComputedStyle(document.querySelector('.atlas-studio-shell .studio')).backgroundColor")
      def dark():return page.evaluate("document.documentElement.dataset.atlasStudioTheme")
      url=base+'?lang='+lang+'&theme='+theme
      page.route('**/*',lambda r:r.abort() if r.request.resource_type=='script' else r.continue_());page.goto(url,wait_until='load');assert dark()==theme;before=background();assert before==('rgb(16, 36, 30)' if theme=='dark' else 'rgb(246, 247, 241)')
      page.unroute('**/*');page.reload();page.wait_for_function("!document.querySelector('.atlas-studio-shell astro-island[ssr]')");assert before==background();assert dark()==theme
      if lang=='fa':assert chr(92)+'u200c' not in page.locator('.atlas-studio-shell').inner_text()
      if axe:page.add_script_tag(path=axe)
      checks=[]
      for i in range(4):
       if i:page.locator('.studio-nav button').nth(i).click();expect(page.locator('.studio-nav button').nth(i)).to_have_attribute('aria-current','page')
       if i==2:expect(page.locator('.graph-scene')).to_be_visible(timeout=10000)
       assert page.evaluate('document.documentElement.scrollWidth===innerWidth') and dark()==theme
       if axe:
        violations=page.evaluate("async()=> (await axe.run(document.querySelector('.atlas-studio-shell'),{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})).violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>n.target)}))")
        assert not violations,(width,lang,theme,i,violations)
       checks.append(i)
      page.locator('.studio-nav button').nth(0).click()
      if theme=='dark' and width in (390,1280):
       mic=page.locator('.atlas-studio-shell .voice-mic');mic.click();panel=page.locator('.atlas-studio-shell .voice-search-panel');expect(panel).to_be_visible();assert panel.bounding_box()['width']<=width
       if axe:assert not page.evaluate("async()=> (await axe.run(document.querySelector('.atlas-studio-shell'),{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})).violations.map(x=>x.id)")
       page.keyboard.press('Escape');expect(panel).to_have_count(0);expect(mic).to_be_focused()
      page.evaluate("Object.defineProperty(window,'localStorage',{get(){throw Error('unavailable')}})")
      if width<=768:
       d=page.locator('.studio-settings');summary=d.locator('summary');summary.click();button=d.locator('.studio-settings-theme');expect(button).to_be_visible();assert button.bounding_box()['height']>=44;button.click();expect(d).not_to_have_attribute('open','');expect(summary).to_be_focused()
      else:
       button=page.locator('.studio-theme-button');expect(button).to_be_visible();assert button.bounding_box()['height']>=44;button.click()
      other='light' if theme=='dark' else 'dark';assert dark()==other and 'theme='+other in page.url;page.reload();assert dark()==other;expect(page.locator('.studio-settings')).not_to_have_attribute('open','')
      if a.screens and width==390 and lang=='fa' and theme=='light':page.screenshot(path=str(a.screens/'dark-390-fa.png'),full_page=False)
      assert not errors,errors;rows.append({'width':width,'lang':lang,'theme':theme,'views':checks,'axe':bool(axe),'pass':True});page.close();print('PASS',width,lang,theme,flush=True)
   for width in (390,1280):
    page=b.new_page(viewport={'width':width,'height':800});page.goto(base+'?lang=en&theme=light');page.wait_for_function("!document.querySelector('.atlas-studio-shell astro-island[ssr]')")
    if width<=768:page.locator('.studio-settings summary').click();page.locator('.studio-settings-theme').click()
    else:page.locator('.studio-theme-button').click()
    assert page.evaluate("localStorage.getItem('atlas-ui-theme')")=='dark';page.goto(base+'?lang=en');assert page.evaluate('document.documentElement.dataset.atlasStudioTheme')=='dark';page.close()
   b.close()
  a.receipt.write_text(json.dumps({'scope':'Discovery Studio dark/light only; no legacy/guide theme claim; axe supplemental','rows':rows,'persistentPreferenceCases':2},indent=2))
 finally:server.shutdown()
if __name__=='__main__':main()
