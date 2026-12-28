import type {ToolCard} from '../components/ToolCards';
declare global { interface Window {AtlasReactCards?:(container:Element,items:readonly ToolCard[])=>void} }
export function initCatalogueIsland():void {
 const listing=document.getElementById('listing-panel');
 if(!listing || window.AtlasReactCards) return;
 let started=false;
 const load=()=> {
  if(started || listing.hidden) return;
  started=true;
  observer.disconnect();
  // No React runtime loads on ordinary home pages until the user opens a catalogue.
  void import('../components/ToolCards').then(({renderCards})=>{
   window.AtlasReactCards=renderCards;
   window.dispatchEvent(new Event('atlas-react-ready'));
   document.documentElement.dataset.atlasReactCatalogue='ready';
  }).catch(()=>{document.documentElement.dataset.atlasReactCatalogue='fallback';});
 };
 const observer=new MutationObserver(load);
 observer.observe(listing,{attributes:true,attributeFilter:['hidden']});
 load();
}
