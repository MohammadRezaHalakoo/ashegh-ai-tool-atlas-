"""Public static UI QA; no inference, credentials or provider requests."""
import functools,json,os,threading
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
def main():
    server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT.parent)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    origin=f'http://127.0.0.1:{server.server_port}/{ROOT.name}/';samples=[]
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=os.getenv('ATLAS_CHROMIUM'),args=['--no-sandbox'])
            for width in (320,390,768,1440):
                page=browser.new_page(viewport={'width':width,'height':900})
                errors=[];off=[]
                page.on('pageerror',lambda e:errors.append(str(e)))
                page.on('request',lambda r:off.append(r.url) if not r.url.startswith(origin) else None)
                page.goto(origin+'free-ai-api/',wait_until='networkidle')
                expect(page.locator('#count')).to_contain_text('46 matching references')
                page.locator('#provider-filter').select_option('zai')
                expect(page.locator('#providers article')).to_have_count(1)
                page.locator('#modality-filter').select_option('text')
                expect(page.locator('#providers article')).to_have_count(0)
                assert page.locator('#models article').count()>0
                page.locator('#reset').click()
                expect(page.locator('#count')).to_contain_text('46 matching references')
                page.locator('#api-model-one').select_option('zai:glm-4.7-flash')
                page.locator('#api-model-two').select_option('zai:glm-4.6v-flash')
                expect(page.locator('#api-scenario-status')).to_contain_text('2 of 2')
                expect(page.locator('#api-scenario-results article')).to_have_count(2)
                expect(page.locator('#api-scenario-results')).to_contain_text('USD 0.0000')
                page.locator('#api-model-two').select_option('alibaba:qwen4-max')
                expect(page.locator('#api-scenario-status')).to_contain_text('1 of 2')
                expect(page.locator('#api-scenario-results')).to_contain_text('Not comparable')
                page.locator('#api-input').fill('-1')
                expect(page.locator('#api-scenario-status')).to_contain_text('Enter whole token counts')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
                violations=None
                if os.environ.get('ATLAS_AXE_PATH'):
                    page.add_script_tag(path=os.environ['ATLAS_AXE_PATH'])
                    axe=page.evaluate("async()=>await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})")
                    violations=[{'id':v['id'],'targets':[n['target'] for n in v['nodes']]} for v in axe['violations']]
                    assert not violations,violations
                assert not errors,errors
                assert not off,off
                samples.append({'width':width,'checks':'PASS','axe_violations':violations,'page_errors':errors,'off_origin_requests':off})
                page.close()
            browser.close()
    finally:server.shutdown()
    Path('phase6-browser-receipt.json').write_text(json.dumps({'samples':samples,'scope':'static public reference UI; no inference or quote validation'},indent=2)+'\n')
if __name__=='__main__':main()
