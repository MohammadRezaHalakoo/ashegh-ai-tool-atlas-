/** Typed graph contracts. All relations still validate against the canonical public manifest and source evidence. */
const SHA=/^[a-f0-9]{40}$/;
const TYPES=new Set(['catalogue-tool','model-family','task','dependency','protocol','skill-format','host','interface']);
const RELS=new Set(['implements-model','requires','supports-task','uses-backend','conditional-prerequisite','exposes-interface','implements-protocol','references','documents-format','documents-host']);
export type GraphNode={id:string;type:string;label:string;url?:string;category?:string};
export type Edge={id:string;from:string;to:string;type:string;source_url:string;source_pin:string;source_blob:string;source_checked_date:string;evidence_state:'UPSTREAM_DOCUMENTATION_ONLY';runtime:'NOT_RUN';reason:string};
export type Graph={nodes:Map<string,GraphNode>;edges:Edge[];scope:unknown};
const record=(x:unknown):x is Record<string,unknown>=>x!==null&&typeof x==='object'&&!Array.isArray(x);
const strings=(x:Record<string,unknown>,keys:string[])=>keys.every(k=>typeof x[k]==='string');
export function sourceUrl(value:string,pin:string):string {
 try{const u=new URL(value);return u.protocol==='https:'&&u.hostname==='github.com'&&!u.username&&!u.password&&!u.port&&SHA.test(pin)&&u.pathname.split('/')[3]==='blob'&&u.pathname.split('/')[4]===pin?u.href:''}catch{return ''}
}
export function validateGraph(raw:unknown,manifest:unknown):Graph {
 if(!record(raw)||raw.schema_version!=='1.0.0'||!Array.isArray(raw.nodes)||!Array.isArray(raw.edges)||!record(manifest)||!Array.isArray(manifest.items))throw Error('Invalid graph schema');
 const allowed=new Map<string,Record<string,unknown>>();
 for(const x of manifest.items){if(!record(x)||typeof x.id!=='string'||allowed.has(x.id))throw Error('Invalid public manifest');allowed.set(x.id,x)}
 const nodes=new Map<string,GraphNode>();
 for(const x of raw.nodes){
  if(!record(x)||!strings(x,['id','type','label'])||nodes.has(String(x.id))||!TYPES.has(String(x.type))||!String(x.label).trim())throw Error('Invalid node');
  const n=x as GraphNode;
  if(n.type==='catalogue-tool'){
   const item=allowed.get(n.id);if(!item||item.name!==n.label||item.url!==n.url||item.category!==n.category)throw Error('Non-public or mismatched catalogue entity');
  }else if(!/^concept:[a-z0-9-]+$/.test(n.id)||n.url)throw Error('Invalid concept');
  nodes.set(n.id,n);
 }
 const seen=new Set<string>(),triples=new Set<string>();
 const edges:Edge[]=raw.edges.map(x=>{
  if(!record(x)||!strings(x,['id','from','to','type','source_url','source_pin','source_blob','source_checked_date','reason']))throw Error('Invalid edge');
  const e=x as Edge,tri=[e.from,e.to,e.type].join('|');
  if(seen.has(e.id)||triples.has(tri)||!nodes.has(e.from)||!nodes.has(e.to)||e.from===e.to||nodes.get(e.from)?.type!=='catalogue-tool'||!RELS.has(e.type)||!sourceUrl(e.source_url,e.source_pin)||!SHA.test(e.source_blob)||!/^\d{4}-\d{2}-\d{2}$/.test(e.source_checked_date)||e.evidence_state!=='UPSTREAM_DOCUMENTATION_ONLY'||e.runtime!=='NOT_RUN'||!e.reason.trim())throw Error('Invalid evidence edge');
  seen.add(e.id);triples.add(tri);return e;
 });
 return {nodes,edges,scope:raw.scope};
}
export function filterGraph(graph:Graph,focus='',kind='',query=''):Edge[] {
 const terms=query.toLowerCase().trim().split(/\s+/).filter(Boolean);
 return graph.edges.filter(e=>{
  if(focus&&e.from!==focus&&e.to!==focus)return false;
  if(kind&&e.type!==kind)return false;
  const a=graph.nodes.get(e.from)!,b=graph.nodes.get(e.to)!;
  const hay=[a.label,a.id,a.type,b.label,b.id,b.type,e.reason,e.type].join(' ').toLowerCase();
  return terms.every(t=>hay.includes(t));
 });
}
export function exportGraph(graph:Graph,edges:Edge[]) {
 const ids=new Set(edges.flatMap(e=>[e.from,e.to]));
 return {schema_version:'1.0.0',scope:graph.scope,nodes:[...graph.nodes.values()].filter(n=>ids.has(n.id)),edges};
}
export function relationChoices(graph:Graph):string[]{return [...new Set(graph.edges.map(e=>e.type))].sort()}
export function restoreFilters(graph:Graph,search:string){
 const p=new URLSearchParams(search),node=p.get('node')||'',relation=p.get('relation')||'';
 return {node:graph.nodes.has(node)?node:'',relation:RELS.has(relation)?relation:'',q:p.get('q')||''};
}
