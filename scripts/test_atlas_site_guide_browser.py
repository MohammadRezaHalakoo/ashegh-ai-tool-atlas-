"""Exercise the local site guide in the existing staged public Atlas, no external API."""
import argparse,json,os
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright,expect
from test_astro_migration_browser import serve
def main():
 p=argparse.ArgumentParser();p.add_argument('--candidate',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True);a=p.parse_args()
 server,url=serve(a.candidate);results=[]
 try:
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=os.getenv('ATLAS_CHROMIUM'),args=['--no-sandbox'])
   for width,route,lang in [(320,'','fa'),(390,'','en'),(768,'','fa'),(1280,'','en'),(390,'tools/','fa'),(390,'ecosystem/graph/','en')]:
    page=browser.new_page(viewport={'width':width,'height':800});errors=[];requests=[]
    page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url()))
    page.goto(url+route+'?lang='+lang);trigger=page.locator('.atlas-guide-trigger');expect(trigger).to_be_visible(timeout=20000)
    if not route:assert not any('/data/public_examples.json' in x for x in requests),'home catalogue loaded before guide'
    fa=page.locator('html').get_attribute('lang')=='fa';send='ارسال' if fa else 'Send';query=page.locator('#guide-query')
    page.wait_for_timeout(200);before=len(requests)
    trigger.click();dialog=page.get_by_role('dialog');expect(dialog).to_be_visible();expect(query).to_be_focused()
    expect(page.get_by_role('button',name='صوت غیرفعال' if fa else 'Voice unavailable',exact=False)).to_be_disabled()
    panel=dialog.bounding_box();assert panel and panel['x']>=-1 and panel['x']+panel['width']<=width+1 and panel['y']>=-1 and panel['y']+panel['height']<=801,(width,panel)
    expect(page.locator('.atlas-guide-widget [role=status]')).to_have_count(0,timeout=20000)
    query.fill('HyperFrames');page.get_by_role('button',name=send,exact=True).click()
    link=dialog.get_by_role('link',name='منبع: HyperFrames' if fa else 'Source: HyperFrames',exact=False)
    expect(link).to_be_visible();href=link.get_attribute('href');assert href.endswith('/tools/heygen-com--hyperframes.html'),href
    assert page.request.get(urlsplit(url)._replace(path=href,query='',fragment='').geturl()).ok
    query.fill('بیشتر' if fa else 'more');page.get_by_role('button',name=send,exact=True).click();expect(link).to_have_count(2)
    query.fill('impossible-zz987654321');page.get_by_role('button',name=send,exact=True).click();expect(dialog.get_by_text('در منابع همین سایت پاسخ مطمئنی پیدا نکردم.' if fa else 'I could not find a supported answer',exact=False)).to_be_visible()
    page.get_by_role('button',name='پاک‌کردن گفتگو' if fa else 'Clear chat').click();expect(dialog.get_by_role('link')).to_have_count(0)
    if os.getenv('ATLAS_AXE_PATH'):
     page.add_script_tag(path=os.environ['ATLAS_AXE_PATH']);violations=page.evaluate("async()=> (await axe.run('.atlas-guide-widget',{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})).violations.map(v=>v.id)");assert violations==[],violations
    page.keyboard.press('Escape');expect(dialog).to_have_count(0);expect(trigger).to_be_focused()
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    assert all(urlsplit(x).netloc==urlsplit(url).netloc for x in requests[before:] if x.startswith('http')),requests[before:]
    if not route:assert sum('/data/public_examples.json' in x for x in requests[before:])==1,requests
    assert not errors,errors;results.append({'width':width,'route':route or 'home','language': 'fa' if fa else 'en','local_lookup':'PASS','external_requests_after_open':0});page.close()
   browser.close()
 finally:server.shutdown()
 a.receipt.write_text(json.dumps({'status':'PASS','scope':'Public guide, no LLM or speech, same-origin manifest only after open','rows':results},indent=2)+'\n')
if __name__=='__main__':main()
