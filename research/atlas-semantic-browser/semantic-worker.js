/* Research preview worker only. Model and vectors are local HTTP files;
   no remote models, telemetry, APIs or user query egress. */
import {AtlasSearch} from './atlas-core.js';
let model,tokenizer,meta,vec,rows;
async function init(){
 const {AutoTokenizer,AutoModel,env}=await import('./runtime/transformers.web.js');
 env.allowRemoteModels=false;env.allowLocalModels=true;
 env.localModelPath='/models/';env.useBrowserCache=false;
 if(env.backends?.onnx?.wasm){
  env.backends.onnx.wasm.wasmPaths=new URL('./runtime/',import.meta.url).href;
  env.backends.onnx.wasm.numThreads=1;
 }
 const [m,b,r]=await Promise.all([fetch('./atlas-semantic-index.json'),fetch('./atlas-semantic-vectors.bin'),fetch('./public_examples.json')]);
 if(!m.ok||!b.ok||!r.ok)throw Error('Missing local public index');
 meta=await m.json();const bytes=await b.arrayBuffer();rows=(await r.json()).items;
 const digest=async v=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',v))).map(x=>x.toString(16).padStart(2,'0')).join('');
 if(await digest(bytes)!==meta.vectors_sha256||meta.ids.length!==rows.length||meta.ids.some((id,i)=>id!==rows[i].id)||meta.dimension!==384)throw Error('Index mismatch');
 vec=new Float32Array(bytes);if(vec.length!==rows.length*384)throw Error('Invalid vector dimensions');
 tokenizer=await AutoTokenizer.from_pretrained(meta.model,{local_files_only:true,revision:meta.revision});
 model=await AutoModel.from_pretrained(meta.model,{local_files_only:true,revision:meta.revision,dtype:'q8',device:'wasm'});
}
function sigmoid(x){return 1/(1+Math.exp(-Math.max(-30,Math.min(30,x))))}
async function encode(q){
 const tokens=tokenizer('query: '+q,{padding:true,truncation:true,max_length:128});
 const out=await model(tokens);const h=out.last_hidden_state,m=tokens.attention_mask.data;
 if(!h||h.dims.length!==3||h.dims[2]!==384)throw Error('Unexpected hidden dimensions');
 const v=new Float64Array(384);let count=0;
 for(let i=0;i<m.length;i++){if(Number(m[i])===0)continue;count++;for(let j=0;j<384;j++)v[j]+=Number(h.data[i*384+j]);}
 if(!count)throw Error('Empty token mask');
 let norm=0;for(let j=0;j<384;j++){v[j]/=count;norm+=v[j]*v[j]}
 norm=Math.sqrt(norm);if(!norm)throw Error('Zero vector');for(let j=0;j<384;j++)v[j]/=norm;return v
}
async function search(q){
 if(!model||!meta)throw Error('Initialize first');
 const opts={category:'',license:'',archive:'',sort:'relevance'},scope=AtlasSearch.explicitIntent(q);
 if(scope?.blocked)return {ids:[],reason:'unsupported request (source-bound guard)'};
 const v=await encode(q),guard=meta.risk_classifier;
 let risk=guard.bias;for(let j=0;j<384;j++)risk+=(v[j]-guard.mean[j])*guard.feature_scale*guard.weights[j];
 const probability=sigmoid(risk);
 if(probability>=guard.threshold)return {ids:[],reason:'unsupported or unverified intent',risk:probability};
 const docs=[];for(let i=0;i<rows.length;i++){let sim=0;for(let j=0;j<384;j++)sim+=v[j]*vec[i*384+j];docs.push({id:rows[i].id,sim})}
 docs.sort((a,b)=>b.sim-a.sim);const dense=docs.slice(0,20).map(x=>x.id);
 const lex=AtlasSearch.select(rows,q,opts,new Map()).slice(0,20).map(x=>x.id);
 const ranks=new Map();for(const result of [lex,dense])for(const [i,id] of result.entries())ranks.set(id,(ranks.get(id)||0)+1/(60+i+1));
 return {ids:Array.from(ranks.keys()).sort((a,b)=>ranks.get(b)-ranks.get(a)||(a<b?-1:a>b?1:0)).slice(0,5),reason:'source reference candidates only',risk:probability}
}
self.onmessage=async(e)=>{const {id,type,q}=e.data;try{if(type==='init'){await init();self.postMessage({id,ok:true});}else if(type==='search'){const value=await search(q);self.postMessage({id,ok:true,...value});}}catch(err){self.postMessage({id,ok:false,error:String(err)})}};
