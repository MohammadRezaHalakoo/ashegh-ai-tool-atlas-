"""Compare source baseline to Astro-built public package. Lab timings only, not field Core Web Vitals."""
import argparse, functools, json, os, statistics, threading, time
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
PREFIX='/ashegh-ai-tool-atlas-/'
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*_):pass
    def translate_path(self,path):
        u=urlsplit(path)
        if u.path.startswith(PREFIX):path='/'+u.path[len(PREFIX):]
        return super().translate_path(path)
def serve(root):
    server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(root)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    return server,f'http://127.0.0.1:{server.server_port}'+PREFIX
def state(page):
    return {'count':page.locator('#count').inner_text(),'cards':page.locator('#cards article').evaluate_all("(xs)=>xs.map(x=>{const hidden=x.hasAttribute('data-compact-hidden');if(hidden)x.removeAttribute('data-compact-hidden');const value={id:x.dataset.cardId,text:x.innerText,links:[...x.querySelectorAll('a')].map(a=>[a.getAttribute('href'),a.getAttribute('aria-label')])};if(hidden)x.setAttribute('data-compact-hidden','');return value})")}
def exercise(browser, url, width, candidate=False, axe=None):
    page=browser.new_page(viewport={'width':width,'height':920}, device_scale_factor=1)
    errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
    metrics=[]
    page.add_init_script("""window.__lab={lcp:0,cls:0};try{new PerformanceObserver(l=>{for(const e of l.getEntries())window.__lab.lcp=e.startTime}).observe({type:'largest-contentful-paint',buffered:true});new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__lab.cls+=e.value}).observe({type:'layout-shift',buffered:true})}catch(e){}""")
    page.goto(url+('?view=legacy' if candidate else ''));expect(page.locator('#home-guide')).to_be_visible()
    page.wait_for_timeout(250)
    assert not page.locator('#cards article').count()
    if candidate:
        assert page.locator('html').get_attribute('data-atlas-react-catalogue') is None
        assert not page.evaluate("performance.getEntriesByType('resource').some(x=>x.name.includes('ToolCards'))")
    metrics.append(page.evaluate("({route:'home',lcp:window.__lab.lcp,cls:window.__lab.cls,js:performance.getEntriesByType('resource').filter(x=>x.name.endsWith('.js')).reduce((n,x)=>n+x.transferSize,0)})"))
    page.goto(url+'tools/index.html')
    expect(page.locator('#cards article')).to_have_count(24)
    if candidate:expect(page.locator('html')).to_have_attribute('data-atlas-react-catalogue','ready')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
    page.wait_for_timeout(250)
    metrics.append(page.evaluate("({route:'catalogue',lcp:window.__lab.lcp,cls:window.__lab.cls,js:performance.getEntriesByType('resource').filter(x=>x.name.endsWith('.js')).reduce((n,x)=>n+x.transferSize,0)})"))
    states=[state(page)]
    next_page=page.locator('#atlas-next');next_page.focus();page.keyboard.press('Enter')
    expect(page.locator('#atlas-page-status')).to_contain_text('Page 2');states.append(state(page))
    page.go_back();expect(page.locator('#atlas-page-status')).to_contain_text('Page 1')
    page.locator('#atlas-lang').focus();page.keyboard.press('Enter')
    expect(page.locator('html')).to_have_attribute('dir','rtl');assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    states.append(state(page))
    q=page.locator('#search');q.fill('whisper');expect(page.locator('#count')).to_contain_text('ابزار منطبق');states.append(state(page))
    q.fill('unknown-never-match-x98765');expect(page.locator('#empty')).to_be_visible();states.append(state(page))
    page.locator('#reset-empty').click();expect(q).to_be_focused()
    page.locator('#atlas-lang').click()
    expect(page.locator('html')).to_have_attribute('dir','ltr')
    chip=page.locator('#topics button[data-category="Agent Frameworks"]');chip.focus();page.keyboard.press('Enter');expect(page.locator('#category')).to_have_value('Agent Frameworks');states.append(state(page))
    page.locator('#advanced-filters').evaluate('(x)=>x.open=true')
    page.locator('#basis').select_option('pinned');page.wait_for_timeout(300);states.append(state(page))
    page.locator('#reset').click();assert page.locator('#cards article').count()==24
    link=page.locator('#cards article').first.locator('a[data-focus-action="title"]')
    href=link.get_attribute('href');assert page.request.get(url+'tools/'+href.split('/')[-1]).ok
    axe_count=None
    if axe:
        page.add_script_tag(path=str(axe))
        axe_count=page.evaluate("async()=> (await axe.run()).violations.map(v=>v.id).sort()")
    page.goto(url+'?q=whisper#catalogue');expect(page.locator('#cards article').first).to_be_visible()
    if candidate:expect(page.locator('html')).to_have_attribute('data-atlas-react-catalogue','ready')
    page.wait_for_timeout(250);expect(page.locator('#q')).to_have_value('whisper');states.append(state(page))
    assert not errors,errors
    page.close()
    return states,metrics,axe_count
