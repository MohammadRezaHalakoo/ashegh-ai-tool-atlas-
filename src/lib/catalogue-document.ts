/** Python source evidence generation remains canonical. This adapter emits the two static catalogue shells
 * through Astro without copying generated records into a client bundle or weakening existing facets. */
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';

export function catalogueDocument(route:'index.html'|'tools/index.html') {
  const html=readFileSync(resolve(process.cwd(),route),'utf8');
  const doc=html.match(/<head>([\s\S]*?)<\/head>\s*<body(?: class="([^"]*)")?>([\s\S]*?)<\/body>/);
  if (!doc) throw new Error('Unrecognized public catalogue document: '+route);
  const old=`const frag=document.createDocumentFragment();for(const x of shown)frag.append(makeCard(x));
 cards.replaceChildren(frag);updateMetadata();`;
  const replacement=`if(typeof window.AtlasReactCards==='function'){
   window.AtlasReactCards(cards, shown.map(x=>({
    id:x.id,name:x.name,description:x.description,category:AtlasUX.category(x.category),
    evidence:AtlasUX.evidence(snapshots.get(x.id),AtlasSearch),
    profile:profileURL(x.id), source:matchURL(x.url),
    compare:(document.body.classList.contains('browse-only')?'../':'')+'compare/index.html?tool='+encodeURIComponent(x.id)+(document.documentElement.lang==='fa'?'&lang=fa':''),
    profileLabel:AtlasUX.text('View profile →','مشاهدهٔ پروفایل ←'),
    profileAria:AtlasUX.text('View profile: ','مشاهدهٔ پروفایل: ')+x.name,
    compareLabel:AtlasUX.text('Compare →','مقایسه ←'),
    compareAria:AtlasUX.text('Compare: ','مقایسه: ')+x.name,
    sourceAria:AtlasUX.text(x.name+' on GitHub (opens in a new tab)',x.name+' در GitHub (زبانهٔ جدید)')
   })));
 }else{
   const frag=document.createDocumentFragment();for(const x of shown)frag.append(makeCard(x));
   cards.replaceChildren(frag);updateMetadata();
 }`;
  if (!doc[3].includes(old) || doc[3].split(old).length!==2) throw new Error('Catalogue renderer source drift: '+route);
  const controls='AtlasUX.refreshPagination();updateAdvanced();restoreCardFocus(previous);';
  const controlsReplacement=`AtlasUX.refreshPagination();updateAdvanced();
  if(typeof window.AtlasReactTopics==='function'){
   const group=Array.from(topics.querySelectorAll('button[data-category]')).map(b=>({key:b.dataset.category,label:b.textContent,active:b.getAttribute('aria-pressed')==='true'}));
   window.AtlasReactTopics(topics,AtlasUX.text('Quick filters','فیلترهای سریع'),group,key=>{cat.value=cat.value===key?'':key;render(true)});
  }
  if(typeof window.AtlasReactPagination==='function'){
   const a=AtlasUX.pageInfo();
   window.AtlasReactPagination($('atlas-pagination'),{previous:AtlasUX.text('Previous','قبلی'),next:AtlasUX.text('Next','بعدی'),status:AtlasUX.text('Page '+a.page+' of '+a.pages,'صفحه '+a.page+' از '+a.pages),hasPrevious:a.page>1,hasNext:a.page<a.pages},changePage);
  }
  restoreCardFocus(previous);`;
  if(!doc[3].includes(controls))throw Error('Catalogue control source drift');
  const body=doc[3].replace(old,replacement).replace(controls,controlsReplacement)
    .replace('id="cards" class="grid"','id="cards" class="grid" data-atlas-loading="1"')
    .replace('const previous=captureCardFocus();','const previous=captureCardFocus();')
    .replace('restoreCardFocus(previous);','cards.removeAttribute("data-atlas-loading");restoreCardFocus(previous);')
    .replace("count.textContent=AtlasUX.text('Catalogue unavailable.'","cards.removeAttribute('data-atlas-loading');count.textContent=AtlasUX.text('Catalogue unavailable.'")
    .replace('syncView();\n</script>','window.addEventListener("atlas-react-ready",()=>render());\nsyncView();\n</script>');
  if (!body.includes('atlas-react-ready')) throw new Error('Catalogue init source drift');
  return {head:doc[1],className:doc[2]||undefined,body};
}
