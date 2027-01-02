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
  let body=doc[3].replace(old,replacement).replace(controls,controlsReplacement)
    .replace('id="cards" class="grid"','id="cards" class="grid" data-atlas-loading="1"')
    .replace('const previous=captureCardFocus();','const previous=captureCardFocus();')
    .replace('restoreCardFocus(previous);','cards.removeAttribute("data-atlas-loading");restoreCardFocus(previous);')
    .replace("count.textContent=AtlasUX.text('Catalogue unavailable.'","cards.removeAttribute('data-atlas-loading');count.textContent=AtlasUX.text('Catalogue unavailable.'")
    .replace('syncView();\n</script>','window.addEventListener("atlas-react-ready",()=>render());\nsyncView();\n</script>');
  if (!body.includes('atlas-react-ready')) throw new Error('Catalogue init source drift');
  if(route==='tools/index.html'){
    const urlWrite="if(url.href!==location.href&&location.protocol!=='file:'){if(push)history.pushState(null,'',url);else history.replaceState(null,'',url);}";
    if(body.split(urlWrite).length!==2)throw Error('Catalogue filter URL source drift');
    body=body.replace(urlWrite,urlWrite+"window.dispatchEvent(new Event('atlas-query-changed'));");
  }
  let head=doc[1];
  if(route==='index.html'){
    const manifest=JSON.parse(readFileSync(resolve(process.cwd(),'data/public_examples.json'),'utf8'));
    const rows=manifest.items as {id:string,category:string}[];
    if(!Array.isArray(rows)||new Set(rows.map(r=>r.id.toLowerCase())).size!==rows.length)throw Error('Invalid public tool rows for motion dashboard');
    const count=rows.length,target=5100,remaining=Math.max(target-count,0),categories=new Set(rows.map(r=>r.category)).size;
    const esc=(text:string)=>text.replaceAll('&','&amp;').replaceAll('"','&quot;').replaceAll('<','&lt;').replaceAll('>','&gt;');
    const pair=(en:string,fa:string)=>`data-en="${esc(en)}" data-fa="${esc(fa)}">${esc(en)}`;
    const panel=`<section class="atlas-motion-panel" id="atlas-catalogue-progress" aria-labelledby="atlas-progress-heading">
      <h2 id="atlas-progress-heading" ${pair('Public catalogue · current count','کاتالوگ عمومی · تعداد فعلی')}</h2>
      <p class="atlas-motion-stats"><strong id="atlas-motion-count">${count.toLocaleString('en-US')}</strong> <span ${pair('source-linked tools','ابزار دارای پیوند منبع')}</span><span ${pair(categories+' categories',categories+' دسته')}</span></p>
      <progress class="sr-only" id="atlas-motion-progress" value="${Math.min(count,target)}" max="${target}" aria-labelledby="atlas-progress-heading" aria-describedby="atlas-progress-note">${count} / ${target}</progress>
      <svg class="atlas-measure" data-atlas-measure viewBox="0 0 1000 10" preserveAspectRatio="none" aria-hidden="true" focusable="false"><rect class="atlas-measure-track" width="1000" height="10"/><rect class="atlas-measure-fill" width="${Math.min(count/target,1)*1000}" height="10"/></svg>
      <p class="help" id="atlas-progress-note" ${pair('Goal: '+target.toLocaleString('en-US')+' · '+remaining.toLocaleString('en-US')+' remaining. Current public reference count, not a forecast or runtime test.','هدف: '+target+' · باقی‌مانده: '+remaining+'؛ شمار فعلی منابع عمومی، نه پیش‌بینی یا آزمون اجرا.')}</p>
    </section>`;
    if(!body.includes('<div class="home-task-grid">'))throw Error('Dashboard insertion point changed');
    body=body.replace('<div class="home-task-grid">',panel+'<div class="home-task-grid">');
    head+='<link rel="stylesheet" href="assets/atlas-motion.css"><script src="assets/atlas-motion.js" defer></script>';
  }
  return {head,className:doc[2]||undefined,body};
}
