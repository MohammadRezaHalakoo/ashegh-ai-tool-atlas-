import {useEffect,useLayoutEffect,useRef,useState} from 'react';
type State='intro'|'permission'|'recording'|'decoding'|'loading'|'transcribing'|'error';
type Session={id:number;stream:MediaStream|null;recorder:MediaRecorder|null;chunks:Blob[];timer:number|null;interval:number|null;deadline:number|null;inference:boolean};
const MAX_RECORD_MS=8000, WARM_IDLE_MS=180000, PERMISSION_MS=20000, STOP_FINALIZE_MS=5000, INFER_MS=180000;
const clearTimers=(s:Session)=>{if(s.timer!==null)window.clearTimeout(s.timer);if(s.interval!==null)window.clearInterval(s.interval);if(s.deadline!==null)window.clearTimeout(s.deadline);s.timer=s.interval=s.deadline=null};
const release=(s:Session)=>{s.stream?.getTracks().forEach(t=>t.stop());s.stream=null};
function disposeRecorder(s:Session){const m=s.recorder;if(m){m.onstop=null;m.ondataavailable=null;m.onerror=null;if(m.state!=='inactive')try{m.stop()}catch{}s.recorder=null}release(s);s.chunks=[];clearTimers(s)}
export default function VoiceSearch({rtl,onTranscript,initialOpen=false,panelId='voice-search-panel'}:{rtl:boolean,onTranscript:(s:string)=>void;initialOpen?:boolean;panelId?:string}){
 const [open,setOpen]=useState(initialOpen),[state,setState]=useState<State>('intro'),[seconds,setSeconds]=useState(0),[progress,setProgress]=useState(''),[error,setError]=useState(''),[language,setLanguage]=useState<'fa'|'en'>(rtl?'fa':'en'),[warm,setWarm]=useState(false);
 const mic=useRef<HTMLButtonElement>(null),dialog=useRef<HTMLDivElement>(null),worker=useRef<Worker|null>(null),ready=useRef(false),idle=useRef<number|null>(null),active=useRef<Session|null>(null),epoch=useRef(0),lastRTL=useRef(rtl),callback=useRef(onTranscript);callback.current=onTranscript;
 const tr=(en:string,fa:string)=>rtl?fa:en;
 const current=(s:Session)=>active.current===s&&s.id===epoch.current;
 const clearIdle=()=>{if(idle.current!==null)window.clearTimeout(idle.current);idle.current=null};
 const killWorker=(update=true)=>{clearIdle();worker.current?.terminate();worker.current=null;ready.current=false;if(update)setWarm(false)};
 const scheduleIdle=()=>{clearIdle();if(!worker.current||!ready.current)return;idle.current=window.setTimeout(()=>{if(!active.current)killWorker()},WARM_IDLE_MS)};
 const abort=(kill=false,update=true)=>{const s=active.current;active.current=null;epoch.current++;clearIdle();if(s)disposeRecorder(s);if(kill||s?.inference||!ready.current)killWorker(update);else scheduleIdle()};
 const cancel=()=>{abort();setOpen(false);setState('intro');setProgress('');setError('');mic.current?.focus()};
 const fail=(s:Session,msg:string,fatal=false)=>{if(!current(s))return;active.current=null;epoch.current++;disposeRecorder(s);if(fatal||s.inference&&!ready.current)killWorker();else scheduleIdle();setState('error');setProgress('');setError(msg)};
 useEffect(()=>{const reset=()=>{abort(true);setOpen(false);setState('intro');setProgress('');setError('')};const hidden=()=>{if(document.visibilityState==='hidden')reset()};document.addEventListener('visibilitychange',hidden);window.addEventListener('pagehide',reset);return()=>{abort(true,false);document.removeEventListener('visibilitychange',hidden);window.removeEventListener('pagehide',reset)}},[]);
 useLayoutEffect(()=>{if(open)dialog.current?.focus()},[open]);useLayoutEffect(()=>{if(!open)return;const panel=dialog.current,a=document.activeElement;if(panel&&(a===document.body||a===mic.current))panel.focus()},[open,state]);
 const decode=async(blob:Blob)=>{const a=new AudioContext();try{const buf=await a.decodeAudioData(await blob.arrayBuffer());const n=Math.min(Math.ceil(buf.duration*16000),16000*8);const offline=new OfflineAudioContext(1,n,16000);const src=offline.createBufferSource();src.buffer=buf;src.connect(offline.destination);src.start();const out=await offline.startRendering();return new Float32Array(out.getChannelData(0))}finally{await a.close()}};
 const infer=async(blob:Blob,s:Session,lang:'fa'|'en')=>{
   try{
    const audio=await decode(blob);if(!current(s)){audio.fill(0);return}
    if(audio.length<1600||!audio.some(x=>Math.abs(x)>0.0001)){audio.fill(0);fail(s,tr('No usable speech was recorded. Try again or type your search.','صدای قابل استفاده‌ای ثبت نشد. دوباره امتحان کنید یا تایپ کنید.'));return}
    const wasWarm=ready.current&&!!worker.current;setState(wasWarm?'transcribing':'loading');setProgress(wasWarm?'':tr('Checking local model files…','بررسی فایل‌های مدل محلی…'));
    const w=worker.current??new Worker(new URL('./voice.worker.ts',import.meta.url),{type:'module'});worker.current=w;s.inference=true;
    const runtimeFailure=()=>fail(s,tr('Local recognition could not start. Use text search or retry in a supported browser.','تشخیص گفتار محلی آغاز نشد. جستجوی متنی همچنان فعال است.'),true);w.onerror=runtimeFailure;w.onmessageerror=runtimeFailure;
    w.onmessage=e=>{if(!current(s))return;const p=e.data;if(p.requestId!==s.id)return;
      if(p.type==='progress'){const name=String(p.file||'').split('/').pop();setProgress((p.cached?tr('Cached','حافظه مرورگر'):tr('Downloading','دریافت'))+': '+name+' '+Math.round(Number(p.progress)||0)+'%')}
      else if(p.type==='initializing'){setState('loading');setProgress(tr('Initializing local speech engine (no audio upload)…','آغاز موتور تشخیص محلی (بدون ارسال صدا)…'))}
      else if(p.type==='transcribing'){ready.current=true;setWarm(true);setState('transcribing');setProgress('')}
      else if(p.type==='complete'){const t=String(p.text||'').trim();s.inference=false;ready.current=true;setWarm(true);
        if(!t){fail(s,tr('No text was recognized. Try again or type.','متنی تشخیص داده نشد. دوباره امتحان کنید یا تایپ کنید.'));return}
        active.current=null;disposeRecorder(s);w.onmessage=null;w.onerror=null;w.onmessageerror=null;setOpen(false);setState('intro');setProgress('');setError('');scheduleIdle();
        callback.current(t);
      }else if(p.type==='error')fail(s,tr('Local model could not load or recognize this recording. Text search is available.','مدل محلی آماده نشد یا صدا را تشخیص نداد. جستجوی متنی فعال است.'),true)
    };
    s.deadline=window.setTimeout(()=>fail(s,tr('Local recognition timed out. Use text search or retry.','تشخیص محلی طول کشید. جستجوی متنی را امتحان کنید.'),true),INFER_MS);
    w.postMessage({audio,language:lang,requestId:s.id},[audio.buffer]);
   }catch{if(current(s))fail(s,tr('The recorded audio could not be decoded.','رمزگشایی صدای ضبط‌شده ممکن نبود.'),s.inference)}
 };
 const stop=(s=active.current)=>{if(!s||!current(s)||s.recorder?.state!=='recording')return;clearTimers(s);setState('decoding');s.deadline=window.setTimeout(()=>fail(s,tr('Recording could not finish. Please retry.','ضبط کامل نشد. دوباره امتحان کنید.')),STOP_FINALIZE_MS);try{s.recorder.stop()}catch{fail(s,tr('Recording could not finish. Please retry.','ضبط کامل نشد. دوباره امتحان کنید.'))}};
 const start=async()=>{
    abort();clearIdle();const s:Session={id:++epoch.current,stream:null,recorder:null,chunks:[],timer:null,interval:null,deadline:null,inference:false};active.current=s;const lang=language;
    setError('');setProgress('');setSeconds(0);setState('permission');
    if(!window.isSecureContext||!navigator.mediaDevices?.getUserMedia||typeof MediaRecorder==='undefined'||typeof Worker==='undefined'){fail(s,tr('Microphone search requires HTTPS or localhost and a supported browser.','جستجوی صوتی به HTTPS یا localhost و مرورگر سازگار نیاز دارد.'));return}
    s.deadline=window.setTimeout(()=>fail(s,tr('Microphone permission timed out. Use text search or retry.','زمان درخواست مجوز میکروفون پایان یافت. دوباره امتحان کنید.')),PERMISSION_MS);
    try{
     const stream=await navigator.mediaDevices.getUserMedia({audio:{channelCount:1,echoCancellation:true,noiseSuppression:true},video:false});
     if(!current(s)){stream.getTracks().forEach(t=>t.stop());return}
     clearTimers(s);s.stream=stream;const m=new MediaRecorder(stream);s.recorder=m;
     m.ondataavailable=e=>{if(current(s)&&e.data.size)s.chunks.push(e.data)};
     m.onerror=()=>fail(s,tr('Microphone recording failed.','ضبط میکروفون ناموفق بود.'));
     m.onstop=()=>{if(!current(s)){release(s);return}const blob=new Blob(s.chunks,{type:m.mimeType});disposeRecorder(s);if(!blob.size){fail(s,tr('No audio was recorded. Please retry.','صدایی ضبط نشد. دوباره امتحان کنید.'));return}setState('decoding');void infer(blob,s,lang)};
     m.start();setState('recording');const t=Date.now();s.interval=window.setInterval(()=>{if(current(s))setSeconds(Math.min(8,Math.floor((Date.now()-t)/1000)))},200);s.timer=window.setTimeout(()=>stop(s),MAX_RECORD_MS);
    }catch(e){if(!current(s))return;const n=e instanceof DOMException?e.name:'';fail(s,n==='NotAllowedError'?tr('Microphone permission denied. You can still type.','اجازه میکروفون داده نشد. می‌توانید تایپ کنید.'):tr('No usable microphone was found.','میکروفون قابل استفاده پیدا نشد.'))}
 };
 const show=()=>{if(lastRTL.current!==rtl){lastRTL.current=rtl;setLanguage(rtl?'fa':'en')}setOpen(true)};
 return <div className="voice-control"><button ref={mic} type="button" className="voice-mic" aria-label={tr('Voice search','جستجوی صوتی')} aria-expanded={open} aria-controls={open?panelId:undefined} onKeyDown={e=>{if(open&&e.key==='Escape'){e.preventDefault();cancel()}}} onClick={()=>open?cancel():show()}><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><rect x="9" y="3" width="6" height="12" rx="3"/><path d="M5 11v1a7 7 0 0 0 14 0v-1M12 19v3m-4 0h8"/></svg></button>{open&&<div ref={dialog} role="dialog" tabIndex={-1} aria-modal="false" aria-labelledby={`${panelId}-title`} id={panelId} className="voice-search-panel" onKeyDown={e=>{if(e.key==='Escape'){e.preventDefault();cancel()}}}><h3 id={`${panelId}-title`}>{tr('Voice search','جستجوی صوتی')}</h3>{state==='intro'&&<><p>{tr('Your voice stays on this device. Telegram TinyASR (FA/EN, ≈33 MB first use including runtime) downloads from this site only after you record; cached assets can be reused offline.','صدا روی دستگاه شما پردازش می‌شود. مدل Telegram TinyASR (فارسی و انگلیسی، حدود ۳۳ مگابایت همراه با موتور اجرا در اولین استفاده) فقط پس از ضبط از همین سایت دریافت می‌شود و در صورت ذخیره مرورگر آفلاین هم قابل استفاده است.')}</p><p role="status">{warm?tr('Local model ready for another recording.','مدل محلی برای ضبط مجدد آماده است.'):tr('First use may require model preparation.','اولین استفاده ممکن است نیاز به آماده‌سازی مدل داشته باشد.')}</p><p>{tr('Record up to 8 seconds. You can edit the recognized text before opening a result.','حداکثر ۸ ثانیه ضبط کنید. متن تشخیص‌داده‌شده قابل اصلاح است.')}</p></>}{(state==='intro'||state==='error')&&<label className="voice-language">{tr('Recognition language','زبان تشخیص گفتار')}<select value={language} onChange={e=>setLanguage(e.target.value as 'fa'|'en')}><option value="fa">فارسی</option><option value="en">English</option></select></label>}{state==='permission'&&<p role="status">{tr('Allow microphone access to continue.','برای ادامه دسترسی میکروفون را تأیید کنید.')}</p>}{state==='recording'&&<p role="status" className="voice-recording"><span aria-hidden="true"/> {tr('Recording','در حال ضبط')} {seconds}/8s</p>}{state==='decoding'&&<p role="status">{tr('Finishing local recording…','تکمیل ضبط محلی…')}</p>}{state==='loading'&&<p role="status">{tr('Preparing local model','در حال آماده‌سازی مدل محلی')} <span dir="auto">{progress}</span></p>}{state==='transcribing'&&<p role="status">{tr('Recognizing locally…','تشخیص گفتار روی دستگاه…')}</p>}{state==='error'&&<p role="alert">{error}</p>}<div className="voice-actions">{(state==='intro'||state==='error')&&<button type="button" className="voice-primary" onClick={start}>{tr('Start recording','شروع ضبط')}</button>}{state==='recording'&&<button type="button" className="voice-primary" onClick={()=>stop()}>{tr('Stop','پایان ضبط')}</button>}<button type="button" className="voice-secondary" onClick={cancel}>{tr('Cancel','انصراف')}</button></div></div>}</div>
}
