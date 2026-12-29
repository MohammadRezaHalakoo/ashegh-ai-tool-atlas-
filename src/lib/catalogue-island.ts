import type {ToolCard, QuickFilter, Pagination} from '../components/ToolCards';
declare global { interface Window {AtlasReactCards?:(container:Element,items:readonly ToolCard[])=>void;AtlasReactTopics?:(container:Element,heading:string,groups:readonly QuickFilter[],choose:(key:string)=>void)=>void;AtlasReactPagination?:(container:Element,view:Pagination,change:(delta:number)=>void)=>void} }
export function initCatalogueIsland():void {
 const listing=document.getElementById('listing-panel');
 if(!listing || window.AtlasReactCards) return;
 let started=false;
 const load=()=> {
  if(started || listing.hidden) return;
  started=true;
  observer.disconnect();
  // No React runtime loads on ordinary home pages until the user opens a catalogue.
  void import('../components/ToolCards').then(({renderCards,renderQuickFilters,renderPagination})=>{
   window.AtlasReactCards=renderCards;
   window.AtlasReactTopics=renderQuickFilters;
   window.AtlasReactPagination=renderPagination;
   window.dispatchEvent(new Event('atlas-react-ready'));
   document.documentElement.dataset.atlasReactCatalogue='ready';
  }).catch(()=>{document.documentElement.dataset.atlasReactCatalogue='fallback';});
  // Voice remains optional and does not change the existing text search path.
  void import('../components/CatalogueVoiceBridge').then(({mountCatalogueVoice})=>mountCatalogueVoice(listing)).catch(()=>{});
 };
 const observer=new MutationObserver(load);
 observer.observe(listing,{attributes:true,attributeFilter:['hidden']});
 load();
}
