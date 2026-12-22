(function(){
'use strict';
const ID_RE=/^github:[a-z0-9_.-]+\/[a-z0-9_.-]+$/;
const UNKNOWN='Unknown — verify at source',NOT_ASSESSED='Not assessed in this comparison';
function safeRepoUrl(value){try{const url=new URL(value);return url.protocol==='https:'&&url.hostname==='github.com'&&!url.username&&!url.password&&/^\/[a-zA-Z0-9_.-]+\/[a-zA-Z0-9_.-]+\/?$/.test(url.pathname)?url.href:''}catch(_){return ''}}
function canonicalId(value){const id=typeof value==='string'?value.trim().toLowerCase():'';return ID_RE.test(id)?id:''}
function catalogIndex(data){if(!data||!Array.isArray(data.items))throw Error('Invalid public catalogue');const out=new Map();for(const item of data.items){if(!item||typeof item!=='object')continue;const id=canonicalId(item.id);if(!id||!safeRepoUrl(item.url)||out.has(id))continue;out.set(id,item)}if(!out.size)throw Error('Public catalogue has no valid items');return out}
function metadataIndex(data,allowed){return new Map((Array.isArray(data?.items)?data.items:[]).filter(x=>x&&allowed.has(canonicalId(x.id))).map(x=>[canonicalId(x.id),x]))}
function validateSelection(values,catalog){const ids=[],invalid=[];for(const value of values){const id=canonicalId(value);if(!value)continue;if(!id||!catalog.has(id)||ids.includes(id)||ids.length===3)invalid.push(value);else ids.push(id)}return {ids,invalid}}
function readSelection(search,catalog){const params=new URLSearchParams(search);let values=params.getAll('tool');if(!values.length&&params.has('tools'))values=params.get('tools').split(',');return validateSelection(values,catalog)}
function writeSelection(href,ids){const url=new URL(href);url.searchParams.delete('tool');url.searchParams.delete('tools');for(const id of ids)url.searchParams.append('tool',id);return url.href}
function valueOrUnknown(value){return typeof value==='string'&&value.trim()?value:UNKNOWN}
function profileHref(id){const key=canonicalId(id);if(!key)throw Error('Invalid public profile id');return '../tools/'+key.slice(7).replace('/','--')+'.html'}
function evidenceCells(item,metadata,manifestReview){const license=metadata?.license_spdx;return {category:valueOrUnknown(item.category),description:valueOrUnknown(item.description),review:manifestReview==='SOURCE_LINK_VERIFIED_ONLY'?'Public source-link example only':UNKNOWN,metadataReview:metadata?.review_status==='METADATA_ONLY_NOT_AUDITED'?'GitHub metadata only; not audited':UNKNOWN,license:typeof license==='string'&&license.trim()&&!/^(NOASSERTION|NONE|UNKNOWN)$/i.test(license.trim())?license+' (GitHub-reported repository SPDX)':UNKNOWN,checked:valueOrUnknown(metadata?.checked_at),archived:metadata?.archived===true?'Yes (GitHub snapshot)':metadata?.archived===false?'No (GitHub snapshot)':UNKNOWN,pushed:valueOrUnknown(metadata?.last_push),deployment:UNKNOWN,price:UNKNOWN,privacy:NOT_ASSESSED,security:NOT_ASSESSED,runtime:NOT_ASSESSED,performance:NOT_ASSESSED}}
if(typeof module==='object'&&module.exports)module.exports={canonicalId,safeRepoUrl,catalogIndex,metadataIndex,validateSelection,readSelection,writeSelection,profileHref,evidenceCells,UNKNOWN,NOT_ASSESSED};
if(typeof document==='undefined')return;
const $=id=>document.getElementById(id),form=$('compare-form');if(!form)return;
const picks=[1,2,3].map(n=>$('compare-tool-'+n)),results=$('compare-results'),status=$('compare-status'),table=$('compare-table'),errorPanel=$('compare-error'),share=$('compare-share');
let catalog,metadata=new Map(),manifestReview,ready=false;
function setEnabled(flag){ready=flag;[...picks,$('compare-submit'),$('compare-clear')].forEach(el=>{el.disabled=!flag})}
function create(tag,text){const el=document.createElement(tag);if(text!==undefined)el.textContent=text;return el}
function addLink(el,title,href,external){if(!href){el.append(document.createTextNode(UNKNOWN));return}const a=create('a',title);a.href=href;if(external){a.target='_blank';a.rel='noopener noreferrer'}el.append(a)}
function hideResults(){results.hidden=true;table.tHead.replaceChildren();table.tBodies[0].replaceChildren();share.value=''}
function selectIds(ids){picks.forEach((el,i)=>{el.value=ids[i]||''})}
function setStatus(message){status.textContent=message}
function showComparison(ids,warning=''){if(ids.length<2){hideResults();setStatus((warning?warning+' ':'')+'Select two different public tools to compare; a third is optional.');return}
const data=ids.map(id=>({id,item:catalog.get(id),meta:metadata.get(id)})),thead=table.tHead,tbody=table.tBodies[0],header=create('tr'),dimension=create('th','Dimension');dimension.scope='col';header.append(dimension);
for(const x of data){const th=create('th');th.scope='col';addLink(th,x.item.name||x.id,profileHref(x.id),false);header.append(th)}thead.replaceChildren(header);
const rows=[['Category','category'],['Editorial description','description'],['Catalogue review scope','review'],['Repository metadata scope','metadataReview'],['Repository license metadata (not legal clearance)','license'],['Metadata checked at','checked'],['Repository archived','archived'],['Last push (not proof of maintenance quality)','pushed'],['Deployment / platform','deployment'],['Price / free tier','price'],['Privacy','privacy'],['Security','security'],['Runtime / integration','runtime'],['Performance / benchmark','performance'],['Upstream source','source'],['Atlas profile','profile']];
const fragment=document.createDocumentFragment(),evidence=data.map(x=>evidenceCells(x.item,x.meta,manifestReview));
for(const [label,key] of rows){const tr=create('tr'),th=create('th',label);th.scope='row';tr.append(th);data.forEach((x,i)=>{const td=create('td');if(key==='source')addLink(td,'GitHub repository',safeRepoUrl(x.item.url),true);else if(key==='profile')addLink(td,'Atlas profile',profileHref(x.id),false);else td.textContent=evidence[i][key];tr.append(td)});fragment.append(tr)}
tbody.replaceChildren(fragment);share.value=writeSelection(window.location.href,ids);results.hidden=false;setStatus((warning?warning+' ':'')+'Comparing '+ids.length+' public tools. No winner or performance ranking is inferred.')}
function restore(){if(!ready)return;const selection=readSelection(window.location.search,catalog);selectIds(selection.ids);showComparison(selection.ids,selection.invalid.length?'Unsupported, duplicate or extra URL selections were ignored.':'')}
function navigate(ids){const url=writeSelection(window.location.href,ids);if(url!==window.location.href)history.pushState(null,'',url);selectIds(ids);showComparison(ids)}
form.addEventListener('submit',event=>{event.preventDefault();if(!ready)return;const selection=validateSelection(picks.map(el=>el.value),catalog);if(selection.invalid.length||selection.ids.length<2||!picks[0].value||!picks[1].value){hideResults();setStatus('Choose two or three different public tools.');return}navigate(selection.ids)});
picks.forEach(el=>el.addEventListener('change',()=>{hideResults();setStatus('Selection changed. Choose Compare tools to update the comparison.')}));
$('compare-clear').addEventListener('click',()=>{if(ready)navigate([])});window.addEventListener('popstate',restore);
$('compare-copy').addEventListener('click',async()=>{if(!share.value)return;try{await navigator.clipboard.writeText(share.value);setStatus('Comparison URL copied.')}catch(_){share.focus();share.select();setStatus('Copy the selected URL using your keyboard or the browser menu.')}});
async function fetchJson(url){const response=await fetch(url);if(!response.ok)throw Error('Public data unavailable');return response.json()}
async function load(){setEnabled(false);hideResults();errorPanel.hidden=true;setStatus('Loading the public catalogue…');try{const manifest=await fetchJson('../data/public_examples.json');catalog=catalogIndex(manifest);manifestReview=manifest.review_status;
const options=Array.from(catalog.entries()).sort((a,b)=>String(a[1].name||a[0]).localeCompare(String(b[1].name||b[0])));for(const select of picks){const first=select.options[0];select.replaceChildren(first);for(const [id,item] of options){const option=create('option',(item.name||id)+' — '+(item.category||'Uncategorized'));option.value=id;select.append(option)}}metadata=new Map();setEnabled(true);restore();fetchJson('../data/source_metadata.json').then(value=>{metadata=metadataIndex(value,catalog);if(!results.hidden)restore()}).catch(()=>{})}catch(_){setEnabled(false);setStatus('');errorPanel.hidden=false;$('compare-error-text').textContent='The public catalogue could not be loaded. Try again or use the editorial guides below.'}}
$('compare-retry').addEventListener('click',load);load();
})();
