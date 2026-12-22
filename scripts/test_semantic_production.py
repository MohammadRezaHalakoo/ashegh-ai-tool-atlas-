"""Actual production-route Chromium compatibility test; no query egress."""
import functools,json,os,threading,time
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
REV='761b726dd34fb83930e26aab4e9ac3899aa1fa78'
MODEL_URL=f'https://huggingface.co/Xenova/multilingual-e5-small/resolve/{REV}/'
APPROVED={MODEL_URL+x for x in ('config.json','tokenizer_config.json','special_tokens_map.json','tokenizer.json','onnx/model_quantized.onnx')}
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
def main():
 assert (ROOT/'semantic/runtime/transformers.web.js').exists()
 cases=json.loads((ROOT/'tests/search_blind_holdout_v6.json').read_text())['queries']
 facets={x['id']:x for x in json.loads((ROOT/'data/public_facet_index.json').read_text())['items']}
 server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT)))
 threading.Thread(target=server.serve_forever,daemon=True).start()
 base=f'http://127.0.0.1:{server.server_port}';remote=[];denied=[];results=[];ui=[];diag=[]
 try:
  with sync_playwright() as pw:
   browser=pw.chromium.launch(args=['--no-sandbox'])
   ctx=browser.new_context(viewport={'width':390,'height':920},service_workers='block')
   def allowed_redirect(req):
    cur=req
    while cur.redirected_from:cur=cur.redirected_from
    return cur.url in APPROVED and (urlparse(req.url).hostname or '').endswith(('.hf.co','.huggingface.co','huggingface.co'))
   def net(route):
    req=route.request;u=req.url
    if u.startswith(base+'/') and req.method in ('GET','HEAD'):route.continue_()
    elif req.method in ('GET','HEAD') and (u in APPROVED or allowed_redirect(req)):
     remote.append({'root_asset':u in APPROVED,'method':req.method,'host':urlparse(u).hostname});route.continue_()
    else:denied.append({'host':urlparse(u).hostname,'method':req.method});route.abort()
   ctx.route('**/*',net)
   for width in (320,390,768,1440):
    for lang in ('en','fa'):
     page=ctx.new_page()
     page.set_viewport_size({'width':width,'height':920});page.goto(base+'/semantic/index.html?lang='+lang,wait_until='networkidle')
     expect(page.locator('html')).to_have_attribute('dir','rtl' if lang=='fa' else 'ltr')
     expect(page.locator('#sem-search')).to_be_disabled()
     page.add_script_tag(path=os.environ['ATLAS_AXE_PATH'])
     axe=page.evaluate("async()=>await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})")
     overflow=page.evaluate('document.documentElement.scrollWidth>innerWidth')
     findings=[{'id':v['id'],'targets':[n['target'] for n in v['nodes']][:5]} for v in axe['violations']]
     ui.append({'width':width,'lang':lang,'overflow':overflow,'violations':findings})
     if overflow or findings:print('::error::UX '+json.dumps(ui[-1],ensure_ascii=False),flush=True)
     page.close()
   assert not remote,'model downloaded before opt-in'
   page=ctx.new_page();page.on('console',lambda msg:diag.append(msg.type+': '+msg.text[:300]));page.on('pageerror',lambda err:diag.append(str(err)))
   page.goto(base+'/semantic/index.html',wait_until='networkidle')
   def init():
    t=time.monotonic();page.locator('#sem-init').click()
    try:
     page.wait_for_function("()=>/Local model ready|Local worker could not/.test(document.querySelector('#sem-status').textContent)",timeout=180000)
     expect(page.locator('#sem-status')).to_contain_text('Local model ready',timeout=2000)
    except Exception:
     print('::error::Browser initialization '+json.dumps({'status':page.locator('#sem-status').text_content(),'diagnostics':diag[-12:],'denied':denied[-6:]}),flush=True);raise
    return round(time.monotonic()-t,2)
   cold=init();cold_requests=len(remote);assert cold_requests>0,'actual remote model download not observed'
   def search(case):
    page.locator('#sem-q').fill(case['q']);t=time.monotonic();page.locator('#sem-search').click()
    expect(page.locator('#sem-search')).to_be_enabled(timeout=90000)
    value=page.locator('#sem-results article').evaluate_all('(xs)=>xs.map(x=>x.dataset.id)')
    return {'id':case['id'],'relevant':case['relevant'],'ids':value,'latency_ms':round((time.monotonic()-t)*1000,1)}
   for c in cases:results.append(search(c))
   assert len(remote)==cold_requests,'query caused external network'
   page.locator('#sem-basis').select_option('documented')
   f=search({'id':'filtered','q':'speech recognition and transcription','relevant':[]})
   assert all(facets[i]['documented'] for i in f['ids'])
   page.locator('#sem-basis').select_option('')
   page.locator('#sem-stop').click();expect(page.locator('#sem-q')).to_be_disabled()
   warm=init();assert len(remote)==cold_requests,'warm cache re-downloaded files'
   assert page.locator('#sem-q').is_enabled()
   page.close()
   page=ctx.new_page();page.route('**/public_facet_index.json',lambda route:route.fulfill(status=503,body='Unavailable'))
   page.goto(base+'/semantic/index.html',wait_until='networkidle');init()
   page.locator('#sem-basis').select_option('pinned');page.locator('#sem-q').fill('speech recognition');page.locator('#sem-search').click()
   expect(page.locator('#sem-status')).to_contain_text('Selected evidence filter is unavailable')
   expect(page.locator('#sem-results article')).to_have_count(0)
   page.locator('#sem-stop').click()
   normal_extra=len(remote)-cold_requests
   page.locator('#sem-cache').click()
   expect(page.locator('#sem-status')).to_have_text('Local model cache cleared.')
   page.close()
   # Deterministic failure injection: a real Chromium worker loads the actual
   # verified assets, but its storage writes are rejected like a quota-limited
   # browser. The app must use session-only memory, not skip integrity checks.
   original=(ROOT/'semantic/semantic-worker.js').read_text()
   prefix="Cache.prototype.put=function(){return Promise.reject(new DOMException('Injected storage quota','QuotaExceededError'))};\n"
   ctx.route('**/semantic/semantic-worker.js',lambda route:route.fulfill(status=200,content_type='application/javascript',body=prefix+original))
   page=ctx.new_page();page.goto(base+'/semantic/index.html',wait_until='networkidle')
   before_quota=len(remote);quota=init()
   expect(page.locator('#sem-coverage')).to_contain_text('Storage limit: this model is active for this session only')
   quota_gets=len(remote)-before_quota;assert quota_gets>0
   before_search=len(remote);quota_result=search(cases[0]);assert set(quota_result['ids'])&set(cases[0]['relevant'])
   assert len(remote)==before_search,'quota-mode query caused external network'
   page.locator('#sem-stop').click();expect(page.locator('#sem-q')).to_be_disabled()
   assert not denied,'unexpected network request'
   browser.close()
 finally:server.shutdown()
 pos=[x for x in results if x['relevant']];neg=[x for x in results if not x['relevant']]
 recall=sum(len(set(x['ids'])&set(x['relevant']))/len(x['relevant']) for x in pos)/len(pos)
 abstain=sum(not x['ids'] for x in neg)
 gate='PASS_PRODUCTION_ROUTE_BROWSER_LAB' if recall>=.8 and abstain==len(neg) and not denied and not any(x['overflow'] or x['violations'] for x in ui) else 'FAIL_PRODUCTION_ROUTE'
 receipt={'scope':'Known v6 compatibility regression on actual production route and WASM; Chromium lab only, no field mobile performance or runtime certification.','gate':gate,'mean_anchor_recall_at5':recall,'negative_abstentions':abstain,'negative_count':len(neg),'positive_count':len(pos),'cold_seconds':cold,'warm_seconds':warm,'median_query_ms':sorted(x['latency_ms'] for x in results)[len(results)//2],'model_asset_gets':cold_requests,'external_requests_after_init':normal_extra,'quota_session_seconds':quota,'quota_asset_gets':quota_gets,'quota_result':quota_result,'denied':denied,'ui':ui,'strict_filter':f,'results':results}
 Path('semantic-production-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
 print('::notice::'+json.dumps({k:v for k,v in receipt.items() if k not in ('results','ui')},separators=(',',':')))
 if gate!='PASS_PRODUCTION_ROUTE_BROWSER_LAB':raise SystemExit(2)
if __name__=='__main__':
 try:main()
 except Exception:
  import traceback
  print('::error::Semantic production test: '+' | '.join(traceback.format_exc().splitlines()[-12:]),flush=True)
  raise
