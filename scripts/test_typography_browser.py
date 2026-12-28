"""Actual local Chromium typography load and responsive gate (hosted CI)."""
import functools, json, os, threading
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
def main():
    server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT.parent)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_port}/{ROOT.name}/'
    observations=[]
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=os.getenv('ATLAS_CHROMIUM'),args=['--no-sandbox'])
            for width in (320,360,390,768,1280):
                for route in ('','tools/index.html'):
                    for lang in ('en','fa'):
                        page=browser.new_page(viewport={'width':width,'height':900})
                        font_responses=[]
                        page.on('response',lambda r: font_responses.append({'status':r.status,'url':r.url}) if 'Vazirmatn-Variable.woff2' in r.url else None)
                        page.goto(base+route+'?lang='+lang,wait_until='domcontentloaded')
                        expect(page.locator('html')).to_have_attribute('dir','rtl' if lang=='fa' else 'ltr')
                        if route: expect(page.locator('#cards article').first).to_be_visible()
                        result=page.evaluate("""async () => {
                          const loaded = await document.fonts.load('400 16px AtlasVazirmatn','سلام Atlas');
                          await document.fonts.ready;
                          return {font:getComputedStyle(document.body).fontFamily,
                            faceLoaded:loaded.length>0&&loaded.every(f=>f.status==='loaded'),
                            bodySize:parseFloat(getComputedStyle(document.body).fontSize),
                            heading:getComputedStyle(document.querySelector('h1')).fontFamily,
                            minLabel:Math.min(...[...document.querySelectorAll('.eyebrow,.pill,.meta')].filter(e=>e.getClientRects().length).map(e=>parseFloat(getComputedStyle(e).fontSize))),
                            overflow:document.documentElement.scrollWidth>innerWidth};
                        }""")
                        assert result['faceLoaded'] and 'AtlasVazirmatn' in result['font'], (route,lang,width,result)
                        assert any(r['status']==200 and r['url'].startswith(base) for r in font_responses), font_responses
                        assert result['bodySize']>=16 and result['minLabel']>=13 and not result['overflow'], (route,lang,width,result)
                        if lang=='fa': assert 'AtlasVazirmatn' in result['heading'],result
                        observations.append({'route':route or 'home','lang':lang,'width':width,**result,'font200':True})
                        page.close()
            browser.close()
        (ROOT/'typography-browser-receipt.json').write_text(json.dumps(observations,ensure_ascii=False,indent=2)+'\n')
        print(f'PASS {len(observations)} typography viewport/route/language checks: local WOFF2, loaded face, 16px body, >=13px labels, no horizontal overflow.')
    finally:
        server.shutdown()
if __name__=='__main__':main()
