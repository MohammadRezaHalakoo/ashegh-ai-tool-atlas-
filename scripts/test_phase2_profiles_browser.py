"""Read-only sampled Chromium/axe gate for separately releasable public evidence pages."""
import functools,json,os,threading
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
def main():
    manifest=json.loads((ROOT/'data/public_examples.json').read_text())['items']
    pins={x['id'] for x in json.loads((ROOT/'data/public_pinned_evidence.json').read_text())['items']}
    claims={x['id'] for x in json.loads((ROOT/'data/public_documented_claims.json').read_text())['items']}
    ids=['github:openai/whisper',next(x['id'] for x in manifest if x['id'] in pins and x['id'] not in claims),next(x['id'] for x in manifest if x['id'] not in pins|claims)]
    server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT.parent)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_port}/{ROOT.name}/'
    failures=[];observations=[]
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=os.getenv('ATLAS_CHROMIUM'),args=['--no-sandbox'])
            for width in (320,390,768,1440):
                for ident in ids:
                    route='tools/'+ident[7:].replace('/','--').lower()+'.html'
                    page=browser.new_page(viewport={'width':width,'height':920})
                    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                    page.goto(base+route,wait_until='networkidle')
                    for title in ('Pinned source documents','Documented characteristics','Recorded evidence history'):
                        expect(page.get_by_role('heading',name=title,exact=False)).to_be_visible()
                    expect(page.get_by_text('Runtime, security, pricing entitlement and license compliance remain NOT_RUN/UNKNOWN.',exact=True)).to_be_visible()
                    if ident in claims:
                        expect(page.get_by_text('All entries are upstream documentation summaries, not independently tested.',exact=False)).to_be_visible()
                    else:
                        expect(page.get_by_text('No per-field documentation claim review has yet been recorded.',exact=False)).to_be_visible()
                    if ident not in pins:
                        expect(page.get_by_text('No validated pinned public receipt is recorded',exact=False)).to_be_visible()
                    for file in ('public_pinned_evidence.json','public_documented_claims.json','public_facet_index.json'):
                        assert page.request.get(base+'data/'+file).ok
                    excess=page.evaluate('document.documentElement.scrollWidth > innerWidth')
                    page.add_script_tag(path=os.environ['ATLAS_AXE_PATH'])
                    axe=page.evaluate("async()=>await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})")
                    found=[{'id':v['id'],'targets':[n['target'] for n in v['nodes']][:8]} for v in axe['violations']]
                    if excess or found or errors:
                        offenders=page.evaluate("()=>Array.from(document.querySelectorAll('body *')).filter(e=>e.getBoundingClientRect().right>innerWidth+1).slice(0,8).map(e=>({tag:e.tagName,cls:e.className,text:(e.innerText||'').slice(0,100)}))") if excess else []
                        failures.append({'route':route,'width':width,'overflow':excess,'violations':found,'page_errors':errors,'overflow_targets':offenders})
                    observations.append({'route':route,'width':width,'violations':len(found),'overflow':excess})
                    page.close()
            browser.close()
    finally:server.shutdown()
    Path('phase2-browser-receipt.json').write_text(json.dumps({'scope':'12 sampled local profile viewports; not manual WCAG certification','observations':observations,'failures':failures},indent=2)+'\n')
    for f in failures: print('::error::'+json.dumps(f))
    if failures:raise SystemExit(1)
    print('PASS 12 public evidence profile samples; no overflow and no tested axe violations')
if __name__=='__main__':
    try:main()
    except Exception:
        import traceback
        print('::error::Phase 2 browser failure: '+' | '.join(traceback.format_exc().splitlines()[-12:]))
        raise