def graph_exercise(browser,url,width,candidate=False,axe=None):
    page=browser.new_page(viewport={'width':width,'height':920},accept_downloads=True)
    errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto(url+'ecosystem/graph/')
    expect(page.locator('#graph-ledger article')).to_have_count(30)
    if candidate:expect(page.locator('html')).to_have_attribute('data-atlas-react-graph','ready')
    def snap():
        return page.locator('#graph-ledger article').evaluate_all("(xs)=>xs.map(x=>[x.innerText,[...x.querySelectorAll('a')].map(a=>a.getAttribute('href'))])")
    states=[snap()]
    page.locator('#graph-node').select_option('github:openai/whisper')
    expect(page.locator('#graph-ledger article')).to_have_count(4);states.append(snap())
    page.locator('#graph-kind').select_option('requires')
    expect(page.locator('#graph-ledger article')).to_have_count(2);states.append(snap())
    page.reload();expect(page.locator('#graph-node')).to_have_value('github:openai/whisper');expect(page.locator('#graph-kind')).to_have_value('requires')
    expect(page.locator('#graph-ledger article')).to_have_count(2)
    with page.expect_download() as dl:page.locator('#graph-export').click()
    exported=json.loads(Path(dl.value.path()).read_text())
    assert len(exported['nodes'])==3 and len(exported['edges'])==2
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
    axe_count=None
    if axe:
        page.add_script_tag(path=str(axe))
        axe_count=page.evaluate("async()=> (await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})).violations.map(v=>v.id).sort()")
    page.locator('#graph-query').fill('not a supported relationship xyz')
    expect(page.locator('#graph-empty')).to_be_visible();states.append(snap())
    page.locator('#graph-reset').click();expect(page.locator('#graph-ledger article')).to_have_count(30)
    page.locator('#graph-visual-grid button').first.click();expect(page.locator('#graph-node')).not_to_have_value('')
    states.append(snap());assert not errors,errors
    page.route('**/relations.json',lambda route:route.fulfill(status=200,content_type='application/json',body='{"schema_version":"1.0.0","nodes":[{"id":"github:private/not-public","type":"catalogue-tool","label":"Fake"}],"edges":[]}'))
    page.reload();expect(page.locator('#graph-error')).to_be_visible();expect(page.locator('#graph-ledger article')).to_have_count(0)
    page.close()
    return states,exported,axe_count
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--candidate',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True);p.add_argument('--widths',nargs='+',type=int,default=[320,360,390,768,1280]);a=p.parse_args()
    s1,url1=serve(ROOT);s2,url2=serve(a.candidate)
    results=[]
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=os.getenv('ATLAS_CHROMIUM'),args=['--no-sandbox'])
            for width in a.widths:
                axe=Path(os.environ['ATLAS_AXE_PATH']) if os.getenv('ATLAS_AXE_PATH') else None
                baseline,bm,ba=exercise(browser,url1,width,axe=axe)
                candidate,cm,ca=exercise(browser,url2,width,True,axe=axe)
                assert baseline==candidate, f'result parity failed at width {width}'
                assert ba==ca,(width,ba,ca)
                gb,gb_export,gb_axe=graph_exercise(browser,url1,width,axe=axe)
                gc,gc_export,gc_axe=graph_exercise(browser,url2,width,True,axe=axe)
                assert gb==gc, (width,'graph evidence text/link parity')
                assert gb_export==gc_export, (width,'graph data export parity')
                assert gb_axe==gc_axe, (width,'graph axe parity',gb_axe,gc_axe)
                results.append({'width':width,'scenario_states':len(candidate),'graph_states':len(gc),'graph_export_parity':True,'graph_invalid_source_rejected':True,'baseline':bm,'candidate':cm,'axe_baseline':ba,'axe_candidate':ca,'graph_axe':gc_axe})
                print('PASS',width,'result states',len(candidate),'axe',ca,flush=True)
            browser.close()
    finally:s1.shutdown();s2.shutdown()
    summary={side:{route:{metric:statistics.median(m[metric] for z in results for m in z[side] if m['route']==route) for metric in ('lcp','cls','js')} for route in ('home','catalogue')} for side in ('baseline','candidate')}
    a.receipt.write_text(json.dumps({'status':'BROWSER_PARITY_PASS','field_lcp_inp_cls':'NOT_MEASURED','lab_medians':summary,'lab_only':results},indent=2)+'\n')
if __name__=='__main__':main()
