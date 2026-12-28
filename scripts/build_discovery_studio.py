"""Generate compact public-only source evidence for lazy Discovery Studio search."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/'data'/p).read_text(encoding='utf-8'))
def build():
    items=read('public_examples.json')['items']
    ids={i['id'] for i in items};assert len(ids)==len(items)
    def table(name):return {i['id']:i for i in read(name)['items'] if i['id'] in ids}
    evidence=table('public_evidence.json');pins=table('public_pinned_evidence.json');facets=table('public_facet_index.json')
    result=[]
    for i in items:
        key=i['id'];e=evidence.get(key,{});p=pins.get(key,{});f=facets.get(key,{})
        result.append({'id':key,'review':e.get('review_state','UNKNOWN'),'checked':e.get('source_checked_at') or None,'license':e.get('upstream_license','UNKNOWN'),'archived':e.get('archived'),'pin':p.get('source_pin'),'doc':(p.get('documentation') or [{}])[0].get('url'),'documented':f.get('documented',False),'deployment':f.get('deploy',[]),'platform':f.get('platform',[])})
    target=ROOT/'data/discovery_studio_evidence.json';target.write_text(json.dumps({'schema_version':'1.0','scope':'PUBLIC_REFERENCE_ONLY','items':result},ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    return target
if __name__=='__main__':print(build())
