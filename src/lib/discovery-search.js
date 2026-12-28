/* Exact canonical local token/synonym search; no model inference. */
const AtlasSearch=(()=>{
 const normalize=s=>String(s??'').normalize('NFKC').toLowerCase().replace(/[يى]/g,'ی').replace(/ك/g,'ک').replace(/[\u064B-\u065F\u0670\u0640]/g,'').replace(/[^\p{L}\p{N}]+/gu,' ').trim();
 const intentRules=[
  {id:'speech',label:'Speech recognition / transcription',aliases:['asr','speech recognition','speech transcription','speech to text','automatic speech recognition','persian asr','farsi asr','persian speech recognition','farsi speech recognition','asr فارسی','تشخیص گفتار','تشخیص گفتار فارسی','تبدیل گفتار به متن','تبدیل صوت به متن','تبدیل گفتار فارسی به متن'],category:null,terms:['speech recognition','speech transcription','whisper']},
  {id:'local-model',label:'Local language-model references',aliases:['local llm','local language model','run llm locally','local model inference','run models locally','مدل زبانی محلی','اجرای مدل محلی','اجرای مدل زبانی محلی','مدل محلی'],category:'Local Inference',terms:['local language model','local language model runner','language model inference','run supported language models locally','local model inference','local inference engine']},
  {id:'retrieval',label:'Retrieval & RAG references',aliases:['retrieval augmented generation','rag framework','rag frameworks','بازیابی دانش','بازیابی اطلاعات','چارچوب rag','چارچوب رگ'],category:'RAG & Search',terms:['retrieval augmented generation','retrieval framework','framework for composing retrieval','framework for connecting llm applications with external data','graph backed retrieval']},
  {id:'sql',label:'Text-to-SQL references',aliases:['text to sql','nl to sql','natural language to sql','text2sql','nlp2sql','تبدیل متن به sql','متن به sql','متن به اس کیو ال','تبدیل زبان طبیعی به sql'],category:null,terms:['text to sql','nlp2sql','natural language to sql']},
  {id:'mcp',label:'MCP source references',aliases:['mcp server','mcp servers','mcp tools','سرور mcp','سرور ام سی پی','ابزار mcp','ام سی پی'],category:null,terms:['mcp','model context protocol']},
  {id:'browser-mcp',label:'MCP browser testing source references',aliases:['mcp browser','browser mcp','browser testing mcp','ام سی پی مرورگر'],domain:['MCP, Skills & Plugins','Evaluation & Observability','AI Coding'],category:null,terms:['browser','playwright','مرورگر','devtools']},
  {id:'skill-test',label:'Agent skill workflow/test source references',aliases:['agent skill test','agent skills test','skill testing','تست اسکیل ایجنت'],domain:'MCP, Skills & Plugins',category:null,terms:['planning','testing','test','تست','بازبینی','review']},
  {id:'skills',label:'Agent-skill source references',aliases:['agent skills','ai skills','agent skill','اسکیل ایجنت','اسکیل های ایجنت','مهارت ایجنت','مهارت های ایجنت','اسکیل هوش مصنوعی'],category:null,terms:['agent skill','skill']},
  {id:'seo',label:'SEO & visibility research',aliases:['seo','سئو','سئوی سایت','بهینه سازی موتور جستجو'],category:'SEO & AI Visibility',terms:[]},
  {id:'backtest',label:'Historical trading & backtesting research',aliases:['backtesting','backtest','trading research','بک تست','بکتست','پژوهش ترید','بک تست ترید'],category:'Trading Research & Backtesting',terms:[]},
  {id:'fine-tune',label:'Fine-tuning source references',aliases:['fine tuning','finetuning','fine tune','تنظیم مجدد مدل','فاین تیون','فاین تیونینگ'],category:null,terms:['fine tuning','finetuning']},
  {id:'quantize',label:'Model quantization source references',aliases:['quantization','model quantization','کوانتیزه سازی مدل','کوانتیزه سازی','کوانتایز'],category:null,terms:['quantization','quantized']},
  {id:'evaluate',label:'Evaluation & observability references',aliases:['llm evaluation','agent evaluation','model evaluation','ارزیابی مدل','ارزیابی ایجنت','پایش مدل'],category:'Evaluation & Observability',terms:[]},
  {id:'vector',label:'Vector retrieval references',aliases:['semantic search','vector search','vector database','vector databases','دیتابیس برداری','پایگاه داده برداری','جستجوی برداری'],category:null,terms:['vector search','vector database','embedding oriented database','embedding based search','semantic search','retrieval and document processing','retrieval framework']},
  {id:'memory',label:'Agent memory source references',aliases:['agent memory','حافظه ایجنت','حافظه عامل'],category:'Agent Memory',terms:[]}
 ];
 function explicitIntent(query){
  const value=normalize(query);
  return intentRules.find(rule=>rule.aliases.some(alias=>normalize(alias)===value))||null;
 }
 function qualified(query){
  const raw=normalize(query);
  const lang=/(?:^| )(persian|farsi|فارسی)(?: |$)/u.test(raw);
  return {languageUnverified:lang};
 }
 function matches(x,query,intent=explicitIntent(query)){
  const raw=normalize(query), parts=raw.split(' ').filter(Boolean);
  if(!parts.length)return 0;
  const key=x.key??normalize([x.name,x.description,x.category,x.id].join(' '));
  const source=normalize([x.name,x.description,x.id].join(' '));
  const lexical=parts.every(term=>key.includes(term));
  const name=normalize(x.name), ident=normalize(x.id);
  if(name===raw||ident===raw)return 100;
  if(intent){
   if(intent.domain&&!(Array.isArray(intent.domain)?intent.domain.includes(x.category):x.category===intent.domain)&&!lexical)return -1;
   const phraseMatch=intent.terms.some(phrase=>source.includes(normalize(phrase)));
   const categoryMatch=intent.category===x.category;
   // Category matches and literal descriptions are candidate evidence, not proof of support.
   if(!lexical&&!phraseMatch&&!categoryMatch)return -1;
   return (lexical?50:0)+(phraseMatch?20:0)+(categoryMatch?10:0)+(name.includes(raw)?5:0);
  }
  return lexical?(source.includes(raw)?60:30):-1;
 }
 function licenseValue(m){
  const s=m?.license_spdx;
  return typeof s==='string'&&/^[A-Za-z0-9.+-]{1,45}$/.test(s)&&!['UNKNOWN','NOASSERTION','NONE'].includes(s.toUpperCase())?s:'unknown';
 }
 function archiveValue(m){return m?.archived===true?'archived':m?.archived===false?'not_archived':'unknown'}
 function snapshotDate(m){const d=m?.checked_at;return typeof d==='string'&&/^\d{4}-\d{2}-\d{2}T[\d:.+-]+(?:Z)?$/.test(d)&&Number.isFinite(Date.parse(d))?d:'Unknown'}
 function evidence(m){
  const license=licenseValue(m), archive=archiveValue(m), date=snapshotDate(m);
  return 'Source link verified · Upstream SPDX metadata: '+(license==='unknown'?'Unknown':license)+' · Archive snapshot: '+(archive==='not_archived'?'Not archived':archive==='archived'?'Archived':'Unknown')+' · Metadata checked: '+date+' · Runtime / security: Not evaluated';
 }
 function select(rows,query,filters,metadata){
  const intent=explicitIntent(query);
  return rows.map(x=>({x,score:matches(x,query,intent)})).filter(({x,score})=>score>=0&&(!filters.category||x.category===filters.category)&&(!filters.license||licenseValue(metadata.get(x.id))===filters.license)&&(!filters.archive||archiveValue(metadata.get(x.id))===filters.archive))
  .sort((a,b)=>(filters.sort==='relevance'?b.score-a.score:filters.sort==='category'?a.x.category.localeCompare(b.x.category):0)||a.x.name.localeCompare(b.x.name,undefined,{sensitivity:'base'})).map(({x})=>x);
 }
 return {normalize,explicitIntent,qualified,matches,licenseValue,archiveValue,snapshotDate,evidence,select};
})();

export {AtlasSearch};
