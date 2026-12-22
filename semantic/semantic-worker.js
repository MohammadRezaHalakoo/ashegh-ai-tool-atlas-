/* Atlas opt-in semantic reference retrieval. The only cross-origin traffic is
   verification of a fixed manifest of public model files, never query text. */
import {AtlasSearch} from './atlas-core.js';
const MODEL='Xenova/multilingual-e5-small', REV='761b726dd34fb83930e26aab4e9ac3899aa1fa78';
const ASSETS={
 'config.json':[658,'cb99455288675345e1a4f411438d5d0adbba5fbd3a67ea4fb03c015433b996c1'],
 'tokenizer_config.json':[443,'a1d6bc8734a6f635dc158508bef000f8e2e5a759c7d92f984b2c86e5ff53425b'],
 'special_tokens_map.json':[167,'d05497f1da52c5e09554c0cd874037a083e1dc1b9cfd48034d1c717f1afc07a7'],
 'tokenizer.json':[17082730,'0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39'],
 'onnx/model_quantized.onnx':[118308185,'f80102d3f2a1229f387d3c81909990d8945513e347b0eab049f7de3c6f98c193']
};
const localBase=new URL('./verified-model-cache/',import.meta.url).href;
const remoteBase='https://huggingface.co/'+MODEL+'/resolve/'+REV+'/';
const cacheName='atlas-semantic-model-'+REV;
let model,tokenizer,meta,vec,rows,indexed,loading=false,cacheMode=null;
const digest=async bytes=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))).map(x=>x.toString(16).padStart(2,'0')).join('');
const localURL=filename=>localBase+MODEL+'/'+filename;
function storageLimit(error){return ['QuotaExceededError','SecurityError','NotSupportedError','InvalidStateError'].includes(error?.name)}
async function verifiedCache(id){
 if(!crypto.subtle)throw Error('Secure browser cryptography is unavailable. Use ordinary search.');
 let cache=null,persistent=false;
 if('caches' in self){
  try{cache=await caches.open(cacheName);persistent=true}catch(e){if(!storageLimit(e))throw e;}
 }
 // Some browsers impose a low storage quota. Verified bytes may instead be
 // held for this one explicitly activated session, then freed after inference
 // initialization; there is never a hash bypass or automatic remote query.
 const session=new Map();
 for(const [name,[size,sha]] of Object.entries(ASSETS)){
  const key=localURL(name);let bytes=null;
  if(cache)try{const response=await cache.match(key);bytes=response&&await response.arrayBuffer();
   if(bytes&&(bytes.byteLength!==size||await digest(bytes)!==sha)){await cache.delete(key);bytes=null;}
  }catch(e){if(!storageLimit(e))throw e;cache=null;persistent=false;bytes=null;}
  const cached=!!bytes;
  if(!bytes){
   const remote=remoteBase+name;
   const res=await fetch(remote,{method:'GET',mode:'cors',credentials:'omit',referrerPolicy:'no-referrer',redirect:'follow',cache:'no-store'});
   if(!res.ok)throw Error('Public model asset unavailable: '+name);
   bytes=await res.arrayBuffer();
   if(bytes.byteLength!==size||await digest(bytes)!==sha)throw Error('Public model asset integrity check failed: '+name);
   if(cache&&persistent)try{
    await cache.put(key,new Response(bytes,{headers:{'Content-Type':name.endsWith('.json')?'application/json':'application/octet-stream','Content-Length':String(size)}}));
   }catch(e){if(!storageLimit(e))throw e;persistent=false;}
   if(!persistent)session.set(name,bytes);
  }
  self.postMessage({id,type:'progress',file:name,cached,bytes:size});
 }
 const adapter={match:async name=>{let key;try{const u=new URL(String(name),self.location.href);key=u.href;}catch(_){return undefined;}
  for(const file of Object.keys(ASSETS))if(key===localURL(file)||key===remoteBase+file){
   if(session.has(file)){const bytes=session.get(file);return new Response(bytes,{headers:{'Content-Type':file.endsWith('.json')?'application/json':'application/octet-stream','Content-Length':String(bytes.byteLength)}});}
   return cache?await cache.match(localURL(file)):undefined;
  }return undefined;},put:async()=>{throw Error('Unexpected model-library cache write');}};
 return {adapter,mode:session.size||!persistent?'session':'persistent',release:()=>session.clear()};
}
async function initialize(id){
 if(model)return {indexedCount:indexed.size,currentCount:rows.length,cacheMode};
 if(loading)throw Error('Model is already loading');
 loading=true;
 try{
  const [m,b,r,c]=await Promise.all([fetch('./atlas-semantic-index.json'),fetch('./atlas-semantic-vectors.bin'),fetch('./source_manifest.json'),fetch('../data/public_examples.json')]);
  if(!m.ok||!b.ok||!r.ok||!c.ok)throw Error('Public index unavailable');
  meta=await m.json();const bytes=await b.arrayBuffer(),original=await r.arrayBuffer();
  if(meta.schema!=='atlas-semantic-index-1'||meta.model!==MODEL||meta.revision!==REV||await digest(bytes)!==meta.vectors_sha256||await digest(original)!==meta.manifest_sha256)throw Error('Public index integrity mismatch');
  const snapshot=JSON.parse(new TextDecoder().decode(original)).items;rows=(await c.json()).items;
  if(!Array.isArray(rows)||!Array.isArray(snapshot)||meta.ids.length!==snapshot.length||meta.ids.some((id,i)=>id!==snapshot[i].id)||meta.dimension!==384)throw Error('Public source index mismatch');
  const g=meta.risk_classifier;if(!g||!Array.isArray(g.mean)||!Array.isArray(g.weights)||g.mean.length!==384||g.weights.length!==384||!g.mean.every(Number.isFinite)||!g.weights.every(Number.isFinite)||!Number.isFinite(g.bias)||!Number.isFinite(g.threshold)||g.threshold<0||g.threshold>1||g.feature_scale!==8.0)throw Error('Invalid public intent guard');
  const current=new Map(rows.map(x=>[x.id,x]));
  indexed=new Map();for(let i=0;i<snapshot.length;i++){const x=snapshot[i],y=current.get(x.id);if(y&&['id','name','description','category','url'].every(k=>x[k]===y[k]))indexed.set(x.id,{row:y,offset:i});}
  if(!indexed.size)throw Error('Indexed sources changed. Ordinary catalogue remains available.');
  vec=new Float32Array(bytes);if(vec.length!==snapshot.length*384)throw Error('Invalid vector dimensions');
  const verified=await verifiedCache(id);cacheMode=verified.mode;
  const {AutoTokenizer,AutoModel,env}=await import('./runtime/transformers.web.js');
  env.allowRemoteModels=false;env.allowLocalModels=true;env.localModelPath=localBase;
  env.useBrowserCache=false;env.useWasmCache=false;env.useCustomCache=true;env.customCache=verified.adapter;
  if(env.backends?.onnx?.wasm){env.backends.onnx.wasm.wasmPaths=new URL('./runtime/',import.meta.url).href;env.backends.onnx.wasm.numThreads=1;}
  tokenizer=await AutoTokenizer.from_pretrained(MODEL,{revision:REV,local_files_only:true});
  model=await AutoModel.from_pretrained(MODEL,{revision:REV,local_files_only:true,dtype:'q8',device:'wasm'});
  verified.release();
  return {indexedCount:indexed.size,currentCount:rows.length,cacheMode};
 }finally{loading=false;}
}
function sigmoid(x){return 1/(1+Math.exp(-Math.max(-30,Math.min(30,x))))}
async function encode(q){
 const tokens=tokenizer('query: '+q,{padding:true,truncation:true,max_length:128});
 const out=await model(tokens),h=out.last_hidden_state,m=tokens.attention_mask.data;
 if(!h||h.dims.length!==3||h.dims[2]!==384)throw Error('Unexpected hidden dimensions');
 const v=new Float64Array(384);let count=0;
 for(let i=0;i<m.length;i++){if(Number(m[i])===0)continue;count++;for(let j=0;j<384;j++)v[j]+=Number(h.data[i*384+j]);}
 if(!count)throw Error('Empty token mask');
 let norm=0;for(let j=0;j<384;j++){v[j]/=count;norm+=v[j]*v[j]}
 norm=Math.sqrt(norm);if(!norm)throw Error('Zero vector');for(let j=0;j<384;j++)v[j]/=norm;return v
}
async function search(q,allowedIds){
 if(!model||!meta)throw Error('Initialize first');
 if(typeof q!=='string'||!q.trim()||q.length>500||!Array.isArray(allowedIds))throw Error('Invalid source search request');
 const scope=AtlasSearch.explicitIntent(q);
 if(scope?.blocked)return {ids:[],risk:true,reason:'unsupported request (source-bound guard)'};
 const allowed=new Set(allowedIds);const accepted=Array.from(indexed).filter(([id])=>allowed.has(id));
 if(!accepted.length)return {ids:[],risk:false,reason:'No indexed sources satisfy the selected filters.'};
 const v=await encode(q),guard=meta.risk_classifier;
 let risk=guard.bias;for(let j=0;j<384;j++)risk+=(v[j]-guard.mean[j])*guard.feature_scale*guard.weights[j];
 const probability=sigmoid(risk);
 if(probability>=guard.threshold)return {ids:[],risk:true,reason:'unsupported or unverified intent'};
 const docs=[];for(const [id,x] of accepted){let sim=0;for(let j=0;j<384;j++)sim+=v[j]*vec[x.offset*384+j];docs.push({id,sim})}
 docs.sort((a,b)=>b.sim-a.sim);const dense=docs.slice(0,20).map(x=>x.id);
 const lex=AtlasSearch.select(accepted.map(([,x])=>x.row),q,{category:'',license:'',archive:'',sort:'relevance'},new Map()).slice(0,20).map(x=>x.id);
 const ranks=new Map();for(const result of [lex,dense])for(const [i,id] of result.entries())ranks.set(id,(ranks.get(id)||0)+1/(60+i+1));
 return {ids:Array.from(ranks.keys()).sort((a,b)=>ranks.get(b)-ranks.get(a)||(a<b?-1:a>b?1:0)).slice(0,5),risk:false,reason:'source reference candidates only'};
}
self.onmessage=async e=>{const {id,type,q,allowedIds}=e.data||{};try{if(type==='init'){const value=await initialize(id);self.postMessage({id,ok:true,...value});}else if(type==='search'){const value=await search(q,allowedIds);self.postMessage({id,ok:true,...value});}}catch(err){self.postMessage({id,ok:false,error:String(err).slice(0,200)})}};
