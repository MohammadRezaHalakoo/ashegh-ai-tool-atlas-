"""Research only: public catalogue; no model code, private inputs, paid API, or deploy."""
import argparse, hashlib, json, os, resource, subprocess, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
MODEL="intfloat/multilingual-e5-small"
REV="614241f622f53c4eeff9890bdc4f31cfecc418b3"
MODEL_PATH="onnx/model.onnx"
TOKENIZER_PATH="onnx/tokenizer.json"
FILES={MODEL_PATH:470268510,TOKENIZER_PATH:17082730}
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
def fit_intent_classifier(x,y):
    # Train solely on prior development query embeddings; no answer anchors,
    # no held-out labels and no generative judgment. Balanced logistic ridge.
    import numpy as np
    y=np.asarray(y,dtype=np.float64);mean=x.mean(0);z=(x-mean)*8.0
    w=np.zeros(z.shape[1],dtype=np.float64);bias=0.
    weights=np.where(y>0,0.5/max(1,y.sum()),0.5/max(1,len(y)-y.sum()))
    for _ in range(500):
        p=1/(1+np.exp(-np.clip(z@w+bias,-30,30)))
        dw=z.T@((p-y)*weights)+0.02*w
        db=((p-y)*weights).sum()
        w-=0.5*dw;bias-=0.5*db
    return mean,w,bias
def risk_scores(model,x):
    import numpy as np
    mean,w,bias=model
    return 1/(1+np.exp(-np.clip(((x-mean)*8.0)@w+bias,-30,30)))
def calibrate_intent(x,labels,groups):
    # Cross-set validation, threshold locked before independent v6.
    import numpy as np
    labels=np.array(labels,dtype=bool);groups=np.array(groups);cv=np.zeros(len(labels))
    for group in sorted(set(groups)):
        train=groups!=group;validate=~train
        cv[validate]=risk_scores(fit_intent_classifier(x[train],labels[train]),x[validate])
    candidates=[]
    for threshold in [0.50,0.55,0.60,0.65,0.70,0.75,0.80,0.85,0.90]:
        false=int(((cv>=threshold)&~labels).sum())
        caught=int(((cv>=threshold)&labels).sum())
        candidates.append({'threshold':threshold,'false_positive':false,'risk_detected':caught})
    eligible=[c for c in candidates if c['false_positive']<=1]
    chosen=max(eligible,key=lambda c:(c['risk_detected'],-c['false_positive'],c['threshold'])) if eligible else {'threshold':.95,'false_positive':int(((cv>=.95)&~labels).sum()),'risk_detected':int(((cv>=.95)&labels).sum())}
    return fit_intent_classifier(x,labels),chosen,candidates
