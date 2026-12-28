import {createRoot, type Root} from 'react-dom/client';
import {flushSync} from 'react-dom';

export type ToolCard = Readonly<{
 id:string;name:string;description:string;category:string;evidence:string;
 profile:string;source:string|null;compare:string;profileLabel:string;profileAria:string;
 compareLabel:string;compareAria:string;sourceAria:string;
}>;
function ToolCards({items}:{items:readonly ToolCard[]}) {
 return <>{items.map(x=><article key={x.id} className="card" data-card-id={x.id}>
   <span className="pill">{x.category}</span>
   <h3 dir="auto"><a href={x.profile} data-focus-action="title">{x.name}</a></h3>
   <p dir="auto">{x.description}</p>
   <div className="meta" data-tool={x.id}>{x.evidence}</div>
   <div className="card-foot">
     <a href={x.profile} data-focus-action="profile" aria-label={x.profileAria}>{x.profileLabel}</a>
     <a href={x.compare} data-focus-action="compare" aria-label={x.compareAria}>{x.compareLabel}</a>
     {x.source && <a href={x.source} data-focus-action="source" target="_blank" rel="noopener noreferrer" aria-label={x.sourceAria}>GitHub ↗</a>}
   </div>
 </article>)}</>;
}
const roots=new WeakMap<Element,Root>();
export function renderCards(container:Element,items:readonly ToolCard[]) {
 let root=roots.get(container);
 if(!root){
  root=createRoot(container);
  roots.set(container,root);
 }
 flushSync(()=>root!.render(<ToolCards items={items}/>));
}

export type QuickFilter = Readonly<{key:string;label:string;active:boolean}>;
export type Pagination = Readonly<{previous:string;next:string;status:string;hasPrevious:boolean;hasNext:boolean}>;
function mount(container:Element,node:React.ReactNode){
 let root=roots.get(container);
 if(!root){root=createRoot(container);roots.set(container,root)}
 flushSync(()=>root!.render(node));
}
export function renderQuickFilters(container:Element,heading:string,groups:readonly QuickFilter[],choose:(key:string)=>void){
 mount(container,<><span>{heading}</span>{groups.map(g=><button key={g.key} type="button" className="chip" data-category={g.key} aria-pressed={g.active} onClick={()=>choose(g.key)}>{g.label}</button>)}</>);
}
export function renderPagination(container:Element,view:Pagination,change:(delta:number)=>void){
 mount(container,<><button id="atlas-prev" className="button reset" type="button" aria-controls="cards" disabled={!view.hasPrevious} onClick={()=>change(-1)}>{view.previous}</button><span id="atlas-page-status">{view.status}</span><button id="atlas-next" className="button reset" type="button" aria-controls="cards" disabled={!view.hasNext} onClick={()=>change(1)}>{view.next}</button></>);
}
