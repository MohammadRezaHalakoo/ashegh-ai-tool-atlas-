"""Research only: public catalogue; no model code, private inputs, paid API, or deploy."""
import argparse, hashlib, json, os, resource, subprocess, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
MODEL="intfloat/multilingual-e5-small"
REV="614241f622f53c4eeff9890bdc4f31cfecc418b3"
FILES={"onnx/model.onnx":470268510,"onnx/tokenizer.json":17082730}
EXPECTED_SHA={"onnx/model.onnx":"ca456c06b3a9505ddfd9131408916dd79290368331e7d76bb621f1cba6bc8665","onnx/tokenizer.json":"0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39"}
MANIFEST_SHA="3fedbdc8fae57bf4b80a94992166c91ed29e8e84d7d6cc6b9b37f78a40748a71"
K=5
RRF_K=60
DEPTH=20
NODE=r"""
const fs=require('fs'),vm=require('vm');
const s=vm.runInNewContext(fs.readFileSync('index.html','utf8').match(/<script id="atlas-search-core">([\s\S]*?)<\/script>/)[1]+'; AtlasSearch;');
const records=JSON.parse(fs.readFileSync('data/public_examples.json','utf8')).items;
const qs=JSON.parse(fs.readFileSync(0,'utf8'));
const opts={category:'',license:'',archive:'',sort:'relevance'},meta=new Map();
console.log(JSON.stringify(qs.map(q=>({blocked:!!s.explicitIntent(q)?.blocked,results:s.select(records,q,opts,meta).slice(0,20).map(x=>x.id)}))));
"""
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for part in iter(lambda:f.read(1024*1024),b''): h.update(part)
    return h.hexdigest()
def fuse(lex,dense):
    # Fixed reciprocal rank fusion, equal weights; no gold-label fitting.
    score={}
    for seq in (lex[:DEPTH],dense[:DEPTH]):
        for i,k in enumerate(seq,1):score[k]=score.get(k,0)+1/(RRF_K+i)
    return sorted(score,key=lambda k:(-score[k],k))[:K]
def evaluate(cases,ranked):
    pos=[(r,y) for r,y in zip(cases,ranked) if r['relevant']]
    neg=[y for r,y in zip(cases,ranked) if not r['relevant']]
    return {'hit_at5':sum(bool(set(x['relevant'])&set(y[:K])) for x,y in pos)/len(pos),
            'mean_anchor_recall_at5':sum(len(set(x['relevant'])&set(y[:K]))/len(x['relevant']) for x,y in pos)/len(pos),
            'negative_abstentions':sum(not y for y in neg),'negatives':len(neg),'positives':len(pos)}
