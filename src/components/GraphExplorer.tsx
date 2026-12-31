import {useEffect,useMemo,useRef,useState} from 'react';
import {type Graph,type GraphNode,type Edge,validateGraph,filterGraph,exportGraph,sourceUrl,relationChoices,restoreFilters} from '../lib/graph';
type Filters={node:string;relation:string;q:string};
const EMPTY:Filters={node:'',relation:'',q:''};
const profile=(n:GraphNode)=>'../../tools/'+n.id.slice(7).replace('/','--')+'.html';
const nodeText=(n:GraphNode)=>n.type==='catalogue-tool'?<a href={profile(n)}>{n.label}</a>:<span>{n.label+' ('+n.type+')'}</span>;
async function fetchJSON(path:string):Promise<unknown>{const r=await fetch(path);if(!r.ok)throw Error('Unavailable');return r.json()}
function GraphNetwork({graph,edges,focal,onFocus}:{graph:Graph;edges:Edge[];focal:string;onFocus:(id:string)=>void}){
 if(!edges.length)return null;
 const ids=[...new Set(edges.flatMap(e=>[e.from,e.to]))],focus=ids.includes(focal)?focal:null;
 const width=960,height=focus?Math.max(330,Math.ceil((ids.length-1)/2)*80+100):Math.max(450,Math.ceil(ids.length/4)*70+95);
 const pos=new Map<string,[number,number]>();
 if(focus){
  pos.set(focus,[480,height/2]);ids.filter(i=>i!==focus).forEach((id,i)=>pos.set(id,[i%2?820:140,60+Math.floor(i/2)*80]));
 }else ids.forEach((id,i)=>pos.set(id,[120+(i%4)*240,56+Math.floor(i/4)*70]));
 return <svg viewBox={`0 0 ${width} ${height}`}><defs><marker id="graph-arrow" markerWidth={8} markerHeight={8} refX={7} refY={3} orient="auto"><path d="M0 0 L7 3 L0 6Z" fill="#537c62"/></marker></defs>
 {edges.map(e=>{const [x1,y1]=pos.get(e.from)!,[x2,y2]=pos.get(e.to)!,dir=x2>=x1?1:-1;const a=x1+(x1===x2?0:dir*88),b=x2-(x1===x2?0:dir*88);return <path key={e.id} d={`M${a} ${y1} C ${(a+b)/2} ${y1}, ${(a+b)/2} ${y2}, ${b} ${y2}`} className="net-line" markerEnd="url(#graph-arrow)"><title>{e.type}</title></path>})}
 {ids.map(id=>{const n=graph.nodes.get(id)!,[x,y]=pos.get(id)!;return <g className={'net-node'+(id===focus?' net-focus':'')} key={id} onClick={()=>onFocus(id)}><rect x={x-88} y={y-20} width={176} height={40}/><text x={x} y={y+4} textAnchor="middle">{n.label.length>24?n.label.slice(0,23)+'…':n.label}</text><title>{n.label+' · '+n.type}</title></g>})}
 </svg>;
}
export default function GraphExplorer(){
 const [graph,setGraph]=useState<Graph|null>(null),[failed,setFailed]=useState(false),[filters,setFilters]=useState<Filters>(EMPTY);
 const nodeInput=useRef<HTMLSelectElement>(null);const [lang,setLang]=useState<'en'|'fa'>('en');useEffect(()=>{const decide=()=>setLang(document.documentElement.lang==='fa'?'fa':'en');decide();const observer=new MutationObserver(decide);observer.observe(document.documentElement,{attributes:true,attributeFilter:['lang']});return()=>observer.disconnect()},[]);const tr=(en:string,fa:string)=>lang==='fa'?fa:en;
 useEffect(()=>{
  let active=true;
  Promise.all([fetchJSON('relations.json'),fetchJSON('../../data/public_examples.json')]).then(([raw,manifest])=>{
   const g=validateGraph(raw,manifest);
   if(active){setGraph(g);setFilters(restoreFilters(g,location.search));document.documentElement.dataset.atlasReactGraph='ready'}
  }).catch(()=>{if(active)setFailed(true)});
  return()=>{active=false};
 },[]);
 useEffect(()=>{
  if(!graph)return;
  const restore=()=>setFilters(restoreFilters(graph,location.search));
  window.addEventListener('popstate',restore);return()=>window.removeEventListener('popstate',restore);
 },[graph]);
 const shown=useMemo(()=>graph?filterGraph(graph,filters.node,filters.relation,filters.q):[],[graph,filters]);
 const data=graph?exportGraph(graph,shown):null;
 const write=(next:Filters)=>{const u=new URL(location.href);for(const [k,v] of [['node',next.node],['relation',next.relation],['q',next.q.trim()]])v?u.searchParams.set(k!,v):u.searchParams.delete(k!);if(u.href!==location.href)history.pushState(null,'',u.href)};
 const change=(next:Filters,commit=true)=>{setFilters(next);if(commit)write(next)};
 const focus=(id:string)=>{change({...filters,node:id});nodeInput.current?.focus()};
 const button=(n:GraphNode)=><button className="button reset" type="button" onClick={()=>focus(n.id)}>{n.label}<span className="graph-node-type">{n.type}</span></button>;
 const download=()=>{
  if(!data)return;
  const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)+'\n'],{type:'application/json'}));
  const a=document.createElement('a');a.href=url;a.download='atlas-public-graph-filtered.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
 };
 return <section className="card graph-panel" aria-labelledby="explore-title"><h2 id="explore-title">{tr('Explore relationships','کشف ارتباط\u200cها')}</h2>
  <div id="graph-controls" className="graph-controls" hidden={!graph}>
   <div className="field"><label htmlFor="graph-node">{tr('Focus entity','موجودیت')}</label><select id="graph-node" ref={nodeInput} value={filters.node} onChange={e=>change({...filters,node:e.target.value})}><option value="">{tr('All reviewed entities','همه موجودیت\u200cهای بازبینی\u200cشده')}</option>{graph&&[...graph.nodes.values()].sort((a,b)=>a.label.localeCompare(b.label)).map(n=><option key={n.id} value={n.id}>{n.label+' — '+n.type}</option>)}</select></div>
   <div className="field"><label htmlFor="graph-kind">{tr('Relation','نوع ارتباط')}</label><select id="graph-kind" value={filters.relation} onChange={e=>change({...filters,relation:e.target.value})}><option value="">{tr('All relation types','همه انواع ارتباط')}</option>{graph&&relationChoices(graph).map(t=><option key={t} value={t}>{t}</option>)}</select></div>
   <div className="field"><label htmlFor="graph-query">{tr('Search','جست\u200cوجو')}</label><input id="graph-query" type="search" placeholder="Whisper, MCP, CUDA" autoComplete="off" value={filters.q} onChange={e=>change({...filters,q:e.target.value},false)} onBlur={()=>write(filters)} onKeyDown={e=>{if(e.key==='Enter')write(filters)}}/></div>
   <div className="graph-buttons"><button type="button" className="button reset" id="graph-reset" onClick={()=>change(EMPTY)}>{tr('Reset','بازنشانی')}</button><button type="button" className="button reset" id="graph-export" onClick={download}>{tr('Export visible JSON','خروجی JSON فیلترشده')}</button></div>
  </div>
  <p id="graph-status" role="status" aria-live="polite">{failed?'Graph could not be validated.':!graph?'Loading public graph…':tr(shown.length+' documented relationships · '+data!.nodes.length+' visible entities · '+graph.edges.length+' total reviewed edges',shown.length+' ارتباط مستند · '+data!.nodes.length+' موجودیت نمایان · '+graph.edges.length+' کل ارتباط‌های بازبینی‌شده')}</p>
  {graph&&<div className="graph-filter-track" aria-hidden="true" data-visible-edges={shown.length} data-reviewed-edges={graph.edges.length}><div className="graph-filter-fill" style={{transform:`scaleX(${graph.edges.length?shown.length/graph.edges.length:0})`}}/></div>}
  <div id="graph-error" className="notice" hidden={!failed}>Graph data unavailable. <a href="relations.json">Open the public JSON</a> or <a href="../#relationship-map">browse category map</a>.</div>
  <div id="graph-visual" hidden={!shown.length}><h3>{tr('Relationship view','نمایش ارتباط')}</h3><p className="meta">Select a node to focus on its direct neighbours. Arrows show documented direction; the cards below are the accessible equivalent.</p><div id="graph-network" className="graph-network" data-atlas-focus={filters.node?'true':'false'} aria-hidden="true">{graph&&<GraphNetwork key={filters.node} graph={graph} edges={shown} focal={filters.node} onFocus={focus}/>}</div>
  <div className="graph-visual-grid" id="graph-visual-grid" tabIndex={0} role="region" aria-label={tr("Accessible relation list","فهرست دسترس‌پذیر ارتباط‌ها")}>{graph&&shown.map(e=><div key={e.id} className="graph-visual-edge">{button(graph.nodes.get(e.from)!)}<span className="graph-relation">{e.type+' →'}</span>{button(graph.nodes.get(e.to)!)}</div>)}</div></div>
  <h3>{tr('Evidence ledger','دفتر شواهد')}</h3><div id="graph-ledger" className="graph-ledger" tabIndex={0} role="region" aria-label={tr("Evidence ledger","دفتر شواهد")}>{graph&&shown.map(e=><article key={e.id} className="graph-edge"><h4>{nodeText(graph.nodes.get(e.from)!)}{' → '}{nodeText(graph.nodes.get(e.to)!)}</h4><p>{e.type}</p><p>{e.reason}</p><p className="graph-meta">{'Source checked: '+e.source_checked_date+' · Documentation only · Runtime NOT_RUN'}</p><a href={sourceUrl(e.source_url,e.source_pin)}>{tr('Pinned upstream source','منبع اصلی پین\u200cشده')}</a></article>)}</div>
  <p id="graph-empty" hidden={!graph||shown.length>0}>{tr('No documented relationship matches these filters. Nothing is inferred.','ارتباط مستند منطبق پیدا نشد؛ هیچ ارتباطی استنباط نمی\u200cشود.')}</p><noscript><p>JavaScript is needed for interactive exploration. The full graph JSON remains accessible.</p></noscript>
 </section>;
}
