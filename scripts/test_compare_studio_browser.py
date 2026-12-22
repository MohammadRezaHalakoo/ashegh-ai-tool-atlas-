"""Owned Atlas compare UI QA: positive, mixed-cohort abstention, navigation, mobile."""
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
    base=f'http://127.0.0.1:{server.server_port}/{ROOT.name}/compare/'
    receipts=[]
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=os.getenv('ATLAS_CHROMIUM'),args=['--no-sandbox'])
            for width in (320,390,768,1440):
                page=browser.new_page(viewport={'width':width,'height':900})
                errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
                page.goto(base,wait_until='networkidle')
                expect(page.locator('#studio-task option')).to_have_count(3)
                page.locator('#studio-task').select_option('asr')
                expect(page.locator('#compare-results')).to_be_visible()
                expect(page.locator('#studio-bench-result')).to_contain_text('143 seconds')
                expect(page.locator('#studio-bench-result')).to_contain_text('63 seconds')
                expect(page.locator('#studio-bench-result')).to_contain_text('4708 VRAM MB')
                expect(page.locator('#compare-table')).to_contain_text('Local inference reference')
                expect(page.locator('#compare-table')).to_contain_text('Pinned source')
                page.locator('#studio-cohort').select_option('cpu-small')
                expect(page.locator('#studio-bench-result')).to_contain_text('418 seconds')
                expect(page.locator('#studio-bench-result')).not_to_contain_text('143 seconds')
                page.locator('#studio-focus').select_option('cost')
                expect(page.locator('#compare-table')).to_contain_text('Price / free tier')
                expect(page.locator('#compare-table')).not_to_contain_text('Hardware')
                shared=page.locator('#compare-share').input_value()
                page.goto(shared,wait_until='networkidle')
                expect(page.locator('#studio-cohort')).to_have_value('cpu-small')
                expect(page.locator('#studio-focus')).to_have_value('cost')
                page.locator('#compare-tool-3').select_option('github:ollama/ollama')
                page.locator('#compare-submit').click()
                expect(page.locator('#studio-bench-result')).to_contain_text('Not reported in this cohort')
                expect(page.locator('#studio-bench-result')).not_to_contain_text('157 seconds')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
                assert not errs,errs
                axe_path=os.environ.get('ATLAS_AXE_PATH')
                violations=None
                if axe_path:
                    page.add_script_tag(path=axe_path)
                    axe=page.evaluate("async()=>await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})")
                    violations=[{'id':v['id'],'targets':[n['target'] for n in v['nodes']]} for v in axe['violations']]
                    assert not violations,violations
                page.locator('#compare-clear').click()
                expect(page.locator('#compare-results')).to_be_hidden()
                receipts.append({'width':width,'checks':'PASS','axe_violations':violations,'page_errors':errs})
                page.close()
            browser.close()
    finally:server.shutdown()
    Path('phase3-browser-receipt.json').write_text(json.dumps({'samples':receipts,'scope':'local static compare routes; not WCAG certification'},indent=2)+'\n')
    print('PASS four viewport, positive, abstention, focus, URL and reset samples')
if __name__=='__main__':main()
