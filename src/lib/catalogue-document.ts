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
  const body=doc[3].replace(old,replacement).replace('syncView();\n</script>','window.addEventListener("atlas-react-ready",()=>render());\nsyncView();\n</script>');
  if (!body.includes('atlas-react-ready')) throw new Error('Catalogue init source drift');
  return {head:doc[1],className:doc[2]||undefined,body};
}
