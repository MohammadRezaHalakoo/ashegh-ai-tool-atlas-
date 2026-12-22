"""Actual WASM/browser-only test using exact local quantized model/artifact, no query egress."""
import functools,hashlib,json,os,shutil,threading,time
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from huggingface_hub import hf_hub_download
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
MODEL="Xenova/multilingual-e5-small";REV="761b726dd34fb83930e26aab4e9ac3899aa1fa78"
ART=Path(os.environ['ATLAS_QUANT_ARTIFACT'])
NPM=Path(os.environ['ATLAS_NPM'])
SITE=Path(os.environ['RUNNER_TEMP'])/'atlas-browser-semantic-site'
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
def main():
 import re
 SITE.mkdir(parents=True,exist_ok=True)
 files=ART/'semantic-index-candidate';index=json.loads((files/'atlas-semantic-index.json').read_text())
 assert index['model']==MODEL and index['revision']==REV and sha(files/'atlas-semantic-vectors.bin')==index['vectors_sha256']
 assert sha(ROOT/'data/public_examples.json')==index['manifest_sha256']
 for name in ['atlas-semantic-index.json','atlas-semantic-vectors.bin']:shutil.copy(files/name,SITE/name)
 shutil.copy(ROOT/'data/public_examples.json',SITE/'public_examples.json')
 for name in ['preview.html','semantic-worker.js']:shutil.copy(ROOT/'research/atlas-semantic-browser'/name,SITE/name)
 core=re.search(r'<script id="atlas-search-core">([\s\S]*?)</script>',(ROOT/'index.html').read_text()).group(1)
 (SITE/'atlas-core.js').write_text(core+'\nexport {AtlasSearch};\n')
 dist=NPM/'node_modules/@huggingface/transformers/dist';assert dist.is_dir(),dist
 shutil.copytree(dist,SITE/'runtime',dirs_exist_ok=True)
 if not (SITE/'runtime/transformers.web.js').exists():
  x=SITE/'runtime/transformers.web.min.js'
  if x.exists():shutil.copy(x,SITE/'runtime/transformers.web.js')
 assert (SITE/'runtime/transformers.web.js').exists(),list(dist.iterdir())
 # Bare npm imports (e.g. onnxruntime-common) are not valid in a browser
 # worker. Use the actual pinned esbuild bundle, and copy runtime WASM modules
 # from the installed onnxruntime-web package. No CDN script execution.
 bundle=Path(os.environ['RUNNER_TEMP'])/'atlas-web-runtime/transformers.web.js'
 assert bundle.is_file(),bundle
 shutil.copy(bundle,SITE/'runtime/transformers.web.js')
 ortdist=NPM/'node_modules/onnxruntime-web/dist'
 if ortdist.exists():
  for x in ortdist.iterdir():
   if x.is_file() and x.name.startswith('ort-wasm') and x.suffix in ('.wasm','.mjs'):
    shutil.copy(x,SITE/'runtime'/x.name)
 dest=SITE/'models'/MODEL
 for filename in ['config.json','tokenizer_config.json','special_tokens_map.json','tokenizer.json','onnx/model_quantized.onnx']:
  p=Path(hf_hub_download(MODEL,filename,revision=REV,local_dir=dest,token=False))
  if filename in index['model_files']:assert sha(p)==index['model_files'][filename]['sha256'],filename
 server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(SITE)))
 threading.Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
 cases=json.loads((ROOT/'tests/search_blind_holdout_v6.json').read_text())['queries'];results=[];egress=[]
 try:
  with sync_playwright() as pw:
   browser=pw.chromium.launch(args=['--no-sandbox'])
   context=browser.new_context(viewport={'width':390,'height':920},service_workers='block');page=context.new_page();diagnostics=[]
   page.on('console',lambda msg:diagnostics.append('console '+msg.type+': '+msg.text[:400]))
   page.on('pageerror',lambda err:diagnostics.append('pageerror: '+str(err)))
   context.on('requestfailed',lambda req:diagnostics.append('requestfailed '+req.url+' '+str(req.failure)))
   context.on('response',lambda res:diagnostics.append('HTTP '+str(res.status)+' '+res.url) if res.status>=400 else None)
   def network(route):
    req=route.request
    if not req.url.startswith(base+'/') or req.method not in ('GET','HEAD'):egress.append({'url':req.url,'method':req.method});route.abort()
    else:route.continue_()
   context.route('**/*',network)
   page.goto(base+'/preview.html')
   expect(page.locator('#status')).to_have_text('Not loaded')
   assert page.locator('#submit').is_disabled()
   t=time.monotonic();page.locator('#init').click()
   try:
    page.wait_for_function("()=>/Ready|failed/i.test(document.getElementById('status').textContent)",timeout=120000)
    expect(page.locator('#status')).to_have_text('Ready',timeout=1000)
   except Exception:
    print('::error::Init diagnostics: '+json.dumps({'status':page.locator('#status').text_content(),'diagnostics':diagnostics[-15:],'egress':egress[-6:]}),flush=True)
    raise
   load_sec=time.monotonic()-t
   for c in cases:
    page.locator('#q').fill(c['q']);t=time.monotonic();page.locator('#submit').click()
    expect(page.locator('#status')).to_contain_text('Complete:',timeout=60000)
    value=json.loads(page.locator('#result-json').text_content())
    results.append({'id':c['id'],'relevant':c['relevant'],'ids':value['ids'],'latency_ms':round((time.monotonic()-t)*1000,1)})
   browser.close()
 finally:server.shutdown()
 pos=[v for v in results if v['relevant']];neg=[v for v in results if not v['relevant']]
 recall=sum(len(set(v['ids'])&set(v['relevant']))/len(v['relevant']) for v in pos)/len(pos)
 abstain=sum(not v['ids'] for v in neg)
 gate='PASS_BROWSER_LAB_ONLY' if recall>=.8 and abstain==len(neg) and not egress else 'FAIL_BROWSER_LAB'
 receipt={'scope':'Known v6 compatibility regression in Chromium WASM worker from local HTTP; no production/remote-model loading or field mobile performance claim.','gate':gate,'mean_anchor_recall_at5':recall,'negative_abstentions':abstain,'negative_count':len(neg),'positive_count':len(pos),'model_init_seconds':round(load_sec,2),'median_query_ms':sorted(x['latency_ms'] for x in results)[len(results)//2],'blocked_network_requests':egress,'results':results}
 Path('semantic-browser-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
 print('::notice::'+json.dumps({k:v for k,v in receipt.items() if k!='results'},separators=(',',':')))
 if gate!='PASS_BROWSER_LAB_ONLY':raise SystemExit(2)
if __name__=='__main__':
 try:main()
 except Exception:
  import traceback
  print('::error::Browser semantic execution failure: '+' | '.join(traceback.format_exc().splitlines()[-12:]),flush=True)
  raise
