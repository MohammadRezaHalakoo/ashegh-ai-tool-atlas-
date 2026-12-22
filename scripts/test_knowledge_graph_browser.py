"""Four-viewport browser gate for the public knowledge graph, including filtered JSON."""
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
    base=f'http://127.0.0.1:{server.server_port}/{ROOT.name}/ecosystem/graph/'
    samples=[]
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=os.getenv('ATLAS_CHROMIUM'),args=['--no-sandbox'])
            for width in (320,390,768,1440):
                page=browser.new_page(viewport={'width':width,'height':900},accept_downloads=True)
                errs=[];page.on('pageerror',lambda error:errs.append(str(error)))
                page.goto(base,wait_until='networkidle')
                expect(page.locator('#graph-status')).to_contain_text('30 documented relationships')
                expect(page.locator('#graph-ledger article')).to_have_count(30)
                page.locator('#graph-node').select_option('github:openai/whisper')
                expect(page.locator('#graph-ledger article')).to_have_count(4)
                page.locator('#graph-kind').select_option('requires')
                expect(page.locator('#graph-ledger article')).to_have_count(2)
                expect(page.locator('#graph-ledger')).to_contain_text('PyTorch')
                expect(page.locator('#graph-ledger')).to_contain_text('FFmpeg')
                expect(page.locator('#graph-ledger').get_by_role('link',name='Pinned upstream source')).to_have_count(2)
                page.reload(wait_until='networkidle')
                expect(page.locator('#graph-kind')).to_have_value('requires')
                expect(page.locator('#graph-node')).to_have_value('github:openai/whisper')
                with page.expect_download() as dl:page.locator('#graph-export').click()
                result=json.loads(Path(dl.value.path()).read_text())
                assert len(result['nodes'])==3 and len(result['edges'])==2
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
                violations=None
                if os.environ.get('ATLAS_AXE_PATH'):
                    page.add_script_tag(path=os.environ['ATLAS_AXE_PATH'])
                    axe=page.evaluate("async()=>await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})")
                    violations=[{'id':v['id'],'targets':[n['target'] for n in v['nodes']]} for v in axe['violations']]
                    assert not violations,violations
                page.locator('#graph-query').fill('not a supported relationship xyz')
                expect(page.locator('#graph-empty')).to_be_visible()
                page.locator('#graph-reset').click()
                expect(page.locator('#graph-ledger article')).to_have_count(30)
                page.locator('#graph-visual-grid button').first.click()
                expect(page.locator('#graph-node')).not_to_have_value('')
                assert not errs,errs
                samples.append({'width':width,'checks':'PASS','axe_violations':violations,'page_errors':errs})
                page.close()
            browser.close()
    finally:server.shutdown()
    Path('phase4-browser-receipt.json').write_text(json.dumps({'samples':samples,'scope':'local static public graph; not WCAG certification'},indent=2)+'\n')
    print('PASS four viewports; filters, nodes, sources, URL, empty and exported JSON')
if __name__=='__main__':main()
