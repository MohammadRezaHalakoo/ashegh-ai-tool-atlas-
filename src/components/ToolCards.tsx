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
