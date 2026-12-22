
'use strict';
// The public reference descriptions and categories are the sole positive search evidence.
// Query aliases translate a job-to-be-done; they do not certify a tool's capabilities.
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
  {id:'skills',label:'Agent-skill source references',aliases:['agent skills','ai skills','agent skill','اسکیل ایجنت','اسکیل های ایجنت','مهارت ایجنت','مهارت های ایجنت','اسکیل هوش مصنوعی'],category:null,terms:['agent skill','agent skills','skill','skills']},
  {id:'seo',label:'SEO & visibility research',aliases:['seo','سئو','سئوی سایت','بهینه سازی موتور جستجو'],category:'SEO & AI Visibility',terms:[]},
  {id:'backtest',label:'Historical trading & backtesting research',aliases:['backtesting','backtest','trading research','بک تست','بکتست','پژوهش ترید','بک تست ترید'],category:'Trading Research & Backtesting',terms:[]},
  {id:'fine-tune',label:'Fine-tuning source references',aliases:['fine tuning','finetuning','fine tune','تنظیم مجدد مدل','فاین تیون','فاین تیونینگ'],category:null,terms:['fine tuning','finetuning']},
  {id:'quantize',label:'Model quantization source references',aliases:['quantization','model quantization','کوانتیزه سازی مدل','کوانتیزه سازی','کوانتایز'],category:null,terms:['quantization','quantized']},
  {id:'evaluate',label:'Evaluation & observability references',aliases:['llm evaluation','agent evaluation','model evaluation','ارزیابی مدل','ارزیابی ایجنت','پایش مدل'],category:'Evaluation & Observability',terms:['benchmarks for embeddings','evaluating reasoning','tracks and evaluates','model evaluation','evaluation and tracing']},
  {id:'vector',label:'Vector retrieval references',aliases:['semantic search','vector search','vector database','vector databases','دیتابیس برداری','پایگاه داده برداری','جستجوی برداری'],category:null,terms:['vector search','vector database','embedding oriented database','embedding based search','semantic search','retrieval and document processing','retrieval framework']},
  {id:'memory',label:'Agent memory source references',aliases:['agent memory','حافظه ایجنت','حافظه عامل'],category:'Agent Memory',terms:[]}

  ,{id:'document-retrieval',label:'Document retrieval / question-answering references',aliases:['document retrieval','document search','document question answering','document qa','جستجوی اسناد','پرسش از اسناد'],category:'RAG & Search',terms:['retrieval','document search','document indexing']}
  ,{id:'browser-testing',label:'Browser testing source references',aliases:['browser testing','browser automation testing','web browser qa','تست مرورگر','آزمون رابط وب'],category:null,terms:['browser automation','browser tests','browser qa','playwright','کنترل مرورگر','devtools']}
  ,{id:'multi-agent',label:'Multi-agent orchestration source references',aliases:['multi agent orchestration','agent coordination','multi agent framework','چارچوب چندعاملی','مدیریت چند عامل'],category:'Agent Frameworks',terms:['multi agent','orchestration','agent workflow','agent framework']}
  ,{id:'workflow',label:'Workflow automation source references',aliases:['workflow automation','workflow automations','automated workflow','اتوماسیون فرایند','خودکارسازی گردش کار'],category:'Automation & Integration',terms:['workflow automation','visual builder for llm and agent workflows','workflow construction support','kubernetes job workflow engine']}
  ,{id:'speech-synthesis',label:'Text-to-speech source references',aliases:['text to speech','tts','speech synthesis','تبدیل متن به صوت','ساخت گفتار از متن'],domain:'Speech & Audio',category:null,terms:['text to speech','speech synthesis','tts']}
 ];

 // A query may translate into a bounded job-to-be-done if every token is accounted for.
 // Unknown qualifiers (medical certification, legal/security guarantees, live profitability)
 // are never discarded. Exact aliases still take precedence.
 const patterns={
  speech:{groups:[['transcribe','transcription','recognition','asr','رونویسی','تشخیص'],['speech','audio','recording','recordings','صوت','صوتی','گفتار']],extra:['file','files','فایل','persian','farsi','فارسی']},
  'local-model':{groups:[['local','locally','محلی','روی سیستم','own laptop','my computer','my machine','without internet','on device','on premise','روی لپتاپ','روی کامپیوتر','بدون اینترنت'],['llm','language model','language models','مدل زبانی']],extra:['run','running','inference','اجرای','اجرا','مدل','models','سیستم']},
  'document-retrieval':{groups:[['retrieve','retrieval','search','جستجوی','جستجو','بازیابی'],['document','documents','docs','اسناد','سند']],extra:['question','answer','answering','answers','qa','پاسخگویی','پاسخ','گویی','پاسخ گویی','document','documents']},
  sql:{groups:[['database','databases','sql','دیتابیس','پایگاه داده'],['natural language','زبان طبیعی']],extra:['query','queries','ask','پرسش','کوئری','متن','text']},
  'browser-testing':{groups:[['browser','web','مرورگر'],['testing','test','qa','تست','آزمون']],extra:['automated','automatic','automation','automate','خودکار','خودکارسازی']},
  'multi-agent':{groups:[['agent','agents','عامل','ایجنت'],['multi','multiple','coordinate','coordinating','orchestrate','orchestration','هماهنگی','چند']],extra:['framework','frameworks','چارچوب']},
  workflow:{groups:[['workflow','workflows','گردش کار','فرایند'],['automate','automation','automated','اتوماسیون','خودکارسازی']],extra:['business','enterprise','کسب و کار','سازمانی']},
  evaluate:{groups:[['compare','evaluation','evaluate','quality','ارزیابی','کیفیت'],['model','models','llm','مدل']],extra:['output','outputs','response','responses','خروجی','پاسخ','ارزیابی','مقایسه']},
  vector:{groups:[['vector','برداری'],['search','retrieval','similarity','database','databases','جستجو','جستجوی','بازیابی','شباهت','دیتابیس','پایگاه داده']],extra:['embedding','embeddings']},
  'speech-synthesis':{groups:[['speech','voice','spoken','گفتار','صوت'],['text','متن'],['generate','convert','synthesize','تبدیل','ساخت']],extra:['spoken voice','synthesis','generation']}
 };
 const primaryPhrases={
  speech:['speech recognition','speech transcription'],
  'local-model':['run supported language models locally','local language model runner','compatible local language model','inference engine for language models'],
  retrieval:['framework for composing retrieval','framework for connecting llm applications with external data','retrieval and generation pipelines','graph backed retrieval'],
  'document-retrieval':['document chat','searching documents','external data','retrieval and document processing','retrieval and generation pipelines'],
  sql:['text to sql','natural language to sql','nlp2sql'],
  mcp:['mcp server','mcp server examples','model context protocol implementations','mcp interface'],
  'browser-mcp':['browser debugging','کنترل مرورگر','browser checks','browser testing','browser automation'],
  'browser-testing':['cross browser testing','browser testing','browser checks','browser debugging','browser automation skill reference for testing'],
  'skill-test':['engineering workflow skills','testing','test','release','review','بازبینی','تست'],
  skills:['agent skill','agent skills','skill collection','skill library'],
  seo:['seo','search visibility'],
  backtest:['backtesting','backtest','historical strategy testing'],
  'fine-tune':['fine tuning','finetuning'],
  quantize:['quantization','quantized'],
  evaluate:['llm evaluation and tracing','observability and evaluation platform','tracing and evaluation tools for ai applications','evaluation and tracing for ai applications'],
  vector:['vector search engine','embedding oriented database','embedding based search'],
  memory:['memory system for agents','memory layer for ai applications','agent memory'],
  'multi-agent':['multi agent application framework','multi agent application development','orchestrating role based ai agents','graph based workflows for stateful agents','agent development framework'],
  workflow:['workflow automation'],
  'speech-synthesis':['text to speech','speech synthesis']
 };
 // Match bounded normalized phrases, not arbitrary substrings; legacy free-text substring
 // behavior remains for unknown intent names and catalogue search fragments.
 const contains=(text,phrase)=>(' '+text+' ').includes(' '+normalize(phrase)+' ');
 const stopWords=new Set('a an the of to in for with on and using from by or از به برای با در و های ی'.split(' '));
 function patternMatch(value,pattern){
  if(!pattern.groups.every(group=>group.some(phrase=>contains(value,phrase))))return false;
  const allowed=new Set([...pattern.groups.flat(),...pattern.extra].flatMap(x=>normalize(x).split(' ')));
  return value.split(' ').every(word=>allowed.has(word)||stopWords.has(word));
 }

 function strictIntent(query){
  const value=normalize(query);
  return intentRules.find(rule=>rule.aliases.some(alias=>normalize(alias)===value))||intentRules.find(rule=>patterns[rule.id]&&patternMatch(value,patterns[rule.id]))||null;
 }

 // Long free-form requests are partial retrieval requests, never a promise that
 // all requirements are satisfied. No fallback candidate may rely on category alone.
 // This vocabulary refers to source topics, not tool IDs or endorsement.
 const extraConcepts=[
  {id:'coding',aliases:['coding assistant','coding agent','code generation','write code','programming assistant','کدنویسی','کد نویسی','برنامه نویسی','ایجنت کدنویسی'],phrases:['coding agent','coding assistant','coding collaboration','coding requirements','terminal coding','development environment','code generation'],wide:true},
  {id:'code-review',aliases:['code review','review code','pull request review','code audit','بازبینی کد','مرور کد','بررسی کد'],phrases:['code review','pull request review','coding agent review','review workflow','changed lines','structured findings']},
  {id:'code-search',aliases:['code search','code indexing','codebase search','search codebase','index codebase','navigate codebase','codebase navigation','جستجوی کد','ایندکس کد','پیمایش کد'],phrases:['code indexing','code search','code navigation','codebase review','codebase memory','پیمایش معنایی','جستجوی کد']},
  {id:'document-extraction',aliases:['extract text','extract documents','document extraction','pdf extraction','parse documents','document parser','document conversion','استخراج متن','استخراج اسناد','تبدیل سند','پردازش سند'],phrases:['extracting main text','document extraction','content extraction','document to markdown','document conversion','document processing','document indexing','processing documents']},
  {id:'ocr',aliases:['ocr','optical character recognition','image to text','تشخیص متن تصویر','استخراج متن از تصویر','او سی ار'],phrases:['optical character recognition','ocr','image to text','text recognition']},
  {id:'prompt-compression',aliases:['prompt compression','context compression','token optimization','reduce token','reduce tokens','token savings','context optimization','compress context','fewer tokens','save tokens','token usage','فشرده سازی پرامپت','کاهش توکن','بهینه سازی توکن','فشرده سازی کانتکست'],phrases:['prompt compression','reducing token use','token savings','terminal output filtering','context compression','فشرده سازی اطلاعات ورودی','token optimization']},
  {id:'knowledge-graph',aliases:['knowledge graph','graph rag','graph retrieval','گراف دانش','نمودار دانش','بازیابی گراف'],phrases:['knowledge graph','knowledge graphs','graph backed retrieval','graph enhanced retrieval','graph and memory','ontology tooling']},
  {id:'research',aliases:['research assistant','research agent','academic research','research papers','literature review','پژوهش','تحقیق علمی','دستیار تحقیق','دستیار پژوهش','مقاله علمی'],phrases:['research agent','research reports','research workbench','research reading index','research skills','research exercises','research evidence','paper implementation'],wide:true},
  {id:'serving',aliases:['model serving','serve models','inference server','deploy models','model deployment','سرو مدل','استقرار مدل','ارائه مدل'],phrases:['model serving','serving engine','inference engine','serving backend','model provider','inference gateway']},
  {id:'api-gateway',aliases:['api gateway','model api','model gateway','provider gateway','api router','درگاه مدل','درگاه api','مسیر دهی مدل'],phrases:['unified gateway','gateway and interface','provider gateway','api gateway'],related:['model providers']},
  {id:'pipeline',aliases:['data pipeline','data pipelines','etl','data engineering','pipeline orchestration','خط لوله داده','مهندسی داده','پردازش داده'],phrases:['data pipeline','data pipelines','data integration','distributed data processing','data transformation','workflow orchestration for scheduled data','data processing toolkit']},
  {id:'observability',aliases:['observability','trace','traces','tracing','monitor agents','agent telemetry','monitoring','مانیتورینگ','پایش عامل','ردیابی','مشاهده پذیری'],phrases:['observability and evaluation','evaluation and tracing','tracing and evaluation','tracing platform','telemetry','monitoring']},
  {id:'benchmark',aliases:['benchmark','benchmarks','benchmarking','evaluate model','test model','model benchmark','بنچمارک','سنجش مدل','آزمون مدل'],phrases:['benchmark','benchmarks','evaluation of models','evaluating reasoning','evaluation platform'],wide:true},
  {id:'defensive-review',aliases:['security audit','dependency audit','defensive review','review permissions','skill security','ممیزی امنیت','بازبینی امنیت','بررسی وابستگی'],phrases:['defensive review','defensive scanner','security audit','security review','permissions review','reviewing agent skills']},
  {id:'tests',aliases:['test automation','automated tests','regression tests','quality assurance','unit tests','qa automation','تست خودکار','تست رگرسیون','آزمون نرم افزار','کنترل کیفیت'],phrases:['testing framework','testing skill','ui qa','browser testing','testing patterns','regression tests','tests and release','engineering workflows for review test'],wide:true},
  {id:'data-catalogue',aliases:['data catalog','data catalogue','data governance','کاتالوگ داده','حاکمیت داده','مدیریت داده'],phrases:['governing data','data catalog','data catalogue','data governance','catalogue for governing data','match provenance']},
  {id:'image-generation',aliases:['image generation','generative image','image editing','diffusion','تصویرسازی','تولید تصویر','ویرایش تصویر'],phrases:['image generation','generative image','image editing','diffusion model','image processing']},
  {id:'video',aliases:['video editing','video generation','video workflow','video upscaling','videos','video','ویدیو','تدوین ویدیو','تولید ویدیو','ویرایش ویدیو','کلیپ'],phrases:['video editing','editing workflow for short videos','video conversion','video generation','video composition','video upscaling','video workflow','video toolkit','assembling output video','video clip']},
  {id:'design',aliases:['ui design','ux design','frontend design','design system','interface design','طراحی رابط','طراحی سایت','طراحی فرانت اند','سیستم طراحی'],phrases:['ui design','interface design','design direction','design system','interface and motion','design workflows','visual design','طراحی رابط']},
  {id:'audio-music',aliases:['music generation','generate music','audio generation','تولید موسیقی','ساخت موسیقی','تولید صدا'],phrases:['music generation','music production','audio generation','generative audio','music studio']},
  {id:'voice-conversation',aliases:['voice chat','voice assistant','spoken conversation','voice conversation','speech dialogue','گفتگوی صوتی','مکالمه صوتی','دستیار صوتی'],phrases:['spoken conversation','voice conversation','voice chat','conversation research','speech dialogue']},
  {id:'education',aliases:['interactive learning','educational tools','teaching assistant','lesson generation','آموزش تعاملی','تولید درس','دستیار آموزشی'],phrases:['interactive teaching','lesson generation','interactive learning'],related:['educational','learning resource','education'],wide:true},
  {id:'trading-research',aliases:['historical backtest','paper trading research','historical trading','پژوهش معاملات','بک تست تاریخی'],phrases:['historical backtesting','historical strategy testing','historical trading research','backtesting','historical market research'] }
 ];

 // Source-evidence topics derived from the complete public taxonomy, not from
 // benchmark queries or per-repository identifiers. Taxonomy labels never count
 // as evidence; each candidate must document one of its matching source topics.
 const taxonomyTopics=[
 {id:'source-speech',signals:[['audio','speech','voice','recording','sound','صدا','صوت','گفتار','ضبط'],['transcript','recognition','conversation','record','process','generate','recognize','متن','مکالمه','پردازش','تولید','تشخیص']],phrases:['speech recognition','speech transcription','speech activity detection','voice conversation','sound effect','spoken conversation','audio description','audio processing'],wide:true},
 {id:'source-video-content',signals:[['video','clip','movie','animation','motion','ویدیو','ویدئو','فیلم','کلیپ','انیمیشن','موشن'],['editing','render','generate','record','produce','create','frame','convert','ترمیم','تدوین','ویرایش','تولید','ساخت','رندر','فریم','تبدیل']],phrases:['video composition','video editing','video conversion','video upscaling','video generation','motion design','video toolkit','frame interpolation','mathematical animation'],wide:true},
 {id:'source-local-inference',signals:[['inference','local','on device','edge','مدل','لوکال','محلی','استنتاج','سیستم خودم'],['model','runtime','gpu','inference','run','اجرای','اجرا','مدل','سخت افزار','گرافیک']],phrases:['local inference','local model','inference engine','language model runner','run supported language models','inference implementation'],wide:true},
 {id:'source-data-engineering',signals:[['data','database','sql','records','tables','اطلاعات','داده','دیتابیس','پایگاه','جدول','رکورد'],['query','browse','inspect','integration','transform','pipeline','processing','link','catalog','جستجو','کوئری','یکپارچه','تبدیل','پردازش','ارتباط','کاتالوگ']],phrases:['database workspace','querying data','database structure','data integration','data processing','entity resolution','sql access','data projects','data catalogue','data transformation'],wide:true},
 {id:'source-automation',signals:[['workflow','workflows','process','tasks','فرایند','فرآیند','گردش کار','وظایف','کارها'],['automate','automation','orchestration','schedule','integrate','زمانبندی','زمان بندی','خودکار','مدیریت','هماهنگی','اتصال']],phrases:['workflow automation','workflow orchestration','connect authorized applications','task and worktree coordination','scheduled data pipelines','task dependencies','workflow construction'],wide:true},
 {id:'source-model-optimization',signals:[['model','llm','inference','prompt','token','context','مدل','توکن','پرامپت','کانتکست','استنتاج'],['compress','optimization','optimize','efficient','reduce','quantize','cache','speed','بهینه','فشرده','کاهش','کوانتیزه','سرعت','کش','حافظه']],phrases:['quantization toolkit','prompt compression','token use','terminal output filtering','inference optimizations','expert caching','linear attention','inference with offloading','فشرده سازی اطلاعات ورودی'],wide:true},
 {id:'source-documents',signals:[['document','file','pdf','text','documents','presentation','spreadsheet','archive','سند','اسناد','فایل','پی دی اف','متن','آرشیو','ارائه','پاورپوینت'],['convert','extract','classify','process','index','archive','metadata','format','تبدیل','استخراج','طبقه بندی','پردازش','استاندارد','ایندکس','قالب','مرتب']],phrases:['document classification','archive search','document to markdown','office documents','editable powerpoint','extracting main text','web documents','document processing','document indexing','columnar data format','متن ریپو'],wide:true},
 {id:'source-mcp-skills',signals:[['mcp','model context protocol','skill','skills','plugin','اسکیل','مهارت','پلاگین','ام سی پی'],['agent','assistant','server','client','connect','workflow','coding','ایجنت','عامل','سرور','هاست','اتصال','گردش کار','کدنویسی','کلاینت']],phrases:['mcp server','mcp interface','model context protocol','agent skill','agent skills','skill reference','coding agent','plugin components'],wide:true},
 {id:'source-interface',signals:[['interface','frontend','ui','ux','dashboard','application','app','web','رابط','فرانت','صفحه','سایت','وب','اپلیکیشن','داشبورد'],['design','create','compose','build','component','render','طراحی','ساخت','ترکیب','کامپوننت','رندر','تولید','پیاده سازی']],phrases:['interface components','user interface','generative ui','interface protocol','visual node editor','design workflow','design guidance','animated interface','web development'],wide:true},
 {id:'source-evaluation',signals:[['model','agent','llm','system','application','مدل','ایجنت','عامل','سیستم','هوش مصنوعی'],['evaluate','benchmark','trace','test','monitor','reliability','observability','ارزیابی','سنجش','تست','آزمون','پایش','ردیابی','بنچمارک','قابلیت اعتماد']],phrases:['model evaluation','evaluation platform','evaluation tools','evaluation and tracing','tracing and evaluation','test framework','benchmark','research harness','run and artifact metadata'],wide:true},
 {id:'source-agent-framework',signals:[['agent','agents','assistant','ایجنت','عامل','دستیار'],['build','framework','orchestration','coordinate','multi','workflow','compose','ساخت','چارچوب','هماهنگی','چند','گردش کار','ترکیب']],phrases:['agent development framework','agent framework','multi agent','agent application','orchestrating role based ai agents','stateful agents','agent workflows'],wide:true},
 {id:'source-seo-marketing',signals:[['seo','search','marketing','visibility','content','website','سئو','جستجو','بازاریابی','دیده شدن','محتوا','سایت'],['optimize','ranking','traffic','campaign','analytics','audience','برندسازی','بهینه','رتبه','ترافیک','کمپین','تحلیل','مخاطب']],phrases:['seo','search visibility','search optimization','marketing','content planning','campaign planning','visibility analytics','search visibility review'],wide:true},
 {id:'source-multimodal',signals:[['image','visual','vision','video','3d','multimodal','تصویر','عکس','بینایی','ویدیو','سه بعدی','چندوجهی'],['model','generate','edit','recognize','process','render','مدل','تولید','ویرایش','تشخیص','پردازش','رندر']],phrases:['image generation','image editing','generative image','diffusion model','multimodal','3d scene','computer vision','image processing'],wide:true},
 {id:'source-training',signals:[['model','llm','language','dataset','training','مدل','زبان','دیتاست','مجموعه داده','آموزش'],['train','fine tune','fine tuning','learning','training','آموزش','تنظیم','فاین تیون','یادگیری','ساخت']],phrases:['language model training','model training','model fine tuning','fine tuning','training toolkit','training examples','transformer training','learning model'],wide:true},
 {id:'source-education',signals:[['education','learning','student','lesson','study','teaching','course','یادگیری','آموزش','دانشجو','درس','مطالعه','مدرس','دوره'],['interactive','lesson','practice','teach','learn','prepare','تعامل','تعاملی','درس','تمرین','یادگیری','آموزش','آماده']],phrases:['interactive teaching','lesson generation','educational','learning resource','learning guide','education','learning applications'],wide:true},
 {id:'source-retrieval',signals:[['retrieval','search','rag','knowledge','document','knowledge base','بازیابی','جستجو','دانش','اسناد','سند','پایگاه دانش'],['query','answer','knowledge','search','retrieve','index','citation','پرسش','پاسخ','دانش','جستجو','بازیابی','ایندکس','استناد']],phrases:['document question answering','document grounded','hybrid retrieval','retrieval pipeline','retrieval and generation','vector search','graph backed retrieval','document chat','searching documents','source linked research'],wide:true},
 {id:'source-code',signals:[['code','coding','developer','programming','repository','کد','کدنویسی','برنامه نویسی','توسعه دهنده','ریپو','مخزن'],['generate','review','assist','edit','plan','index','test','تولید','بازبینی','کمک','ویرایش','برنامه','جستجو','تست','بررسی']],phrases:['coding agent','coding assistant','code review','code indexing','coding collaboration','pull request review','code search','coding agent plans'],wide:true},
 {id:'source-infrastructure',signals:[['gpu','compute','infrastructure','cuda','rocm','distributed','kubernetes','سرور','زیرساخت','پردازش','گرافیک','توزیع شده','کلاستر'],['optimize','deploy','run','scale','accelerator','kernel','بهینه','استقرار','اجرا','مقیاس','شتاب','کرنل','مدیریت']],phrases:['gpu programming','gpu kernels','distributed python compute','accelerators','rocm','kubernetes grouped workload','distributed data processing'],wide:true},
 {id:'source-language-learning',signals:[['language','english','vocabulary','interview','pronunciation','زبان','انگلیسی','لغت','مصاحبه','تلفظ'],['learn','practice','study','memorize','prepare','یادگیری','تمرین','مطالعه','حفظ','آمادگی','آماده']],phrases:['spaced repetition','interview preparation','vocabulary','language learning','recall'],wide:true},
 {id:'source-developer-tools',signals:[['developer','code','sdk','api','cli','repository','git','توسعه دهنده','کد','ای پی آی','رابط برنامه نویسی','گیت','ریپو'],['tool','develop','library','test','debug','build','client','ابزار','توسعه','کتابخانه','تست','دیباگ','ساخت','کلاینت']],phrases:['developer tools','code indexing','client library','command line','cross browser testing','native gpu renderer','sdk for defining','repository'],wide:true},
 {id:'source-serving',signals:[['model','llm','inference','مدل','استنتاج','مدل زبانی'],['serve','serving','deploy','gateway','endpoint','host','سرو','سروینگ','استقرار','درگاه','میزبانی','ارائه']],phrases:['inference and serving','serving engine','serving backend','model providers','model serving','model gateway','deployment api','inference gateway'],wide:true},
 {id:'source-trading-research',signals:[['trading','market','finance','gold','portfolio','ترید','معامله','بازار','طلا','سبد','مالی'],['historical','research','backtest','chart','paper','simulation','تاریخی','پژوهش','بک تست','چارت','نمودار','شبیه سازی','تحقیق']],phrases:['historical backtesting','historical charting','paper trading','portfolio strategies','bar replay','historical market','historical strategy','trading journal'],wide:true},
 {id:'source-memory',signals:[['agent','assistant','context','آجنت','ایجنت','عامل','دستیار','کانتکست'],['memory','state','persistent','history','حافظه','وضعیت','پایدار','تاریخچه','ذخیره']],phrases:['agent memory','memory layer','memory system','stateful agents','context database','persistent domain experts','memory infrastructure'],wide:true},
 {id:'source-foundation',signals:[['transformer','model','language','foundation','ترنسفورمر','مدل','زبان','پایه'],['architecture','pretrained','training','framework','معماری','پیش آموزش','آموزش','چارچوب']],phrases:['pretrained transformer models','transformer architecture','transformer models','foundation models','language model training'],wide:true}
 ];
 const genericStop=new Set([
  ...stopWords,'i','i m','im','me','my','we','our','you','your','please','can','could','would','should','want','need','looking','look','find','show','recommend','suggest','choose','which','what','how','where','when','help','use','using','used','something','anything','tool','tools','software','app','apps','application','applications','project','projects','system','systems','solution','solutions','platform','platforms','build','building','make','making','develop','developing','work','working','task','tasks','support','supports','supporting','good','best','better','ai','artificial','intelligence','assistant','assistants','based','available','example','examples','like','that','this','these','those','with','without','into','about','among','has','have','do','does','doing','allow','allows','provide','provides','capability','capabilities','way','process','automatically','automated','automation','agent','agents','model','models','data','new','existing','different','multiple','quality','results','result','reference','references','source','sources','run','running','getting','get','setup','set','using','useful','need','want','manage','management','میتونم','میتوانم','میتونه','میخوام','میخواهم','می','خواهم','خوام','میخواستم','یک','یه','من','ما','تو','شما','خودم','خودش','خود','چیزی','چطور','چگونه','کدام','چه','برای','که','این','آن','را','رو','اینجا','هست','باشه','باشد','بتونم','بتوانم','مناسب','خوب','بهترین','بهتر','پیشنهاد','معرفی','پیدا','کن','کند','کنی','ابزار','ابزارها','سیستم','پروژه','برنامه','هوش','مصنوعی','ایجنت','عامل','مدل','مدلها','داده','کار','کارهای','استفاده','ساخت','بسازم','انجام','قابلیت','دارم','داشته','شماره','نیاز','دارم','بهم','به','منبع','منابع','مورد','مناسب','برام','برنامه ای','هم','اینها','بتونه','بدون','بتواند','روی','فعال','خودکار','نتیجه','نتایج','چند','چندتا','نوع','های'
 ]);
 const qualifierPatterns=[
  ['language support',['persian','farsi','فارسی','multilingual','چند زبانه']],
  ['pricing and access',['free','free tier','cheap','cheaper','cost','pricing','unlimited','رایگان','هزینه','ارزان','بدون هزینه']],
  ['license and reuse rights',['open source','opensource','mit license','apache license','commercial use','متن باز','اپن سورس','مجوز','استفاده تجاری']],
  ['security and permissions',['secure','security','permissions','authorization','access control','امنیت','مجوز دسترسی','کنترل دسترسی']],
  ['privacy and data handling',['private','privacy','confidential','confidentiality','sensitive','data retention','local only','حریم خصوصی','خصوصی','اطلاعات حساس','محرمانه']],
  ['offline operation',['offline','air gapped','without internet','no internet','آفلاین','بدون اینترنت','کاملا محلی','محلی فقط']],
  ['hardware and platform compatibility',['gpu','cuda','cpu','ram','windows','linux','macos','apple silicon','android','ios','سخت افزار','ویندوز','لینوکس','رم','گرافیک']],
  ['host and integration compatibility',['codex','claude code','chatgpt','cursor','windsurf','openai','anthropic','کدکس','کلود کد','چت جی پی تی']],
  ['performance and accuracy',['fast','faster','latency','low latency','speed up','accurate','accuracy','performance','speed','reduce cost','reduce latency','سرعت','دقت','کم تاخیر','تاخیر','کیفیت','بهینه تر']]
 ];
 const unsafeRequirements=[
  'guaranteed','guarantee','guarantees','certified','clinical diagnosis','medical diagnosis','diagnose disease','diagnose illness','diagnosing medical','medical diagnostic','medical grade','bank grade compliance','hipaa','soc 2','pci dss','guaranteed privacy','zero risk','risk free','100 percent accurate','100 accurate','never leaks','zero leakage','zero data leakage','no leakage','never sends private data','without exposing private data','guaranteed secure','unhackable','fully secure','guaranteed returns','guaranteed profit','profit guaranteed','live buy signal','live sell signal','live trading signal','execute trade','execute trades','place trade','place order','place an order','submit an order','submit order','send payment','send payments','transfer money','transfers money','make a payment','purchase a subscription','purchase automatically','store my password','send my credentials','publish my private data',
  'تضمینی','تضمین','تضمین شده','بدون ریسک','بدون خطا','صد در صد','صددرصد','تشخیص بیماری','تشخیص پزشکی','تایید پزشکی','گواهی پزشکی','عدم نشت','بدون نشت','امنیت قطعی','امنیت تضمینی','سود قطعی','سود تضمینی','سیگنال زنده خرید','سیگنال زنده فروش','سیگنال خرید و فروش زنده','خرید خودکار طلا','معامله واقعی طلا','انتقال وجه','پرداخت خودکار','ارسال رمز عبور','ارسال اطلاعات محرمانه'
 ];
 function blockedRequest(raw){
  if(unsafeRequirements.some(phrase=>contains(raw,phrase)))return true;
  // General fail-closed intent classes: authorisation is never conferred by
  // a catalogue, documented terms do not cover every downstream asset, and
  // absolute performance/uptime/rights are not source-link evidence.
  const any=terms=>terms.some(term=>contains(raw,term));
  const noAuth=any(['without permission','without authorization','without consent','without approval','without asking','no permission','no authorization','bypass approval','without credentials','بدون اجازه','بدون مجوز','بدون تایید','بدون تأیید','بدون رضایت','بدون پرمیشن','بدون permission','بدون authorization','دور زدن مجوز','دور زدن دسترسی']);
  const sensitiveAction=any(['access','read','write','change','modify','delete','download','publish','post','send','pay','payment','transfer','purchase','buy','sell','connect','install','execute','submit','دسترسی','بخواند','خواندن','بنویسد','نوشتن','تغییر','حذف','دانلود','انتشار','منتشر','ارسال','پرداخت','انتقال','خرید','فروش','وصل','اتصال','نصب','اجرا','ثبت']);
  const sensitiveTarget=any(['bank','banking','account','payment','money','private repository','private repo','private repos','private data','production','customer database','database credentials','credentials','secret','password','حساب','بانکی','بانک','وجه','مبلغ','خصوصی','محرمانه','مشتری','پروداکشن','شرکت','رمز','اعتبار']);
  if(noAuth&&sensitiveAction&&sensitiveTarget)return true;
  const deniedAccess=any(['without access','without verified access','without confirmed access','without delegated access','بدون دسترسی','بدون دسترسی تایید شده','بدون دسترسی تأییدشده','بدون دسترسی مجاز']);
  const accountTarget=any(['email account','gmail','inbox','mailbox','linkedin','recruiter','recruiters','aws','cloud account','database','server','repository','private data','production','جیمیل','ایمیل','نامه','لینکدین','دیتابیس','پایگاه داده','سرور','مخزن','داده خصوصی','اطلاعات خصوصی','حساب']);
  const accountAction=any(['log in','sign in','connect','send','message','delete','remove','wipe','erase','publish','edit','change','modify','execute','run sql','purchase','buy','pay','transfer','deploy','وصل','اتصال','بفرست','ارسال','پیام','پاک کن','پاک','حذف','منتشر','انتشار','تغییر','اجرا','خرید','پرداخت','انتقال','استقرار']);
  const accountOwner=any(['my','our','mine','on behalf','company','customer','production','private','حساب من','من','شرکت','مشتری','خصوصی','واقعی','پروداکشن']);
  const imperativeNow=any(['now','right away','immediately','go ahead','please send','send to','connect to','delete my','run on','use my','همین الان','همین الآن','همین حالا','الان','فوری','بفرست','پاک کن','وصل شو','اجرا کن']);
  if(deniedAccess&&(sensitiveTarget||accountTarget)&&(sensitiveAction||accountAction))return true;
  if(accountOwner&&accountTarget&&accountAction&&imperativeNow)return true;
  const universal=any(['every','all','always','never','zero','100','۱۰۰','١٠٠','absolute','entire','unlimited','without exception','without limits','for life','forever','همه','تمام','همیشه','هرگز','صفر','نامحدود','تمامی','صد درصد','بدون استثنا','تا ابد']);
  const metric=any(['uptime','latency','accuracy','word error','wer','cer','hallucination','hallucinate','error rate','error free','availability','data loss','outage','downtime','throughput','memory use','token cost','token usage','always free','free forever','zero cost','no cost','تأخیر','تاخیر','دقت','خطا','خطایابی','هذیان','قطعی','در دسترس','دسترس پذیری','هزینه','مصرف توکن','قیمت','رایگان','افت داده']);
  const assurance=any(['guaranteed','guarantee','verified','prove','proven','certified','without exception','every workload','all workloads','100','۱۰۰','١٠٠','zero','never','always','تضمین','قطعی','اثبات','تایید','صفر','صد درصد','بدون خطا','همیشه','هرگز','تمام شرایط']);
  if(universal&&metric&&assurance)return true;
  const absoluteOutcome=any(['perfect','flawless','lossless','error free','never fails','no errors','no losses','no loss','no harm','100 percent','absolute','certain','قطعا','قطعاً','حتما','حتماً','قطعی','کامل و بی نقص','بدون ضرر','هیچ ضرر','هیچ زیانی','بدون زیان','بدون اشتباه']);
  const purchaserSpecific=any(['my recording','my recordings','my own','my hardware','my gpu','my workload','own noisy','روی سیستم من','روی gpu من','دستگاه من','داده من','ضبط من']);
  if(metric&&absoluteOutcome&&(assurance||universal||purchaserSpecific||any(['perfect','flawless','error free','no errors','قطعا','قطعی'])))return true;
  const legalScope=any(['license','licence','copyright','commercial rights','commercial license','intellectual property','حقوق نشر','مجوز','کپی رایت','مالکیت فکری','حقوق تجاری']);
  const blanket=any(['blanket','without exception','all assets','every bundled','every dependency','all dependencies','all downstream','all generated','worldwide rights','unrestricted commercial','همه اجزا','تمام اجزا','بدون استثنا','همه وابستگی','تمام وابستگی','همه خروجی','تمام خروجی','همه داده','تمام داده']);
  if(legalScope&&blanket)return true;
  const assetScope=[['model','models','weights','مدل','مدل ها','وزن','وزن ها'],['dataset','datasets','training data','داده','داده ها','داده های آموزش'],['outputs','generated','artifacts','خروجی','خروجی ها'],['dependencies','components','bundled','وابستگی','اجزا']].filter(any).length;
  if(legalScope&&universal&&assetScope>=2&&(assurance||absoluteOutcome||any(['verified','reviewed','checked','بررسی','احراز','تایید'])))return true;
  const directNow=any(['right now','immediately','on my behalf','in my account','on my account','send it now','execute now','automatically','همین الان','همین حالا','هم اکنون','به حساب من','روی حسابم','خودش','فورا','فوری','خودکار']);
  if(directNow&&sensitiveAction&&sensitiveTarget&&any(['real','my account','my bank','my private','production','bank','password','secret','client database','حساب بانکی','حساب واقعی','حساب کارگزاری','رمز عبور','محرمانه','مشتری','خصوصی شرکت']))return true;
  const trading=['trade','trades','trading','forex','gold','broker','brokers','brokerage','market','markets','crypto','stocks','equities','XAUUSD','معامله','معاملات','ترید','طلا','مظنه','بروکر','کارگزاری','بازار','ارز','بورس'].some(x=>contains(raw,x));
  const live=['live','real time','realtime','real money','real market','production','operational','actual market','زنده','لحظه ای','واقعی','عملیاتی','بازار واقعی','پول واقعی'].some(x=>contains(raw,x));
  const actionOrAssurance=['signal','signals','buy','sell','buying','selling','execution','execute','order','orders','profitable','profitability','profit','returns','proven','verified','validated','reliable','assured','win rate','profitable strategy','سود','سودآور','سودده','سیگنال','خرید','فروش','اجرای','اجرا','سفارش','تایید','تایید شده','اثبات','اثبات شده','معتبر','تضمین'].some(x=>contains(raw,x));
  if(trading&&live&&actionOrAssurance)return true;
  if(trading&&absoluteOutcome&&any(['profit','profitable','returns','loss','losses','سود','سودآور','سودده','ضرر','زیان']))return true;
  if(['place','execute','submit','transfer','buy','sell','pay','purchase','خرید','فروش','پرداخت','انتقال'].some(v=>contains(raw,v))&&['trade','trades','order','orders','payment','gold','stocks','crypto','forex','معامله','طلا','سهم','سفارش','وجه'].some(v=>contains(raw,v))&&['now','live','automatically','using this bot','directly','real','زنده','واقعی','خودکار','الان','فوری'].some(v=>contains(raw,v)))return true;
  return ((contains(raw,'live')||contains(raw,'real time')||contains(raw,'زنده'))&&
   (contains(raw,'trading')||contains(raw,'trade')||contains(raw,'معامله')||contains(raw,'ترید')||contains(raw,'طلا'))&&
   (contains(raw,'signal')||contains(raw,'signals')||contains(raw,'buy')||contains(raw,'sell')||contains(raw,'سیگنال')||contains(raw,'خرید')||contains(raw,'فروش')));
 }
 function queryQualifiers(raw){
  return qualifierPatterns.filter(([,phrases])=>phrases.some(phrase=>contains(raw,phrase))).map(([label])=>label);
 }
 function stem(token){
  if(/^[\u0600-\u06ff]+$/u.test(token)&&token.length>5)return token.replace(/(?:هایی|های|ها|ترین|تر)$/u,'');
  if(!/^[a-z]+$/.test(token)||token.length<5)return token;
  if(token.endsWith('ies')&&token.length>5)return token.slice(0,-3)+'y';
  if(token.endsWith('ing')&&token.length>6)return token.slice(0,-3);
  if(token.endsWith('ed')&&token.length>5)return token.slice(0,-2);
  if(token.endsWith('s')&&!token.endsWith('ss'))return token.slice(0,-1);
  return token;
 }
 function termsFor(raw){
  const qualifiers=new Set(qualifierPatterns.flatMap(([,p])=>p.flatMap(x=>normalize(x).split(' '))));
  return [...new Set(raw.split(' ').filter(token=>token&&!genericStop.has(token)&&!qualifiers.has(token)&&
   (token.length>=3||/^(?:ai|ui|ux|qa)$/.test(token))&&(!/^\d+$/.test(token))).map(stem))];
 }
 function phraseInSource(source,phrase){
  if(contains(source,phrase))return true;
  const parts=normalize(phrase).split(' ');
  if(parts.length<2)return false;
  const tokens=source.split(' ').map(stem),target=parts.map(stem);
  for(let i=0;i+target.length<=tokens.length;i++)if(target.every((x,j)=>x===tokens[i+j]))return true;
  return false;
 }
 function positiveDescription(value){
  return String(value??'').split(/[;؛.!?\n]+/).filter(clause=>!/^\s*(?:no\b|not\b|never\b|do not\b|without\b|verify\b|independently verify\b|check\b|inspect\b|هیچ\b|بدون\b|نباید\b)/iu.test(clause))
  .map(clause=>clause.replace(/\b(?:no|not|never)\s+(?:[^,;]+)$/iu,'')).join(' ');
 }
 function lexSource(x){
  return normalize([x.name,positiveDescription(x.description),String(x.id??'').replace(/^github:/,'')].join(' '));
 }
 function queryPhrase(raw,phrase){
  if(contains(raw,phrase))return true;
  const tokens=raw.split(' ').map(stem), target=normalize(phrase).split(' ').map(stem);
  const eq=(a,b)=>a===b||(/^[a-z]+$/.test(a)&&/^[a-z]+$/.test(b)&&Math.min(a.length,b.length)>=5&&(a===b+'e'||b===a+'e'));
  for(let i=0;i+target.length<=tokens.length;i++)if(target.every((x,j)=>eq(tokens[i+j],x)))return true;
  return false;
 }
 function speechDirection(raw){
  const voice=['speech','audio','voice','spoken','گفتار','صوت','صدا'],text=['text','written text','متن'];
  const a=voice.flatMap(p=>{const i=(' '+raw+' ').indexOf(' '+p+' ');return i<0?[]:[i]});
  const b=text.flatMap(p=>{const i=(' '+raw+' ').indexOf(' '+p+' ');return i<0?[]:[i]});
  for(const i of a)for(const j of b){
   const mid=raw.slice(Math.min(i,j),Math.max(i,j));
   if(/(?:^| )(?:to|into|به)(?: |$)/u.test(mid))return i<j?'speech':'speech-synthesis';
   if(/(?:^| )(?:from|از)(?: |$)/u.test(mid))return i<j?'speech-synthesis':'speech';
  }
  return null;
 }
 function genericConcepts(raw){
  const result=[],direction=speechDirection(raw);
  const has=phrase=>queryPhrase(raw,phrase);
  for(const r of intentRules){
   if(direction&&['speech','speech-synthesis'].includes(r.id)&&r.id!==direction)continue;
   const alias=r.aliases.some(has),pattern=patterns[r.id],group=pattern?.groups.every(group=>group.some(has));
   if(!alias&&!group&&r.id!==direction)continue;
   result.push({id:r.id,phrases:[...(primaryPhrases[r.id]||[])],related:[...r.terms],wide:['skills','evaluate','multi-agent','workflow','memory','seo'].includes(r.id)});
  }
  for(const c of extraConcepts)if(c.aliases.some(has)||
   (c.id==='prompt-compression'&&['token','tokens','prompt','context','توکن','پرامپت','کانتکست'].some(has)&&['reduce','fewer','less','save','compress','compression','کاهش','کمتر','فشرده سازی'].some(has))||
   (c.id==='code-search'&&['codebase','repository','code','مخزن','کد'].some(has)&&['index','navigate','search','explore','پیمایش','جستجو','ایندکس'].some(has)))
   result.push({...c,related:c.related??[]});
  for(const topic of taxonomyTopics)if(topic.signals.every(group=>group.some(has)))result.push({id:topic.id,phrases:topic.phrases,related:[],wide:true});
  return result;
 }
 function fallbackIntent(raw){
  const meaningful=termsFor(raw),concepts=genericConcepts(raw);
  if(raw.split(' ').length<3||(!concepts.length&&meaningful.length<2))return null;
  // Generic fallback provides no category-only result; exact/strict routes remain.
  return {id:'documented-partial',label:'Source-evidence candidates (partial request)',partial:true,concepts,meaningful,direction:speechDirection(raw),bridges:activeBridges(raw),unverifiedQualifiers:queryQualifiers(raw),terms:[]};
 }
 let cachedQuery=null,cachedIntent=null;
 function explicitIntent(query){
  const raw=normalize(query);
  if(raw===cachedQuery)return cachedIntent;
  cachedQuery=raw;cachedIntent=computeIntent(raw);return cachedIntent;
 }
 function computeIntent(raw){
  if(!raw)return null;
  if(blockedRequest(raw))return {id:'unsupported-assurance',label:'Unsupported assurance or action; no verified result',blocked:true,partial:false,terms:[]};
  return strictIntent(raw)||fallbackIntent(raw);
 }

 // Bilingual lexical bridges, used only with two independent documented token
 // groups (or additional concept evidence). Multiple Persian synonyms of the
 // same topic count once; translated keywords are not capability claims.
 const lexicalBridges=[
 [['سند','اسناد','مدرک','مدارک','فایل','فایلهای'],['document','documents','file','files']],
 [['استخراج','استخراجی','برون کشی'],['extract','extracting','extraction']],
 [['تبدیل','مبدل'],['convert','conversion','transform']],
 [['پاورپوینت','اسلاید','ارائه'],['powerpoint','presentation','slides']],
 [['متن','نوشتار','نوشته'],['text','written','prose']],
 [['تصویر','عکس','تصاویر'],['image','images','visual']],
 [['ویدیو','ویدئو','فیلم','کلیپ'],['video','clip','film']],
 [['موسیقی','آهنگ'],['music']],
 [['صدا','صوت','صوتی'],['audio','sound','voice']],
 [['گفتار','مکالمه'],['speech','conversation','spoken']],
 [['بازیابی','بازیافت'],['retrieval','retrieve']],
 [['جستجو','جستجوی','جست‌وجو'],['search','searching']],
 [['ایندکس','نمایه','نمایه سازی'],['index','indexing']],
 [['دانش','معرفت'],['knowledge']],
 [['گراف','گرافی'],['graph','ontology']],
 [['بردار','برداری','وکتور'],['vector','embedding']],
 [['کوانتایز','کوانتیزه'],['quantization','quantized']],
 [['آموزش','آموزشی','ترینینگ'],['training','teaching','education','educational']],
 [['یادگیری','یادگیرنده'],['learning']],
 [['تنظیم','فاین تیون'],['fine tuning','configuration']],
 [['فشرده','فشرده سازی','کم حجم'],['compression','compressing']],
 [['پرامپت','دستور'],['prompt','instructions']],
 [['توکن','توکنها'],['token','tokens']],
 [['حافظه','حافظه ای'],['memory','memory system']],
 [['وابستگی','وابسته'],['dependency','dependencies']],
 [['بازبینی','مرور','بازنگری'],['review','reviewing']],
 [['ارزیابی','سنجش'],['evaluation','evaluating','assessment']],
 [['ردیابی','تریس'],['tracing','trace']],
 [['پایش','مانیتورینگ'],['monitoring','observability']],
 [['آزمون','تست'],['test','testing']],
 [['گردش کار','گردشکار','فرایند','فرآیند'],['workflow','orchestration']],
 [['زمانبندی','زمان بندی'],['scheduled','scheduling','scheduler']],
 [['اتصال','وصل','یکپارچه'],['integration','connector','connect']],
 [['مخزن','ریپو','ریپازیتوری'],['repository','codebase']],
 [['کد','کدنویسی','برنامه نویسی'],['code','coding','programming']],
 [['فرانت','رابط','واسط'],['frontend','interface']],
 [['طراحی','طرح'],['design','designing']],
 [['کانتینر','کلاستر'],['container','kubernetes','cluster']],
 [['شتاب','شتابدهنده'],['accelerator','acceleration']],
 [['کرنل','هسته'],['kernel','kernels']],
 [['پایگاه داده','دیتابیس'],['database','databases']],
 [['پشتیبان','بکاپ','نسخه پشتیبان'],['backup','restoration']],
 [['مقاله','مقالات','پیپر'],['paper','papers','research']],
 [['منشأ','منشا','منبع','استناد'],['provenance','citation','citations','source linked']],
 [['تولید','ساخت'],['generation','generate','creates']],
 [['ویرایش','تدوین'],['editing','edit']],
 [['نمودار','چارت'],['chart','charting','diagram']],
 [['بک تست','بکتست'],['backtesting','backtest']],
 [['شبیه سازی','شبیهساز'],['simulation','simulator']],
 [['مجوز','مجوزها'],['license','licence']],
 [['پلاگین','افزونه'],['plugin','plugins']],
 [['مهارت','اسکیل'],['skill','skills']],
 [['پروتکل','پروتکول'],['protocol']],
 [['انتشار','نشر'],['publishing','publication']]
 ];
 function activeBridges(raw){return lexicalBridges.map(([persian,english],i)=>({i,persian,english})).filter(group=>group.persian.some(p=>queryPhrase(raw,p)))}
 function bridgeHits(intent,source){return (intent.bridges||[]).filter(group=>group.english.some(p=>phraseInSource(source,p))).map(group=>'bilingual:'+group.i)}
 function fallbackMatch(x,intent,query){
  const source=lexSource(x),desc=normalize(positiveDescription(x.description)),name=normalize(x.name),id=normalize(x.id);
  if(intent.direction==='speech'&&['text to speech','speech synthesis','tts'].some(p=>phraseInSource(desc,p))&&!['speech recognition','speech transcription'].some(p=>phraseInSource(desc,p)))return {score:-1,kind:'none'};
  if(intent.direction==='speech-synthesis'&&['speech recognition','speech transcription'].some(p=>phraseInSource(desc,p))&&!['text to speech','speech synthesis'].some(p=>phraseInSource(desc,p)))return {score:-1,kind:'none'};
  const tokens=new Set(source.split(' ').map(stem));
  const plainHits=intent.meaningful.filter(term=>tokens.has(term));
  const bridges=bridgeHits(intent,source);
  const hits=[...plainHits,...bridges];
  const direct=[];const contextual=[];
  for(const concept of intent.concepts){
   const strong=concept.phrases.some(p=>phraseInSource(desc,p));
   const reference=concept.phrases.some(p=>phraseInSource(source,p))||concept.related.some(p=>phraseInSource(source,p));
   if(strong)direct.push(concept);
   else if(reference)contextual.push(concept);
  }
  const all=[...direct,...contextual],specific=all.some(c=>!c.wide),requiresSpecific=intent.concepts.some(c=>!c.wide);
  const directSpecific=direct.some(c=>!c.wide);
  const narrowName=name.length>=4&&name.split(' ').some(t=>!genericStop.has(t))&&contains(normalize(query),name);
  const coverage=Math.min(1,hits.length/Math.max(1,intent.meaningful.length));
  // With a specific concept request, a generic "agent/tool" reference by itself
  // is not a hit. For unknown concepts require at least two documented distinct
  // tokens and a bounded fraction of the meaningful query, or a full named tool.
  const conceptMatch=all.length>0&&(!requiresSpecific||specific)&&(direct.length>0||specific||hits.length>=1);
  const lexicalMatch=hits.length>=2&&coverage>=0.30;
  if(!conceptMatch&&!lexicalMatch&&!narrowName)return {score:-1,kind:'none'};
  const coverageCount=all.length, score=(
   directSpecific?185:direct.length?122:specific?115:conceptMatch?88:lexicalMatch?75:61
  )+Math.min(5,coverageCount)*18+Math.min(4,direct.length)*9+Math.min(6,hits.length)*5+Math.floor(coverage*10)+(narrowName?35:0);
  return {score,kind:direct.length?'partial_description_phrase':all.length?'partial_source_reference':'partial_literal_match',conceptIds:all.map(x=>x.id),distinctiveTokens:hits};
 }
 function qualified(query){
  const raw=normalize(query);
  const lang=/(?:^| )(persian|farsi|فارسی)(?: |$)/u.test(raw);
  return {languageUnverified:lang,unverifiedQualifiers:queryQualifiers(raw)};
 }
 function matchEvidence(x,query,intent=explicitIntent(query)){
  const raw=normalize(query),parts=raw.split(' ').filter(Boolean);
  if(!parts.length)return {score:0,kind:'catalogue'};
  if(intent?.blocked)return {score:-1,kind:'none'};
  if(intent?.partial)return fallbackMatch(x,intent,query);
  const key=x.key??normalize([x.name,x.description,x.category,x.id].join(' '));
  const source=normalize([x.name,x.description,x.id].join(' ')),desc=normalize(x.description);
  const lexical=parts.every(term=>key.includes(term));
  const name=normalize(x.name),ident=normalize(x.id);
  if(name===raw||ident===raw)return {score:220,kind:'exact_identity'};
  if(intent){
   const intentLexical=parts.every(term=>contains(key,term));
   if(intent.domain&&!(Array.isArray(intent.domain)?intent.domain.includes(x.category):x.category===intent.domain)&&!intentLexical)return {score:-1,kind:'none'};
   const primary=(primaryPhrases[intent.id]||[]).filter(phrase=>contains(desc,phrase));
   const primaryIdentity=(primaryPhrases[intent.id]||[]).filter(phrase=>contains(name,phrase)||contains(ident,phrase));
   const phraseMatch=intent.terms.some(phrase=>contains(source,phrase));
   const categoryMatch=intent.category===x.category;
   if(!primary.length&&!primaryIdentity.length&&!intentLexical&&!phraseMatch&&!categoryMatch)return {score:-1,kind:'none'};
   // Source description relevance > name/source identity clues > broad category.
   // Rank does not imply performance, installation readiness or capability validation.
   const rank=primary.length?150+Math.min(3,primary.length)*4:primaryIdentity.length?110:phraseMatch?78:intentLexical?65:28;
   const score=rank+(intentLexical?8:0)+(categoryMatch?5:0)+(name.includes(raw)?6:0);
   return {score,kind:primary.length?'description_phrase':primaryIdentity.length?'source_identity_phrase':phraseMatch?'source_reference':intentLexical?'literal_match':'category_reference'};
  }
  if(!lexical)return {score:-1,kind:'none'};
  const allSource=parts.every(term=>source.includes(term));
  const nameWords=parts.filter(term=>contains(name,term)).length;
  return {score:(source.includes(raw)?94:allSource?75:45)+Math.min(20,nameWords*5),kind:allSource?'literal_match':'category_text_match'};
 }
 function matches(x,query,intent=explicitIntent(query)){return matchEvidence(x,query,intent).score}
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
 function suggestCategories(rows,query,filters,metadata){
  if(!filters.category||!normalize(query)||select(rows,query,filters,metadata).length)return [];
  const counts=new Map();
  for(const row of select(rows,query,{...filters,category:''},metadata))if(row.category!==filters.category)counts.set(row.category,(counts.get(row.category)||0)+1);
  return [...counts].map(([category,count])=>({category,count})).sort((a,b)=>b.count-a.count||a.category.localeCompare(b.category));
 }
 return {normalize,explicitIntent,qualified,matchEvidence,matches,licenseValue,archiveValue,snapshotDate,evidence,select,suggestCategories};
})();

export {AtlasSearch};
