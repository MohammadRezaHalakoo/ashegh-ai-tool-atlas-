"""Exercise the indexable topic guide and internal navigation at four widths."""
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
                page=browser.new_page(viewport={'width':width,'height':900});errors=[];external=[]
                page.on('pageerror',lambda e:errors.append(str(e)))
                page.on('request',lambda r:external.append(r.url) if not r.url.startswith(origin) else None)
                page.goto(origin+'ecosystem/',wait_until='networkidle')
                page.locator('.atlas-classic-disclosure > summary',has_text='All Atlas sections').click()
                page.get_by_role('link',name='AI engineering topic guides | راهنمای موضوعی').click()
                expect(page.get_by_role('heading',name='AI engineering topic guides')).to_be_visible()
                expect(page.locator('article.card')).to_have_count(6)
                assert page.locator('article.card a[href^="../../tools/"]').count()==18
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
                violations=None
                if os.environ.get('ATLAS_AXE_PATH'):
                    page.add_script_tag(path=os.environ['ATLAS_AXE_PATH'])
                    axe=page.evaluate("async()=>await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})")
                    violations=[{'id':v['id'],'targets':[n['target'] for n in v['nodes']]} for v in axe['violations']]
                    assert not violations,violations
                page.locator('#speech details > summary').click()
                page.locator('#speech a[href$="openai--whisper.html"]').click()
                expect(page.get_by_role('heading',name='whisper',exact=True)).to_be_visible()
                assert not errors,errors
                assert not external,external
                samples.append({'width':width,'checks':'PASS','axe_violations':violations,'page_errors':errors,'off_origin_requests':external})
                page.close()
            browser.close()
    finally:server.shutdown()
    Path('phase7-browser-receipt.json').write_text(json.dumps({'samples':samples,'scope':'static topic guide and links; not ranking/indexing results'},indent=2)+'\n')
if __name__=='__main__':main()
