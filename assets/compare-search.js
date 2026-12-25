(function(root){
'use strict';
// Search only the already validated public catalogue. Terms are discoverability hints, never capability claims.
const normalize=value=>String(value??'').normalize('NFKC').toLowerCase().replace(/ي/g,'ی').replace(/ك/g,'ک').replace(/[\u064b-\u065f\u0670]/g,'').replace(/[^\p{L}\p{N}]+/gu,' ').trim();
const aliases=[['تشخیص گفتار',['speech recognition','transcription','whisper']],['تبدیل گفتار به متن',['speech recognition','transcription','whisper']],['تبدیل صوت به متن',['speech recognition','transcription','whisper']],['مدل زبانی',['language model','llm']],['بازیابی دانش',['retrieval','rag']],['ایجنت',['agent']],['عامل هوشمند',['agent']],['پردازش تصویر',['image','vision']]];
const tokens=s=>normalize(s).split(' ').filter(Boolean);
function rankCatalogue(catalog,query,excluded=[],limit=10){
 const skip=new Set(excluded),needle=normalize(query),terms=tokens(needle),mapped=aliases.find(([fa])=>normalize(fa)===needle)?.[1]||[];
 const result=[];
 for(const [id,item] of catalog||[]){if(skip.has(id))continue;
  const name=normalize(item.name),key=normalize(id),category=normalize(item.category),description=normalize(item.description),all=[name,key,category,description].join(' ');
  let score=0;
  if(needle){if(name===needle||key===needle)score=100;else if(name.startsWith(needle))score=80;else if(name.includes(needle)||key.includes(needle))score=60;else if(terms.every(t=>all.includes(t)))score=35;else if(mapped.some(term=>all.includes(normalize(term))))score=20;else continue;}
  result.push({id,item,score});
 }
 result.sort((a,b)=>b.score-a.score||String(a.item.name||a.id).localeCompare(String(b.item.name||b.id))||a.id.localeCompare(b.id));
 return {items:result.slice(0,Math.max(1,Math.min(20,limit))),total:result.length};
}
function mount(selects,{language=()=> 'en'}={}){
 const doc=selects[0].ownerDocument,make=(tag,cls)=>{const el=doc.createElement(tag);if(cls)el.className=cls;return el;};let catalogue=new Map(),disabled=true;
 const text=(en,fa)=>language()==='fa'?fa:en;
 const entries=[];
 function choose(entry,id,dispatch){
  const item=catalogue.get(id),option=make('option');option.value=item?id:'';option.textContent=item?String(item.name||id):'';entry.select.replaceChildren(option);entry.select.value=option.value;entry.input.value=item?String(item.name||id):'';entry.input.setAttribute('aria-invalid','false');close(entry); if(dispatch)entry.select.dispatchEvent(new Event('change',{bubbles:true}));
 }
 function close(entry){entry.panel.hidden=true;entry.list.hidden=true;entry.input.setAttribute('aria-expanded','false');entry.input.removeAttribute('aria-activedescendant');entry.status.textContent='';entry.active=-1;}
 function highlight(entry,index){if(!entry.rows.length)return;entry.active=Math.max(0,Math.min(index,entry.rows.length-1));entry.rows.forEach((row,i)=>row.setAttribute('aria-selected',String(i===entry.active)));const row=entry.rows[entry.active];entry.input.setAttribute('aria-activedescendant',row.id);row.scrollIntoView({block:'nearest'});}
 function open(entry){if(disabled)return;entry.panel.hidden=false;const excluded=entries.filter(x=>x!==entry).map(x=>x.select.value).filter(Boolean);const query=entry.select.value&&entry.input.value===String(catalogue.get(entry.select.value)?.name||entry.select.value)?'':entry.input.value;const matches=rankCatalogue(catalogue,query,excluded);entry.list.replaceChildren();entry.rows=[];entry.active=-1;entry.input.removeAttribute('aria-activedescendant');
  if(matches.total){for(const [i,{id,item}] of matches.items.entries()){const row=make('div','compare-search-option');row.id=entry.list.id+'-'+i;row.setAttribute('role','option');row.setAttribute('aria-selected','false');row.dataset.id=id;const name=make('strong');name.textContent=String(item.name||id);const detail=make('small');detail.textContent=String(item.category||'Uncategorized')+' · '+id.slice(7);name.dir=detail.dir='auto';row.append(name,detail);row.addEventListener('pointerdown',e=>e.preventDefault());row.addEventListener('click',()=>{choose(entry,id,true);entry.input.focus();});entry.list.append(row);entry.rows.push(row);}
  entry.status.textContent=text(`${matches.total} matching ${matches.total===1?"tool":"tools"}; showing ${matches.items.length}. Use arrows and Enter to choose.`,`${matches.total} ابزار منطبق؛ نمایش ${matches.items.length} مورد. با کلیدهای جهت‌نما و Enter انتخاب کنید.`);
  }else entry.status.textContent=text('No matching public tools. Try a shorter query.','ابزار عمومی منطبقی پیدا نشد. عبارت کوتاه‌تر را امتحان کنید.');entry.list.hidden=!matches.total;entry.input.setAttribute('aria-expanded',String(!!matches.total));
 }
 for(const [i,select] of selects.entries()){
  const field=select.parentElement,label=field.querySelector('label'),wrap=make('div','compare-search'),input=make('input'),clear=make('button','button reset compare-search-clear'),list=make('div','compare-search-list'),status=make('p','compare-search-status'),panel=make('div','compare-search-panel');
  input.type='text';input.inputMode='search';input.id=select.id+'-search';input.autocomplete='off';input.setAttribute('role','combobox');input.setAttribute('aria-autocomplete','list');input.setAttribute('aria-haspopup','listbox');input.setAttribute('aria-expanded','false');input.setAttribute('aria-required',String(i<2));input.setAttribute('aria-invalid','false');input.dir='auto';list.id=input.id+'-list';list.setAttribute('role','listbox');list.setAttribute('aria-labelledby',label.id=select.id+'-label');list.hidden=true;status.id=input.id+'-status';status.setAttribute('role','status');status.setAttribute('aria-live','polite');input.setAttribute('aria-controls',list.id);input.setAttribute('aria-describedby',status.id);label.htmlFor=input.id;clear.type='button';
  // The legacy canonical-ID control is internal; no thousands of hidden option nodes.
  select.hidden=true;select.tabIndex=-1;select.removeAttribute('required');select.setAttribute('aria-hidden','true');
  const inputRow=make('div','compare-search-input-row');inputRow.append(input,clear);panel.hidden=true;panel.append(status,list);wrap.append(inputRow,panel);field.append(wrap);
  const entry={select,input,list,status,panel,clear,label,rows:[],active:-1};entries.push(entry);
  input.addEventListener('input',()=>{input.setAttribute('aria-invalid','false');if(select.value){const query=input.value;choose(entry,'',true);input.value=query;}open(entry);});input.addEventListener('blur',()=>close(entry));
  input.addEventListener('keydown',e=>{if(e.key==='Escape'){e.preventDefault();close(entry);return}if(e.key==='Tab'){close(entry);return}if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();if(list.hidden)open(entry);highlight(entry,entry.active<0?(e.key==='ArrowDown'?0:entry.rows.length-1):entry.active+(e.key==='ArrowDown'?1:-1));return}if(e.key==='Enter'&&!list.hidden&&entry.active>=0){e.preventDefault();choose(entry,entry.rows[entry.active].dataset.id,true);}});
  clear.addEventListener('click',()=>{choose(entry,'',true);input.focus();});
 }
 function localize(){for(const [i,e] of entries.entries()){e.label.textContent=i<2?text(`Tool ${i+1} (required)`,`ابزار ${i+1} (الزامی)`):text('Tool 3 (optional)','ابزار ۳ (اختیاری)');e.clear.textContent=text('Clear','پاک کردن');e.clear.setAttribute('aria-label',text(`Clear tool ${i+1}`,`پاک کردن ابزار ${i+1}`));e.input.placeholder=text('Search name, repository or category','نام، مخزن یا دسته را جست‌وجو کنید');close(e);}}
 function setDisabled(flag){disabled=flag;for(const e of entries){e.input.disabled=flag;e.clear.disabled=flag;if(flag)close(e);}}
 function setValues(ids){entries.forEach((e,i)=>choose(e,ids[i]||'',false));}
 function setCatalog(next){catalogue=next;setValues([]);}
 function validateInputs(){const invalid=entries.find((e,i)=>(i<2||e.input.value.trim())&&!e.select.value);if(!invalid)return true;invalid.input.setAttribute('aria-invalid','true');invalid.input.focus();return false;}
 localize();setDisabled(true);return {setCatalog,setValues,setDisabled,localize,validateInputs};
}
const api={normalize,rankCatalogue,mount};if(typeof module==='object'&&module.exports)module.exports=api;else root.AtlasCompareSearch=api;
})(typeof window==='undefined'?globalThis:window);
