'use strict';
const quote = s => "'" + String(s).replace(/'/g, "'\\''") + "'";
const cleanPath = s => typeof s === 'string' && s.startsWith('/') && !/[\x00-\x1f\x7f]/.test(s);
function makePlan(config, selected, project, source, mode, task, lang) {
  const valid=selected.filter(p=>Object.hasOwn(config.profiles,p));
  const names=[...new Set(valid.flatMap(p=>config.profiles[p]))].sort();
  if(!valid.length || !cleanPath(project) || !cleanPath(source))return {names,commands:lang==='fa'?'مسیر مطلق معتبر و حداقل یک پروفایل انتخاب کنید.':'Choose an absolute path and at least one profile.',prompt:''};
  const base=['set -eu','PROJECT='+quote(project),'SOURCE='+quote(source),'codex --version','git --version'];
  if(mode==='new')base.push('mkdir -p -- "$PROJECT"','git -C "$PROJECT" init');
  else base.push('git -C "$PROJECT" rev-parse --show-toplevel','git -C "$PROJECT" status --short');

    base.push('# SOURCE is one locally reviewed skill directory, not a download.','test -f "$SOURCE/SKILL.md"','NAME=$(basename -- "$SOURCE")','case "$NAME" in ""|.|..|*[!a-z0-9-]*) echo "Invalid skill folder"; exit 1;; esac','mkdir -p -- "$PROJECT/.agents/skills"','DEST="$PROJECT/.agents/skills/$NAME"','test ! -e "$DEST" && test ! -L "$DEST"','# After reviewing the entire source, license and permissions:','# cp -R -- "$SOURCE" "$DEST"','# Launch a fresh Codex session and inspect /skills.');
  base.push('cd "$PROJECT"','codex');
  const capabilities=names.join(', ');
  const prompt=lang==='fa'?'وظیفه: '+(task||'وظیفه پروژه را وارد کنید')+'\nپروفایل: '+valid.join(', ')+'\n'+'قابلیت‌های پیشنهادی (نه نام Skill نصب‌شده): '+capabilities+'\nابتدا AGENTS.md، معماری، Git و Checkpoint را بررسی کن. فقط مهارت‌های واقعاً شناخته‌شده در /skills را در صورت نیاز با $ فراخوانی کن. از نصب منبع بررسی‌نشده و بارگذاری کامل کاتالوگ خودداری کن. نصب، Native Discovery، فراخوانی و شواهد Workflow را جدا مشخص کن. تست مرتبط و موانع را ثبت کن. مصرف توکن را تنها از Telemetry واقعی گزارش کن.':
  'Task: '+(task||'Enter your task')+'\nProfiles: '+valid.join(', ')+'\n'+'Suggested capabilities (not installed skill names): '+capabilities+'\nRead AGENTS.md, architecture, Git and checkpoint first. Use only relevant skills actually visible in /skills; invoke with $ when needed. Do not install unreviewed sources or load the full catalogue. Separate install, native discovery, invocation and workflow evidence. Record relevant tests and blockers. Report token usage only from real telemetry.';
  return {names,commands:base.join('\n'),prompt};
}

const stackReviewChecks=['PINNED_SOURCE_AND_LICENSE','DEPENDENCIES_AND_HOST_COMPATIBILITY','PERMISSIONS_AND_DATA_FLOW','ROLE_OVERLAP_AND_RESOURCE_CONFLICTS','ISOLATED_TEST_AND_EVIDENCE_RECEIPT'];
function eligibleStackCandidates(config, profiles) {
 const valid=new Set(profiles.filter(p=>Object.hasOwn(config.profiles,p)));
 return (config.stackCandidates||[]).filter(c=>c.profiles.some(p=>valid.has(p)));
}
function makeStackDraft(config, profiles, chosen) {
 const valid=[...new Set(profiles.filter(p=>Object.hasOwn(config.profiles,p)))].sort();
 const ids=new Set(chosen);
 const candidates=eligibleStackCandidates(config,valid).filter(c=>ids.has(c.id)).map(c=>({id:c.id,name:c.name,source:c.source,role:c.role,source_status:c.sourceStatus,compatibility:'UNKNOWN',version_pin:'NOT_SELECTED',prerequisite:c.prerequisite,review_status:'NOT_RUN',runtime_status:'NOT_RUN'}));
 const roles=new Map();for(const c of candidates){if(!roles.has(c.role))roles.set(c.role,[]);roles.get(c.role).push(c.id)}
 const potential_overlap=[...roles.entries()].filter(([,ids])=>ids.length>1).map(([role,ids])=>({role,ids,status:'REVIEW_NEEDED_NOT_CONFIRMED_CONFLICT'}));
 return {schema_version:'1.0',draft_type:'NON_EXECUTABLE_RESEARCH_REFERENCE_DRAFT',profiles:valid,candidates,compatibility:'UNKNOWN',review_status:'NOT_RUN',runtime_status:'NOT_RUN',potential_overlap,unchecked_review_steps:stackReviewChecks.slice(),installation_authorized:false};
}
if(typeof module!=='undefined')module.exports={quote,cleanPath,makePlan,eligibleStackCandidates,makeStackDraft};
if(typeof document!=='undefined'){
 const config=JSON.parse(document.getElementById('bootstrap-data').textContent);
 const $=id=>document.getElementById(id);
 const copyText={en:'Copy',fa:'کپی'};
 const labels={
 en:{intro:'Prepare a project, select capabilities and generate commands and prompts locally.',configTitle:'Project configurator',modeLabel:'Workflow',profileLabel:'Project profiles',multi:'Select one or more profiles (Ctrl/Command or Shift).',projectLabel:'Absolute project path',taskLabel:'Task (optional)',skillsTitle:'Suggested capabilities',commandsTitle:'Linux / Codex commands',commandsLabel:'Review commands before running',commandNote:'This website does not run commands or install software. Commented installation commands require your explicit review.',promptTitle:'Codex prompt',promptNote:'Paste into a fresh session in your project.',promptLabel:'Generated prompt',registryTitle:'Native Skills Registry',referencesTitle:'Public reference documentation',footer:'No credentials, uploads or inference calls. Inputs stay in this page.'},
 fa:{intro:'محیط پروژه را آماده کنید، قابلیت‌ها را انتخاب کنید و دستور و پرامپت را به‌صورت محلی دریافت کنید.',configTitle:'تنظیم پروژه',modeLabel:'نوع عملیات',profileLabel:'پروفایل‌های پروژه',multi:'یک یا چند پروفایل انتخاب کنید (Ctrl/Command یا Shift).',projectLabel:'مسیر مطلق پروژه',taskLabel:'وظیفه (اختیاری)',skillsTitle:'قابلیت‌های پیشنهادی',commandsTitle:'دستورات Linux / Codex',commandsLabel:'قبل از اجرا دستورات را بررسی کنید',commandNote:'سایت دستوری اجرا نمی‌کند و نرم‌افزاری نصب نمی‌کند. نصب‌های کامنت‌شده نیاز به بررسی و تأیید شما دارند.',promptTitle:'پرامپت Codex',promptNote:'در جلسه جدید Codex در پروژه وارد کنید.',promptLabel:'پرامپت تولیدشده',registryTitle:'رجیستری Native Skills',referencesTitle:'مستندات عمومی',footer:'بدون اعتبارنامه، ارسال داده یا اجرای مدل. ورودی‌ها در همین صفحه می‌مانند.'}};
 let lang='en';try{lang=new URLSearchParams(location.search).get('lang')==='fa'||localStorage.getItem('atlas-ui-language')==='fa'?'fa':'en'}catch(_){}$('source').value='/home/user/reviewed-skills/my-skill';

 const stackSelection=new Set();
 const stackRolesFa={design:'طراحی',browser_testing:'آزمون مرورگر',docs_retrieval:'بازیابی مستندات',vector_store:'ذخیره‌ساز برداری',orchestrator:'هماهنگ‌کننده',model_runtime:'محیط اجرای مدل',workflow_skill:'مهارت گردش‌کار',evaluation:'ارزیابی',security_review:'بازبینی امنیت',backup:'پشتیبان‌گیری'};
 const stackRole=role=>lang==='fa'?(stackRolesFa[role]||role):role.replace(/_/g,' ');
 const stackStrings={
 en:{title:'Candidate stack · review draft',intro:'Choose public source-only references for the selected project profiles. Nothing is installed, invoked, or approved. Compatibility, costs and runtime are unverified.',legend:'Optional candidate references',empty:'No candidates for these profiles.',unknown:'Compatibility unknown · review required',profile:'Atlas profile',source:'Source',selected:'Selected',overlap:'Potential role overlap to review (not a proven conflict): ',checks:'Review and evidence checklist (not completed)',export:'Copyable JSON review draft (not executable)',items:['Pin and independently inspect exact source, license and revision.','Verify dependencies, host/client support, permissions and prerequisites.','Inspect data flow, local/remote access, costs and secrets; obtain separate authorization.','Check role overlap, resource/port/version conflicts and rollback plan.','Run an isolated test and preserve actual discovery, invocation, and evidence receipts.']},
 fa:{title:'پشته پیشنهادی · پیش‌نویس بررسی',intro:'برای پروفایل‌های انتخابی، منابع عمومی پیشنهادی را انتخاب کنید. هیچ چیز نصب، اجرا یا تأیید نمی‌شود. سازگاری، هزینه و اجرای واقعی احراز نشده‌ است.',legend:'منابع پیشنهادی اختیاری',empty:'برای پروفایل‌های انتخاب‌شده منبع پیشنهادی وجود ندارد.',unknown:'سازگاری نامعلوم · نیازمند بررسی',profile:'پروفایل اطلس',source:'منبع',selected:'انتخاب‌شده',overlap:'هم‌پوشانی احتمالی نقش‌ها برای بررسی (تعارض قطعی نیست): ',checks:'چک‌لیست بررسی و شواهد (هنوز انجام نشده)',export:'پیش‌نویس JSON قابل کپی (غیرقابل اجرا)',items:['منبع دقیق، مجوز و نسخه را مستقل بررسی و ثابت کنید.','وابستگی، پشتیبانی میزبان و کلاینت، مجوزها و پیش‌نیازها را احراز کنید.','جریان داده، دسترسی محلی یا راه دور، هزینه و اسرار را بررسی کنید؛ تأیید جداگانه بگیرید.','هم‌پوشانی نقش‌ها، تعارض منابع یا پورت و نسخه و مسیر بازگشت را بررسی کنید.','آزمون ایزوله اجرا کنید و رسید واقعی شناسایی، فراخوانی و شواهد را نگه دارید.']}
 };
 function updateStackDraft(){
   const t=stackStrings[lang],d=makeStackDraft(config,selected(),[...stackSelection]);
   $('stack-draft').value=JSON.stringify(d,null,2);
   $('stack-status').textContent=t.selected+': '+d.candidates.length+(d.potential_overlap.length?' — '+t.overlap+d.potential_overlap.map(x=>stackRole(x.role)).join(', '):'');
 }
 function renderStack(){
   const t=stackStrings[lang], candidates=eligibleStackCandidates(config,selected()), allowed=new Set(candidates.map(c=>c.id));
   for(const id of [...stackSelection])if(!allowed.has(id))stackSelection.delete(id);
   $('stack-title').textContent=t.title;$('stack-intro').textContent=t.intro;$('stack-label').textContent=t.legend;$('stack-check-title').textContent=t.checks;$('stack-export-label').textContent=t.export;
   const nodes=candidates.map(c=>{
     const row=document.createElement('div'),label=document.createElement('label'),box=document.createElement('input'),name=document.createElement('span'),detail=document.createElement('p'),profile=document.createElement('a'),source=document.createElement('a');
     box.type='checkbox';box.value=c.id;box.checked=stackSelection.has(c.id);box.addEventListener('change',()=>{box.checked?stackSelection.add(c.id):stackSelection.delete(c.id);updateStackDraft()});
     name.textContent=c.name+' · '+stackRole(c.role);label.append(box,name);
     detail.append(document.createTextNode(t.unknown+' — '+c.prerequisite[lang]+' · '));
     profile.textContent=t.profile;profile.href='../tools/'+c.id.replace(/^github:/,'').replace('/','--').toLowerCase()+'.html';
     source.textContent=t.source;source.href=c.source;detail.append(profile,document.createTextNode(' · '),source);row.append(label,detail);return row;
   });
   if(!nodes.length){const p=document.createElement('p');p.textContent=t.empty;nodes.push(p)}
   $('stack-candidates').replaceChildren(...nodes);
   $('stack-checks').replaceChildren(...t.items.map(text=>{const li=document.createElement('li');li.textContent=text;return li}));
   updateStackDraft();
 }

 function selected(){return Array.from($('profiles').selectedOptions).map(o=>o.value)}
 function render(){
  const p=makePlan(config,selected(),$('project').value,$('source').value,$('mode').value,$('task').value,lang);
  $('commands').value=p.commands;$('prompt').value=p.prompt;$('skill-list').replaceChildren(...p.names.map(v=>{const el=document.createElement('li');el.textContent=v;return el}));
 }
 function localize(){
   const prev=selected();document.documentElement.lang=lang;document.documentElement.dir=lang==='fa'?'rtl':'ltr';$('language').textContent=lang==='fa'?'English':'فارسی';$('language').lang=lang==='fa'?'en':'fa';$('language').title=lang==='fa'?'تغییر زبان':'Switch language';
   const shell=lang==='fa'?{'skip':'رفتن به تنظیم پروژه','crumb-current':'آماده‌سازی پروژه','hero-kicker':'مهندسی پروژه','start':'تنظیم پروژه','browse-skills':'مشاهده مهارت‌ها','nav-catalogue':'کاتالوگ','nav-compare':'مقایسه','nav-profiles':'پروفایل‌ها','nav-bootstrap':'آماده‌سازی پروژه','nav-guide':'راهنما'}:{'skip':'Skip to configurator','crumb-current':'Project Bootstrap','hero-kicker':'Project engineering','start':'Configure project','browse-skills':'Browse skills','nav-catalogue':'Catalogue','nav-compare':'Compare','nav-profiles':'Profiles','nav-bootstrap':'Project Bootstrap','nav-guide':'Guide'};
   for(const [id,value] of Object.entries(shell)){if($(id))$(id).textContent=value}
   const dict=labels[lang];for(const k of Object.keys(dict)){const id=k.replace(/[A-Z]/g,c=>'-'+c.toLowerCase());$(id).textContent=dict[k]}
   $('scope-badge').textContent=config.scope[lang];$('boundary').textContent=config.boundary[lang];$('source-label').textContent=config.sourceLabel[lang];$('registry-note').textContent=config.registryNote[lang];
   $('mode').options[0].textContent=lang==='fa'?'پروژه جدید':'New project';$('mode').options[1].textContent=lang==='fa'?'ادامه پروژه':'Resume project';
   $('profiles').replaceChildren(...Object.keys(config.profiles).map(p=>{const o=document.createElement('option');o.value=p;o.textContent=(config.profileLabels[p]?.[lang]||p)+' · '+p;o.selected=prev.length?prev.includes(p):p==='fullstack';return o}));
   $('registry').replaceChildren(...config.registry.map(v=>{const li=document.createElement('li');li.textContent=v;return li}));
   $('modules').replaceChildren(...config.modules.map(m=>{const sec=document.createElement('section'),h=document.createElement('h2'),p=document.createElement('p');sec.className='card';h.textContent=m.title[lang];p.textContent=m.text[lang];sec.append(h,p);return sec}));
   document.querySelectorAll('.copy').forEach(b=>b.textContent=copyText[lang]);render();renderStack();
 }
 $('language').addEventListener('click',()=>{lang=lang==='en'?'fa':'en';try{localStorage.setItem('atlas-ui-language',lang)}catch(_){}localize()});
 for(const id of ['project','source','task','mode','profiles'])$(id).addEventListener('input',render);
 $('profiles').addEventListener('input',renderStack);
 document.querySelectorAll('[data-copy]').forEach(b=>b.addEventListener('click',async()=>{const el=$(b.dataset.copy);try{await navigator.clipboard.writeText(el.value);$('copy-status').textContent=lang==='fa'?'کپی شد':'Copied'}catch{el.focus();el.select();$('copy-status').textContent=lang==='fa'?'متن را دستی کپی کنید':'Copy the selected text manually'}}));
 localize();
}
