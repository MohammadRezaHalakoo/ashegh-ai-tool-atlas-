"""Scoped menu acceptance on packaged Atlas root; no external data or live claims."""
import argparse,json,os
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from test_astro_migration_browser import serve

def main():
 p=argparse.ArgumentParser();p.add_argument('--candidate',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True);a=p.parse_args();server,base=serve(a.candidate);rows=[]
 try:
  with sync_playwright() as pw:
   b=pw.chromium.launch(executable_path=os.getenv('ATLAS_CHROMIUM'),args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
   for width in (320,360,390,767,768,769,1280):
    for lang in ('fa','en'):
     page=b.new_page(viewport={'width':width,'height':740},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
     page.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new Error('storage disabled')}})")
     page.goto(base+'?lang='+lang);page.wait_for_function("!document.querySelector('.atlas-studio-shell astro-island[ssr]')")
     details=page.locator('.studio-settings');summary=details.locator('summary');desktop=page.locator('.masthead .lang-button');expect(details).not_to_have_attribute('open','')
     assert page.evaluate('document.documentElement.scrollWidth===innerWidth')
     if width<=768:
      expect(summary).to_be_visible();expect(desktop).to_be_hidden();expect(summary).to_have_attribute('aria-label','تنظیمات و پیوندها' if lang=='fa' else 'Settings and links');summary.focus();page.keyboard.press('Enter');expect(details).to_have_attribute('open','');panel=details.locator('.studio-settings-panel');expect(panel).to_be_visible();box=summary.bounding_box();pb=panel.bounding_box();assert box['width']>=44 and box['height']>=44 and pb['x']>=-.5 and pb['x']+pb['width']<=width+.5
      links=panel.locator('nav a');expect(links).to_have_count(9)
      for link in links.all():
       assert link.get_attribute('href').endswith('?lang='+lang);assert link.bounding_box()['height']>=44
      page.keyboard.press('Escape');expect(details).not_to_have_attribute('open','');expect(summary).to_be_focused()
      summary.click();page.locator('.mast-inner .brand').click();expect(details).not_to_have_attribute('open','')
      summary.click();panel.locator('.studio-settings-lang').click();other='en' if lang=='fa' else 'fa';expect(details).not_to_have_attribute('open','');expect(summary).to_be_focused();assert page.evaluate('document.documentElement.lang')==other and 'lang='+other in page.url
      summary.click();page.set_viewport_size({'width':1280,'height':740});expect(details).not_to_have_attribute('open','');page.set_viewport_size({'width':width,'height':740});expect(details).not_to_have_attribute('open','')
      page.reload();expect(details).not_to_have_attribute('open','');assert page.evaluate('document.documentElement.lang')==other
     else:
      expect(details).to_be_hidden();expect(desktop).to_be_visible();assert desktop.bounding_box()['height']>=44
     assert not errors,errors;rows.append({'width':width,'lang':lang,'mobile':width<=768,'pass':True});page.close()
   b.close()
  a.receipt.write_text(json.dumps({'scope':'packaged Discovery Studio disclosure only, no theme or runtime tools','rows':rows},indent=2))
 finally:server.shutdown()
if __name__=='__main__':main()
