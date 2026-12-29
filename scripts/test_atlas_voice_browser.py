"""Local-only scope: real Atlas query, privacy, 5-width UI and shared pinned fake mic.
No physical microphone, external request or public deployment. Supply accepted shared assets externally.
"""
import argparse, functools, json, os, threading, time
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright,expect
PREFIX='/ashegh-ai-tool-atlas-/'

def main():
 p=argparse.ArgumentParser();p.add_argument('--stage',type=Path,required=True);p.add_argument('--voice-assets',type=Path);p.add_argument('--audio-fixture',type=Path);p.add_argument('--receipt',type=Path,required=True);p.add_argument('--ui-only',action='store_true');p.add_argument('--actual-only',action='store_true');p.add_argument('--widths',default='320,360,390,768,1280');p.add_argument('--only-route',choices=['home','tools']);args=p.parse_args();
 if not args.ui_only and (not args.voice_assets or not args.audio_fixture):p.error('Actual recognition requires approved voice assets and a microphone fixture')
 stage=args.stage.resolve();assets=args.voice_assets.resolve() if args.voice_assets else stage/'no-voice-assets';paths=[]
 class Server(SimpleHTTPRequestHandler):
  def log_message(self,*a):pass
  def translate_path(self,path):
   path=urlparse(path).path
   if path.startswith('/voice/tinyasr/72d3693c/'):
    name=path.rsplit('/',1)[-1];return str(assets/name) if name in {'runtime.js','tinyasr.wasm','silero_vad.onnx.gz','en-fa.tzf.gz.part0','en-fa.tzf.gz.part1','en-fa.tzf.gz.part2'} else str(stage/'does-not-exist')
   if not path.startswith(PREFIX):return str(stage/'does-not-exist')
   dest=(stage/path[len(PREFIX):]).resolve();return str(dest) if dest.is_relative_to(stage) else str(stage/'does-not-exist')
  def do_GET(self):
   paths.append(self.path)
   try:super().do_GET()
   except (BrokenPipeError,ConnectionResetError):pass
 server=ThreadingHTTPServer(('127.0.0.1',0),Server);threading.Thread(target=server.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{server.server_port}';base=origin+PREFIX;observations=[];actual=[]
 def setup(browser,width,deny=False):
  ctx=browser.new_context(viewport={'width':width,'height':920},reduced_motion='reduce');network=[];external=[]
  def route(r):
   if r.request.url.startswith(origin+'/'):network.append((r.request.method,r.request.url));r.continue_()
   else:external.append(r.request.url);r.abort()
  ctx.route('**/*',route)
  if deny:ctx.add_init_script("window.__promptCalls=0;navigator.mediaDevices.getUserMedia=async()=>{window.__promptCalls++;throw new DOMException('Denied fixture','NotAllowedError')}")
  else:ctx.add_init_script("window.__streams=[];window.__asrWorkers=0;window.__asrTerminated=0;const Native=window.Worker;window.Worker=class extends Native{constructor(url,opt){super(url,opt);this.__atlasVoice=String(url).includes('voice.worker');if(this.__atlasVoice)window.__asrWorkers++}terminate(){if(this.__atlasVoice)window.__asrTerminated++;return super.terminate()}};const m=navigator.mediaDevices;if(m){const fn=m.getUserMedia.bind(m);m.getUserMedia=async a=>{const s=await fn(a);window.__streams.push(s);return s}}")
  return ctx,network,external
 def axe(page):
  page.add_script_tag(path=os.environ['ATLAS_AXE_PATH']);return page.evaluate("async()=> (await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})).violations.map(v=>({id:v.id,targets:v.nodes.map(n=>n.target)}))")
 try:
  with sync_playwright() as pw:
   launch_args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'];
   if not args.ui_only:launch_args+=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--use-file-for-fake-audio-capture='+str(args.audio_fixture.resolve())]
   browser=pw.chromium.launch(executable_path=os.getenv('ATLAS_CHROMIUM'),args=launch_args);
   for width in ([] if args.actual_only else map(int,args.widths.split(','))):
    for route,selector,panel in [('', '#intent-query','#studio-voice-panel'),('tools/','#filters input[name=q]','#catalogue-voice-panel')]:
     if args.only_route and (route or 'home').rstrip('/')!=args.only_route:continue
     for lang in ('fa','en'):
      print('UI START',width,route or 'home',lang,flush=True)
      ctx,network,external=setup(browser,width,True);page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(base+route+'?lang='+lang,wait_until='domcontentloaded');q=page.locator(selector);expect(q).to_be_visible(timeout=20000);mic=q.locator('xpath=ancestor::div[contains(@class,"atlas-voice-row")]').locator('.voice-mic');expect(mic).to_be_visible(timeout=20000);assert mic.bounding_box()['width']>=44 and mic.bounding_box()['height']>=44;expect(page.locator('html')).to_have_attribute('dir','rtl' if lang=='fa' else 'ltr');assert not any('/voice/tinyasr/' in u for _,u in network);mic.focus();mic.press('Enter');dialog=page.locator(panel);expect(dialog).to_be_visible();expect(dialog.locator('select')).to_have_value(lang);assert page.evaluate('window.__promptCalls')==0;assert not any('/voice/tinyasr/' in u for _,u in network);page.keyboard.press('Escape');expect(dialog).to_be_hidden();expect(mic).to_be_focused();mic.press('Enter');expect(dialog).to_be_visible();dialog.locator('.voice-primary').click();expect(dialog.get_by_role('alert')).to_be_visible();assert page.evaluate('window.__promptCalls')==1;assert q.is_editable();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');violations=axe(page);assert not violations,(width,route,lang,violations);page.keyboard.press('Escape');expect(dialog).to_be_hidden();expect(mic).to_be_focused();mic.evaluate('e=>window.__atlasVoiceMic=e');q.fill('whisper');expect(q).to_have_value('whisper');assert mic.evaluate('e=>e===window.__atlasVoiceMic');mic.click();expect(dialog).to_be_visible();dialog.locator('.voice-primary').click();expect(dialog.get_by_role('alert')).to_be_visible();assert page.evaluate('window.__promptCalls')==2;page.keyboard.press('Escape');expect(dialog).to_be_hidden();expect(mic).to_be_focused();assert mic.evaluate('e=>e===window.__atlasVoiceMic');assert not errors,errors;assert all(m=='GET' for m,_ in network);assert not any('/voice/tinyasr/' in u for _,u in network)
      observations.append({'width':width,'route':route or 'home','lang':lang,'target_44px':True,'explicit_permission':True,'denial_text_fallback':True,'keyboard_immediate_escape':True,'keyboard_focus':True,'same_mic_after_query_and_reopen':True,'second_denial_terminal':True,'no_initial_model':True,'no_overflow':True,'axe':violations,'page_errors':errors,'external_blocked':len(external)});ctx.close();print('UI PASS',width,route or 'home',lang,flush=True);args.receipt.write_text(json.dumps({'scope':'Local incremental receipt, no physical mic or deployment','ui':observations,'actual':actual},ensure_ascii=False,indent=2)+'\n')
   if not args.ui_only:
    ctx,network,external=setup(browser,390);page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));
    for route,selector,panel in [('', '#intent-query','#studio-voice-panel'),('tools/','#filters input[name=q]','#catalogue-voice-panel')]:
     print('ACTUAL START',route or 'home',flush=True)
     page.goto(base+route+'?lang=fa',wait_until='domcontentloaded');q=page.locator(selector);mic=q.locator('xpath=ancestor::div[contains(@class,\"atlas-voice-row\")]').locator('.voice-mic');expect(mic).to_be_visible(timeout=20000);initial_url=page.url;mic.evaluate('e=>window.__atlasVoiceMic=e');dialog=page.locator(panel)
     for index,label in enumerate(['first','second','after35seconds']):
      if index==2:page.wait_for_timeout(35000)
      before=len([u for _,u in network if '/voice/tinyasr/' in u]);assert mic.evaluate('e=>e===window.__atlasVoiceMic');mic.click();expect(dialog.locator('select')).to_have_value('fa');dialog.locator('.voice-primary').click();expect(dialog.locator('.voice-recording')).to_be_visible(timeout=20000);page.wait_for_timeout(3000);t=time.monotonic();dialog.locator('.voice-primary').click();expect(dialog).to_be_hidden(timeout=190000);expect(q).to_have_value('پژوهش هوش مصنوعی');expect(q).to_be_focused();assert urlparse(page.url).path==urlparse(initial_url).path;assert page.evaluate('window.__streams.every(s=>s.getTracks().every(t=>t.readyState===\'ended\'))');assert q.is_editable();assert page.evaluate('window.__asrWorkers')==1;assert page.evaluate('window.__asrTerminated')==0
      if index==0:
       if route=='':
        page.locator('button[aria-controls=studio-advanced-filters]').click();page.locator('#studio-advanced-filters select').first.select_option('Speech & Audio')
       else:
        page.locator('.atlas-filter-sheet > summary').click();page.locator('#category').select_option('Speech & Audio')
      q.fill('whisper');expect(q).to_have_value('whisper');expect(page.locator('.tool-card' if route=='' else '#cards article').first).to_be_visible(timeout=20000);assert mic.evaluate('e=>e===window.__atlasVoiceMic');files=[u for _,u in network if '/voice/tinyasr/' in u];expected=6 if route=='' and index==0 else 0;assert len(files)-before==expected,(route,label,files);actual.append({'route':route or 'home','session':label,'transcript':'پژوهش هوش مصنوعی','elapsed_ms':round((time.monotonic()-t)*1000),'same_path':True,'editable':True,'tracks_ended':True,'query_real':True,'filter_real':True,'same_mic_node':True,'workers':1,'terminated_before_reopen':0,'shared_model_fetches':len(files)-before});print('ACTUAL PASS',route or 'home',label,flush=True);args.receipt.write_text(json.dumps({'scope':'Local incremental receipt, no physical mic or deployment','ui':observations,'actual':actual},ensure_ascii=False,indent=2)+'\n')
    assert all(m=='GET' for m,_ in network);assert not errors,errors;ctx.close()
    # Missing same-origin assets must leave existing text search usable.
    ctx,network,external=setup(browser,390);ctx.route('**/voice/tinyasr/**',lambda r:r.fulfill(status=404,body='Missing asset fixture'));page=ctx.new_page();page.goto(base+'tools/?lang=en',wait_until='domcontentloaded');q=page.locator('#filters input[name=q]');mic=q.locator('xpath=ancestor::div[contains(@class,\"atlas-voice-row\")]').locator('.voice-mic');expect(mic).to_be_visible(timeout=20000);mic.click();dialog=page.locator('#catalogue-voice-panel');dialog.locator('.voice-primary').click();expect(dialog.locator('.voice-recording')).to_be_visible(timeout=20000);page.wait_for_timeout(2000);dialog.locator('.voice-primary').click();expect(dialog.get_by_role('alert')).to_be_visible(timeout=30000);page.keyboard.press('Escape');expect(dialog).to_be_hidden();q.fill('whisper');expect(q).to_have_value('whisper');expect(page.locator('#cards article').first).to_be_visible(timeout=20000);actual.append({'route':'tools','missing_assets':'404 fixture','text_fallback':True,'query_real':True});ctx.close()
   browser.close()
 finally:server.shutdown()
 args.receipt.write_text(json.dumps({'scope':'Local candidate, physical mic NOT_RUN; only explicit fake mic uses shared same-origin assets; no deployment','ui':observations,'actual':actual},ensure_ascii=False,indent=2)+'\n');print('PASS',len(observations),'UI observations and',len(actual),'actual Atlas query integrations')
if __name__=='__main__':main()