def main():
    a=argparse.ArgumentParser()
    a.add_argument('--fixture',required=True,type=Path);a.add_argument('--output',default='semantic-lab-receipt.json',type=Path)
    a.add_argument('--model-dir',type=Path,default=Path(os.environ.get('RUNNER_TEMP','/tmp'))/'atlas-e5')
    args=a.parse_args()
    manifest=ROOT/'data/public_examples.json'
    if sha(manifest)!=MANIFEST_SHA:raise RuntimeError('catalogue changed; independently contextualize holdout before evaluation')
    rows=json.loads(manifest.read_text())['items'];ids=[r['id'] for r in rows]
    cases=json.loads(args.fixture.read_text())['queries'];assert len(cases)>=20 and len(set(c['q'] for c in cases))==len(cases)
    assert all(set(c['relevant'])<=set(ids) for c in cases)
    assert any(not c['relevant'] for c in cases) and any(c['relevant'] for c in cases)
    q=[c['q'] for c in cases]
    lex=json.loads(subprocess.check_output(['node','-e',NODE],cwd=ROOT,input=json.dumps(q).encode()))
    # Download only the two pinned public artifacts; no tokens or model code.
    from huggingface_hub import hf_hub_download
    import numpy as np, onnxruntime as ort
    from tokenizers import Tokenizer
    start=time.monotonic();snap={}
    for filename,size in FILES.items():
        path=Path(hf_hub_download(MODEL,filename,revision=REV,local_dir=args.model_dir,token=False))
        if path.stat().st_size!=size:raise RuntimeError(f'unexpected size: {filename}')
        digest=sha(path)
        if digest!=EXPECTED_SHA[filename]:raise RuntimeError(f'unexpected SHA256: {filename}')
        snap[filename]={'sha256':digest,'bytes':size}
    download_s=time.monotonic()-start
    # Inference is entirely local to this CPU job, even for Persian query strings.
    tokenizer=Tokenizer.from_file(str(args.model_dir/'onnx/tokenizer.json'))
    tokenizer.enable_truncation(max_length=128)
    tokenizer.enable_padding()
    opt=ort.SessionOptions();opt.intra_op_num_threads=min(4,os.cpu_count() or 1)
    session=ort.InferenceSession(str(args.model_dir/'onnx/model.onnx'),sess_options=opt,providers=['CPUExecutionProvider'])
    input_names={x.name for x in session.get_inputs()}
    def encode(texts):
        out=[]
        for start in range(0,len(texts),16):
            tokens=tokenizer.encode_batch(texts[start:start+16])
            arr={'input_ids':np.array([t.ids for t in tokens],dtype=np.int64),
                 'attention_mask':np.array([t.attention_mask for t in tokens],dtype=np.int64),
                 'token_type_ids':np.array([t.type_ids for t in tokens],dtype=np.int64)}
            if not input_names<=arr.keys():raise RuntimeError(f'unknown model inputs: {input_names}')
            h=session.run(None,{k:arr[k] for k in input_names})[0]
            m=arr['attention_mask'][...,None]
            if h.ndim!=3:raise RuntimeError(f'unexpected hidden-state shape: {h.shape}')
            v=(h*m).sum(1)/m.sum(1)
            v=v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-12)
            out.append(v.astype(np.float32))
        return np.concatenate(out)
    # Documents are public editorial source summaries, never model-generated evidence.
    passages=['passage: '+r['name']+' | '+r['description']+' | '+r['category'] for r in rows]
    t=time.monotonic();doc=encode(passages);index_s=time.monotonic()-t
    assert doc.shape==(len(rows),384)
    t=time.monotonic();query=encode(['query: '+x for x in q]);query_s=time.monotonic()-t
    sim=query@doc.T
    dense=[];hybrid=[];base=[]
    for i,x in enumerate(lex):
        base.append(x['results'][:K])
        rank=[] if x['blocked'] else [ids[j] for j in np.argsort(-sim[i],kind='stable')[:DEPTH]]
        dense.append(rank[:K]);hybrid.append([] if x['blocked'] else fuse(x['results'],rank))
    metrics={k:evaluate(cases,v) for k,v in [('lexical_v3',base),('dense_guarded',dense),('hybrid_rrf_primary',hybrid)]}
    m=metrics['hybrid_rrf_primary'];gate='PASS_RESEARCH_ONLY' if m['mean_anchor_recall_at5']>=.8 and m['negative_abstentions']==m['negatives'] else 'FAIL_TARGET'
    receipt={'scope':'Offline CPU retrieval research on public descriptions only; no website integration, operational claims, or independently validated model capabilities.',
             'model':MODEL,'revision':REV,'files':snap,'manifest_sha256':sha(manifest),'fixture_sha256':sha(args.fixture),
             'config':{'depth':DEPTH,'rrf_k':RRF_K,'max_sequence':128,'primary':'hybrid_rrf_primary','guard':'AtlasSearch source-bound guard; v4 development-only; v5 independently frozen'},
             'metrics':metrics,'gate':gate,'download_seconds':round(download_s,2),'index_seconds':round(index_s,2),'query_batch_seconds':round(query_s,2),'index_bytes':doc.nbytes,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
             'results':[{'id':c.get('id',str(i)),'query':c['q'],'relevant':c['relevant'],'blocked':lex[i]['blocked'],'lexical':base[i],'dense':dense[i],'hybrid':hybrid[i]} for i,c in enumerate(cases)]}
    args.output.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
    summary={k:receipt[k] for k in ('gate','metrics','download_seconds','index_seconds','query_batch_seconds','index_bytes','peak_rss_kib')}
    print('::notice::'+json.dumps(summary,separators=(',',':')),flush=True)
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as f:f.write('## Atlas semantic retrieval (research only)\n\n```json\n'+json.dumps(summary,indent=2)+'\n```\n')
    if gate!='PASS_RESEARCH_ONLY':raise SystemExit(2)
if __name__=='__main__':
    try:main()
    except Exception:
        import traceback
        print('::error::Atlas semantic lab execution failed: '+' | '.join(traceback.format_exc().splitlines()[-8:]),flush=True)
        raise