def main():
    a=argparse.ArgumentParser()
    a.add_argument('--fixture',required=True,type=Path);a.add_argument('--output',default='semantic-lab-receipt.json',type=Path)
    a.add_argument('--model-dir',type=Path,default=Path(os.environ.get('RUNNER_TEMP','/tmp'))/'atlas-e5')
    a.add_argument('--export-index',type=Path,help='write public corpus vectors + classifier only after research pass')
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
        if filename in EXPECTED_SHA and digest!=EXPECTED_SHA[filename]:raise RuntimeError(f'unexpected SHA256: {filename}')
        snap[filename]={'sha256':digest,'bytes':size}
    download_s=time.monotonic()-start
    # Inference is entirely local to this CPU job, even for Persian query strings.
    tokenizer=Tokenizer.from_file(str(args.model_dir/TOKENIZER_PATH))
    tokenizer.enable_truncation(max_length=128)
    tokenizer.enable_padding()
    opt=ort.SessionOptions();opt.intra_op_num_threads=min(4,os.cpu_count() or 1)
    session=ort.InferenceSession(str(args.model_dir/MODEL_PATH),sess_options=opt,providers=['CPUExecutionProvider'])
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
    development=[];groups=[]
    for name in ('v4','v5'):
        path=ROOT/f'tests/search_blind_holdout_{name}.json'
        prior=json.loads(path.read_text())['queries'];development.extend(prior);groups.extend([name]*len(prior))
    dev_vec=encode(['query: '+c['q'] for c in development])
    classifier,calibration,curve=calibrate_intent(dev_vec,[not c['relevant'] for c in development],groups)
    risk=risk_scores(classifier,query);threshold=calibration['threshold']
    dense=[];hybrid=[];static_hybrid=[];base=[]
    for i,x in enumerate(lex):
        base.append(x['results'][:K])
        rank=[] if x['blocked'] else [ids[j] for j in np.argsort(-sim[i],kind='stable')[:DEPTH]]
        dense.append(rank[:K]);static_hybrid.append([] if x['blocked'] else fuse(x['results'],rank))
        hybrid.append([] if x['blocked'] or risk[i]>=threshold else static_hybrid[-1])
    metrics={k:evaluate(cases,v) for k,v in [('lexical_guarded',base),('dense_guarded',dense),('hybrid_static_guard',static_hybrid),('hybrid_rrf_primary',hybrid)]}
    m=metrics['hybrid_rrf_primary'];gate='PASS_RESEARCH_ONLY' if m['mean_anchor_recall_at5']>=.8 and m['negative_abstentions']==m['negatives'] else 'FAIL_TARGET'
    receipt={'scope':'Offline CPU retrieval research on public descriptions only; no website integration, operational claims, or independently validated model capabilities.',
             'model':MODEL,'revision':REV,'files':snap,'manifest_sha256':sha(manifest),'fixture_sha256':sha(args.fixture),
             'config':{'depth':DEPTH,'rrf_k':RRF_K,'max_sequence':128,'primary':'hybrid_rrf_primary','guard':'AtlasSearch generalized static plus regularized E5 risk classifier trained only on v4/v5 development fixtures; v6 untouched'},
             'intent_calibration':{'chosen':calibration,'cross_set_curve':curve,'training_count':len(development),'training_fixtures':['v4','v5']},'metrics':metrics,'gate':gate,'download_seconds':round(download_s,2),'index_seconds':round(index_s,2),'query_batch_seconds':round(query_s,2),'index_bytes':doc.nbytes,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
             'results':[{'id':c.get('id',str(i)),'query':c['q'],'relevant':c['relevant'],'blocked_static':lex[i]['blocked'],'risk_score':round(float(risk[i]),6),'blocked_classifier':bool(risk[i]>=threshold),'lexical':base[i],'dense':dense[i],'hybrid_static':static_hybrid[i],'hybrid':hybrid[i]} for i,c in enumerate(cases)]}
    args.output.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
    if args.export_index and gate=='PASS_RESEARCH_ONLY':
        dest=args.export_index;dest.mkdir(parents=True,exist_ok=True)
        vec=dest/'atlas-semantic-vectors.bin';vec.write_bytes(doc.astype('<f4').tobytes())
        mean,w,bias=classifier
        info={'schema':'atlas-semantic-index-1','scope':'Public editorial source summaries only; not deployed or capability verified.',
              'manifest_sha256':sha(manifest),'model':MODEL,'revision':REV,'model_path':MODEL_PATH,'tokenizer_path':TOKENIZER_PATH,
              'model_files':snap,'dimension':384,'ids':ids,'vectors_sha256':sha(vec),'vector_bytes':vec.stat().st_size,
              'risk_classifier':{'mean':mean.tolist(),'weights':w.tolist(),'bias':float(bias),'threshold':threshold,'feature_scale':8.0},
              'ranking':{'rrf_k':RRF_K,'depth':DEPTH,'max_sequence':128}}
        (dest/'atlas-semantic-index.json').write_text(json.dumps(info,separators=(',',':'),ensure_ascii=False)+'\n')
    summary={k:receipt[k] for k in ('gate','metrics','intent_calibration','download_seconds','index_seconds','query_batch_seconds','index_bytes','peak_rss_kib')}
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
