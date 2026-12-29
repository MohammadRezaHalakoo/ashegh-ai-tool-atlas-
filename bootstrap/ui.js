'use strict';
const quote = s => "'" + String(s).replace(/'/g, "'\\''") + "'";
const cleanPath = s => typeof s === 'string' && s.startsWith('/') && !/[\x00-\x1f\x7f]/.test(s);
function makePlan(config, selected, project, source, mode, task, lang, blueprintId=null, tier='mvp') {
  const valid=selected.filter(p=>Object.hasOwn(config.profiles,p));
  const names=[...new Set([...valid.flatMap(p=>config.profiles[p]),...(valid.length&&config.securityOverlay?.mandatory?['security']:[])])].sort();
  if(!valid.length || !cleanPath(project) || !cleanPath(source))return {names,commands:lang==='fa'?'مسیر مطلق معتبر و حداقل یک پروفایل انتخاب کنید.':'Choose an absolute path and at least one profile.',prompt:''};
  const base=['set -eu','PROJECT='+quote(project),'SOURCE='+quote(source),'codex --version','git --version'];
  if(mode==='new')base.push('mkdir -p -- "$PROJECT"','git -C "$PROJECT" init');
  else base.push('git -C "$PROJECT" rev-parse --show-toplevel','git -C "$PROJECT" status --short');

    base.push('# SOURCE is one locally reviewed skill directory, not a download.','test -f "$SOURCE/SKILL.md"','NAME=$(basename -- "$SOURCE")','case "$NAME" in ""|.|..|*[!a-z0-9-]*) echo "Invalid skill folder"; exit 1;; esac','mkdir -p -- "$PROJECT/.agents/skills"','DEST="$PROJECT/.agents/skills/$NAME"','test ! -e "$DEST" && test ! -L "$DEST"','# After reviewing the entire source, license and permissions:','# cp -R -- "$SOURCE" "$DEST"','# Launch a fresh Codex session and inspect /skills.');
  base.push('cd "$PROJECT"','codex');
  const capabilities=names.join(', ');
  const prompt=lang==='fa'?'وظیفه: '+(task||'وظیفه پروژه را وارد کنید')+'\nپروفایل: '+valid.join(', ')+'\n'+'قابلیت‌های پیشنهادی (نه نام Skill نصب‌شده): '+capabilities+'\nابتدا AGENTS.md، معماری، Git و Checkpoint را بررسی کن. فقط مهارت‌های واقعاً شناخته‌شده در /skills را در صورت نیاز با $ فراخوانی کن. از نصب منبع بررسی‌نشده و بارگذاری کامل کاتالوگ خودداری کن. نصب، Native Discovery، فراخوانی و شواهد Workflow را جدا مشخص کن. تست مرتبط و موانع را ثبت کن. مصرف توکن را تنها از Telemetry واقعی گزارش کن.':
  'Task: '+(task||'Enter your task')+'\nProfiles: '+valid.join(', ')+'\n'+'Suggested capabilities (not installed skill names): '+capabilities+'\nRead AGENTS.md, architecture, Git and checkpoint first. Use only relevant skills actually visible in /skills; invoke with $ when needed. Do not install unreviewed sources or load the full catalogue. Separate install, native discovery, invocation and workflow evidence. Record relevant tests and blockers. Report token usage only from real telemetry.';
  const securityPrompt=config.securityOverlay?.mandatory?(lang==='fa'?'\nامنیت اجباری است: مدل تهدید، مجوز، اسرار، قفل وابستگی، تست منفی، شواهد و بازگشت را ثبت کن. قبل از انتشار همه دروازه‌های لازم و کاربردپذیری باید شاهد دقیق داشته باشند؛ NOT_RUN یا FAIL مانع انتشار است. هیچ اسکن خارجی یا نصب بدون مجوز.':'\nSecurity is mandatory: record threat model, authorization, secrets, dependency lock, negative tests, evidence and rollback. Release HOLD until every required/applicability gate has exact evidence; NOT_RUN or FAIL blocks release. No external scan or unapproved installation.'):'';
  const executionPrompt=config.executionOverlay?(lang==='fa'?'\nاز الگوی canonical خصوصی و سطح منتخب استفاده کن؛ رجیستر موازی نساز. مسیر Compact Bootstrap، Context Gateway، Harness و Verifier را از معماری موجود اعمال کن. گراف/حافظه فقط در پروژه و هنگام نیاز، یک موتور بهینه‌سازی پس از احراز، checkpoint و CI دقیق. هرگز اسکیل یا نسخه نصب‌شده را از این پیش‌نویس فرض نکن.':'\nUse the canonical private blueprint and selected tier; no parallel registry. Follow existing compact bootstrap, context gateway, harness and verifier. Scope graph and memory to project when needed, one verified optimization engine, checkpoint and exact CI. Never infer installed skills from this draft.'):'';
  const chosen=blueprintId&&config.projectBlueprints?.find(b=>b.id===blueprintId&&b.profiles.some(p=>valid.includes(p)));const selectionPrompt=chosen?(lang==='fa'?'\nالگوی منتخب: ':'\nSelected blueprint: ')+chosen.id+'; tier: '+(tier==='production'?'production':'mvp'):'';
  return {names,commands:base.join('\n'),prompt:prompt+securityPrompt+executionPrompt+selectionPrompt};
}

const stackReviewChecks=['PINNED_SOURCE_AND_LICENSE','DEPENDENCIES_AND_HOST_COMPATIBILITY','PERMISSIONS_AND_DATA_FLOW','ROLE_OVERLAP_AND_RESOURCE_CONFLICTS','ISOLATED_TEST_AND_EVIDENCE_RECEIPT'];
function eligibleStackCandidates(config, profiles) {
 const valid=new Set(profiles.filter(p=>Object.hasOwn(config.profiles,p)));
 return (config.stackCandidates||[]).filter(c=>c.profiles.some(p=>valid.has(p)));
}
const environmentOptions={host:['unknown','codex','claude_code','other'],compute:['unknown','cpu_only','gpu_available'],data:['unknown','public','private'],network:['unknown','offline','approved_remote']};
function normalizeEnvironment(input={}) {
 return Object.fromEntries(Object.entries(environmentOptions).map(([k,opts])=>[k,opts.includes(input[k])?input[k]:'unknown']));
}
function makeStackDraft(config, profiles, chosen, input={}) {
 const valid=[...new Set(profiles.filter(p=>Object.hasOwn(config.profiles,p)))].sort();
 const ids=new Set(chosen);
 const candidates=eligibleStackCandidates(config,valid).filter(c=>ids.has(c.id)).map(c=>({id:c.id,name:c.name,source:c.source,role:c.role,source_status:c.sourceStatus,compatibility:'UNKNOWN',version_pin:'NOT_SELECTED',source_evidence:c.evidence||{status:'NO_PUBLIC_PIN_RECORDED'},prerequisite:c.prerequisite,review_status:'NOT_RUN',runtime_status:'NOT_RUN'}));
 const roles=new Map();for(const c of candidates){if(!roles.has(c.role))roles.set(c.role,[]);roles.get(c.role).push(c.id)}
 const potential_overlap=[...roles.entries()].filter(([,ids])=>ids.length>1).map(([role,ids])=>({role,ids,status:'REVIEW_NEEDED_NOT_CONFIRMED_CONFLICT'}));
 const environment=normalizeEnvironment(input), review_flags=[];
 if(Object.values(environment).includes('unknown'))review_flags.push('ENVIRONMENT_INPUT_INCOMPLETE');
 if(environment.compute==='cpu_only'&&candidates.some(c=>c.role==='model_runtime'))review_flags.push('CPU_MODEL_MEMORY_AND_LATENCY_REVIEW');
 if(environment.data==='private')review_flags.push('PRIVATE_DATA_FLOW_AND_DISCLOSURE_REVIEW');
 if(environment.network==='offline')review_flags.push('OFFLINE_DEPENDENCIES_AND_REMOTE_SERVICE_REVIEW');
 if(candidates.some(c=>['workflow_skill','specification','design'].includes(c.role)))review_flags.push('HOST_SKILL_DISCOVERY_AND_INTEGRATION_REVIEW');
 if(candidates.some(c=>c.source_evidence.status!=='PINNED_PUBLIC_REFERENCE'))review_flags.push('MISSING_PUBLIC_PIN_REVIEW');
 const sdd=candidates.some(c=>c.id==='github:github/spec-kit')?['CONSTITUTION','SPECIFICATION','PLAN','TASKS','REVIEW_AND_TEST']:null;
 return {schema_version:'1.1',environment,review_flags,sdd,draft_type:'NON_EXECUTABLE_RESEARCH_REFERENCE_DRAFT',profiles:valid,candidates,compatibility:'UNKNOWN',review_status:'NOT_RUN',runtime_status:'NOT_RUN',potential_overlap,unchecked_review_steps:stackReviewChecks.slice(),installation_authorized:false};
}
function eligibleBlueprints(config, profiles) {
 const valid=new Set(profiles.filter(p=>Object.hasOwn(config.profiles,p)));
 return (config.projectBlueprints||[]).filter(b=>b.profiles.some(p=>valid.has(p)));
}
function makeBlueprintDraft(config,profiles,id,tier){
 const b=eligibleBlueprints(config,profiles).find(x=>x.id===id);if(!b)return null;
 const t=tier==='production'?'production':'mvp';
 return {schema_version:'1.0',draft_type:'NON_EXECUTABLE_ARCHITECTURE_REFERENCE',blueprint_id:b.id,tier:t,stack:b.stack,tree:t==='production'?[...b.mvp.tree,...b.production.extend]:b.mvp.tree,contracts:b.mvp.contracts,acceptance:t==='production'?[...b.mvp.acceptance,...b.production.acceptance]:b.mvp.acceptance,alternative:b.alternative,limits:b.limits,token_minimal:b.token_minimal||config.executionOverlay?.default_token_minimal||null,source_references:b.source_references,security:makeSecuritySummary(config,profiles,b.id),execution:makeExecutionSummary(config,profiles,b.id),runtime_status:'NOT_RUN',installation_authorized:false};
}
function makeSecurityDraft(config,profiles,blueprintId=null){
 const o=config.securityOverlay,valid=[...new Set(profiles.filter(p=>Object.hasOwn(config.profiles,p)))].sort();if(!o||!valid.length)return null;
 const canonical=blueprintId===null?null:config.projectBlueprints.find(b=>b.id===blueprintId&&b.profiles.some(p=>valid.includes(p)));if(blueprintId!==null&&!canonical)return null;
 const forced=canonical?o.blueprintRequiredLayers[canonical.id]||[]:[];
 const common=o.common.map(x=>({...x,applicability:'REQUIRED',status:'NOT_RUN'}));
 const layers=o.layers.map(x=>({id:x.id,title:x.title,applicability:(x.profiles.some(p=>valid.includes(p))||forced.includes(x.id))?'REQUIRED':'REVIEW_REQUIRED',gates:x.gates.map(g=>({...g,status:'NOT_RUN'})),skills:x.skills,tool_ids:x.tool_ids}));
 const tools=o.tools.map(x=>({...x,selected_for_required_layer:layers.some(l=>l.applicability==='REQUIRED'&&l.tool_ids.includes(x.id))}));
 return {schema_version:o.schema_version,draft_type:'NON_EXECUTABLE_SECURITY_ACCEPTANCE_PLAN',blueprint_id:canonical?.id??null,profiles:valid,mandatory:true,common,layers,tools,sources:o.sources,decision:o.decision,limits:o.limits,licensing_note:o.licensing_note,release_status:'HOLD',runtime_status:'NOT_RUN',installation_authorized:false};
}
function makeSecuritySummary(config,profiles,blueprintId){
 const d=makeSecurityDraft(config,profiles,blueprintId);if(!d)return null;
 return {mandatory:true,blueprint_id:d.blueprint_id,release_status:'HOLD',runtime_status:'NOT_RUN',required_common:d.common.map(x=>x.id),layer_review:d.layers.map(x=>({layer:x.id,applicability:x.applicability,controls:x.gates.map(g=>g.id)})),full_plan:'Use separate security acceptance JSON',installation_authorized:false};
}
function makeExecutionSummary(config,profiles,blueprintId=null){
 const o=config.executionOverlay,valid=[...new Set(profiles.filter(p=>Object.hasOwn(config.profiles,p)))].sort();if(!o||!valid.length)return null;
 const security=makeSecurityDraft(config,profiles,blueprintId);if(!security)return null;
 const layerTopics=security.layers.filter(l=>l.applicability==='REQUIRED').flatMap(l=>o.layerCapabilityTopics[l.id]||[]);
 return {schema_version:o.schema_version,draft_type:o.draft_type,blueprint_id:security.blueprint_id,profiles:valid,required_contracts:o.mandatory_contracts,phase_ids:o.phases.map(p=>p.id),capability_topics:[...new Set([...o.commonCapabilities,...valid.flatMap(p=>o.profileRouting[p]||[]),...layerTopics])],optional_routes:o.optionalRoutes,quality_gate_ids:o.quality_gates.map(g=>g.id),runtime_status:'NOT_RUN',installation_authorized:false};
}
function makeSeoDraft(config,id){
 const o=config.seoOverlay,p=o?.platforms.find(x=>x.id===id);
 if(!p)return null;
 return {schema_version:'1.0',draft_type:'NON_EXECUTABLE_SEO_REVIEW',platform:p.id,paths:p.paths,checks:[...o.common,...p.checks],source_status:o.source_status,sources:[...p.sources,...o.sources],limits:o.limits,indexing_status:'UNKNOWN',runtime_status:'NOT_RUN',installation_authorized:false};
}
function makeTeamDraft(config,profiles,blueprintId,mode='solo',customerDelivery=false,tier='mvp'){
 const overlay=config.teamOverlay;
 const chosen=typeof blueprintId==='string'&&Object.hasOwn(overlay.mapping,blueprintId)?eligibleBlueprints(config,profiles).find(b=>b.id===blueprintId):null;
 const m=overlay.modes.includes(mode)?mode:'solo',t=tier==='production'?'production':'mvp';
 const plan={schema_version:overlay.schema_version,draft_type:'NON_EXECUTABLE_TEAM_OWNERSHIP_REFERENCE',blueprint_id:chosen?.id??null,mode:m,tier:t,customer_delivery:customerDelivery===true,status:'REVIEW_REQUIRED',release_status:'HOLD',runtime_status:'NOT_RUN',installation_authorized:false,staff_assignment:'NOT_ASSIGNED',primary_hat:null,hat_types:overlay.hat_types,interaction_modes:overlay.interaction_modes,deliverables:[],required_security_gate_ids:[],security_controls:[],sources:overlay.sources,limits:overlay.limits};
 if(!chosen){plan.reason='UNKNOWN_OR_INELIGIBLE_BLUEPRINT_REVIEW_REQUIRED';return plan}
 const ref=overlay.mapping[chosen.id],sec=makeSecurityDraft(config,profiles,chosen.id),bp=makeBlueprintDraft(config,profiles,chosen.id,t);
 plan.primary_hat=ref.primary_hat;
 plan.skill_categories=[...new Set([...ref.skills,'security','testing evidence'])];
 plan.security_controls=[...sec.common.map(g=>({id:g.id,applicability:g.applicability,status:g.status})),...sec.layers.flatMap(l=>l.gates.map(g=>({id:g.id,layer:l.id,applicability:l.applicability,status:g.status})))];
 plan.required_security_gate_ids=plan.security_controls.filter(g=>g.applicability==='REQUIRED').map(g=>g.id);
 const acceptance=bp.acceptance.map((gate,i)=>({ref:'blueprint:'+chosen.id+':'+(i<chosen.mvp.acceptance.length?'mvp':'production')+':'+(i<chosen.mvp.acceptance.length?i+1:i-chosen.mvp.acceptance.length+1),criterion:gate,status:'NOT_RUN'}));
 const opsApplicable=ref.primary_hat==='platform'||sec.layers.some(l=>['devops','cloud'].includes(l.id)&&l.applicability==='REQUIRED')||bp.tree.some(x=>x.path.startsWith('ops/'));
 plan.platform_operations=opsApplicable?'REQUIRED':'REVIEW_REQUIRED';
 plan.deliverables=[
 {id:'blueprint-delivery',dri_role:ref.primary_hat,reviewer_role:'architecture-reviewer',artifact:bp.contracts,acceptance_refs:acceptance.map(x=>x.ref),evidence_required:{en:'Exact commit, versioned contract and applicable acceptance test results.',fa:'کامیت دقیق، قرارداد نسخه‌دار و نتیجه آزمون‌های پذیرش مرتبط.'},status:'NOT_RUN'},
 {id:'quality-acceptance',dri_role:'qa-owner',reviewer_role:'independent-qa-reviewer',artifact:{en:'Reproducible test and review receipt',fa:'رسید بازتولیدپذیر تست و بازبینی'},acceptance_refs:[...acceptance.map(x=>x.ref),...config.executionOverlay.quality_gates.map(x=>x.id)],evidence_required:{en:'Record result, timestamp and artifact for each applicable gate; review unresolved applicability.',fa:'ثبت نتیجه، زمان و خروجی هر دروازه کاربردپذیر؛ بررسی موارد نامشخص.'},status:'NOT_RUN'},
 {id:'security-acceptance',dri_role:'security-owner',reviewer_role:'independent-security-reviewer',artifact:{en:'Required security evidence and review',fa:'شواهد لازم امنیت و بازبینی'},acceptance_refs:plan.required_security_gate_ids,evidence_required:{en:'All required controls must pass independent evidence review before release.',fa:'همه کنترل‌های اجباری پیش از انتشار باید با شاهد مستقل پذیرفته شوند.'},status:'NOT_RUN'}];
 if(opsApplicable)plan.deliverables.push({id:'platform-operations',dri_role:'platform',reviewer_role:'operations-reviewer',artifact:{en:'Operations and recovery plan',fa:'طرح بهره‌برداری و بازیابی'},acceptance_refs:['RELIABILITY',...plan.security_controls.filter(x=>['devops','cloud'].includes(x.layer)&&x.applicability==='REQUIRED').map(x=>x.id)],evidence_required:{en:'Define SLO/RTO/RPO where applicable and verify recovery and deployment evidence.',fa:'SLO/RTO/RPO را در صورت کاربرد تعریف کنید و شواهد بازیابی و استقرار را احراز کنید.'},status:'NOT_RUN'});
 if(plan.customer_delivery)plan.deliverables.push({id:'customer-delivery-interface',dri_role:'customer-delivery',reviewer_role:'product-owner-reviewer',artifact:{en:'Client requirements and delivery acceptance',fa:'نیازمندی مشتری و پذیرش تحویل'},acceptance_refs:['CONTRACT'],evidence_required:{en:'Client-approved requirements, scoped handoff and signed acceptance when applicable.',fa:'نیازمندی‌های تأییدشده مشتری، تحویل محدود و پذیرش معتبر در صورت کاربرد.'},status:'NOT_RUN'});
 plan.blueprint_acceptance=acceptance;
 plan.staffing_rule=m==='solo'?'ONE_PRACTITIONER_MAY_FOLD_HATS_INDEPENDENT_REVIEW_UNRESOLVED':'SPLIT_HATS_ONLY_WITH_WORKLOAD_COGNITIVE_LOAD_AND_DOMAIN_EVIDENCE';
 plan.independent_security_qa_review='REVIEW_REQUIRED';
 return plan;
}
if(typeof module!=='undefined')module.exports={quote,cleanPath,makePlan,eligibleStackCandidates,makeStackDraft,eligibleBlueprints,makeBlueprintDraft,makeSeoDraft,makeSecurityDraft,makeExecutionSummary,makeTeamDraft};
if(typeof document!=='undefined'){
 const config=JSON.parse(document.getElementById('bootstrap-data').textContent);
 const $=id=>document.getElementById(id);
 const copyText={en:'Copy',fa:'کپی'};
 const labels={
 en:{intro:'Prepare a project, select capabilities and generate commands and prompts locally.',configTitle:'Project configurator',modeLabel:'Workflow',profileLabel:'Project profiles',multi:'Choose one or more profiles. Tap options on mobile; use Ctrl/Command or Shift on desktop.',projectLabel:'Absolute project path',taskLabel:'Task (optional)',skillsTitle:'Suggested capabilities',commandsTitle:'Linux / Codex commands',commandsLabel:'Review commands before running',commandNote:'This website does not run commands or install software. Commented installation commands require your explicit review.',promptTitle:'Codex prompt',promptNote:'Paste into a fresh session in your project.',promptLabel:'Generated prompt',registryTitle:'Native Skills Registry',referencesTitle:'Public reference documentation',footer:'No credentials, uploads or inference calls. Inputs stay in this page.'},
 fa:{intro:'محیط پروژه را آماده کنید، قابلیت‌ها را انتخاب کنید و دستور و پرامپت را به‌صورت محلی دریافت کنید.',configTitle:'تنظیم پروژه',modeLabel:'نوع عملیات',profileLabel:'پروفایل‌های پروژه',multi:'یک یا چند پروفایل؛ در موبایل گزینه‌ها را لمس کنید و در دسکتاپ Ctrl/Command یا Shift را به کار ببرید.',projectLabel:'مسیر مطلق پروژه',taskLabel:'وظیفه (اختیاری)',skillsTitle:'قابلیت‌های پیشنهادی',commandsTitle:'دستورات Linux / Codex',commandsLabel:'قبل از اجرا دستورات را بررسی کنید',commandNote:'سایت دستوری اجرا نمی‌کند و نرم‌افزاری نصب نمی‌کند. نصب‌های کامنت‌شده نیاز به بررسی و تأیید شما دارند.',promptTitle:'پرامپت Codex',promptNote:'در جلسه جدید Codex در پروژه وارد کنید.',promptLabel:'پرامپت تولیدشده',registryTitle:'رجیستری Native Skills',referencesTitle:'مستندات عمومی',footer:'بدون اعتبارنامه، ارسال داده یا اجرای مدل. ورودی‌ها در همین صفحه می‌مانند.'}};
 const languageParams=new URLSearchParams(location.search);let preferred='en';try{preferred=localStorage.getItem('atlas-ui-language')||'en'}catch(_){};let lang=(languageParams.has('lang')?languageParams.get('lang'):preferred)==='fa'?'fa':'en';$('source').value='/home/user/reviewed-skills/my-skill';

 const stackSelection=new Set();
 const stackRolesFa={design:'طراحی',browser_testing:'آزمون مرورگر',docs_retrieval:'بازیابی مستندات',vector_store:'ذخیره‌ساز برداری',orchestrator:'هماهنگ‌کننده',model_runtime:'محیط اجرای مدل',workflow_skill:'مهارت گردش‌کار',specification:'طراحی مبتنی بر مشخصات',evaluation:'ارزیابی',security_review:'بازبینی امنیت',backup:'پشتیبان‌گیری'};
 const stackRole=role=>lang==='fa'?(stackRolesFa[role]||role):role.replace(/_/g,' ');
 const stackStrings={
 en:{title:'Candidate stack · review draft',intro:'Choose public source-only references for the selected project profiles. Nothing is installed, invoked, or approved. Compatibility, costs and runtime are unverified.',legend:'Optional candidate references',empty:'No candidates for these profiles.',unknown:'Compatibility unknown · review required',profile:'Atlas profile',source:'Source',selected:'Selected',overlap:'Potential role overlap to review (not a proven conflict): ',checks:'Review and evidence checklist (not completed)',export:'Copyable JSON review draft (not executable)',items:['Pin and independently inspect exact source, license and revision.','Verify dependencies, host/client support, permissions and prerequisites.','Inspect data flow, local/remote access, costs and secrets; obtain separate authorization.','Check role overlap, resource/port/version conflicts and rollback plan.','Run an isolated test and preserve actual discovery, invocation, and evidence receipts.']},
 fa:{title:'پشته پیشنهادی · پیش‌نویس بررسی',intro:'برای پروفایل‌های انتخابی، منابع عمومی پیشنهادی را انتخاب کنید. هیچ چیز نصب، اجرا یا تأیید نمی‌شود. سازگاری، هزینه و اجرای واقعی احراز نشده‌ است.',legend:'منابع پیشنهادی اختیاری',empty:'برای پروفایل‌های انتخاب‌شده منبع پیشنهادی وجود ندارد.',unknown:'سازگاری نامعلوم · نیازمند بررسی',profile:'پروفایل اطلس',source:'منبع',selected:'انتخاب‌شده',overlap:'هم‌پوشانی احتمالی نقش‌ها برای بررسی (تعارض قطعی نیست): ',checks:'چک‌لیست بررسی و شواهد (هنوز انجام نشده)',export:'پیش‌نویس JSON قابل کپی (غیرقابل اجرا)',items:['منبع دقیق، مجوز و نسخه را مستقل بررسی و ثابت کنید.','وابستگی، پشتیبانی میزبان و کلاینت، مجوزها و پیش‌نیازها را احراز کنید.','جریان داده، دسترسی محلی یا راه دور، هزینه و اسرار را بررسی کنید؛ تأیید جداگانه بگیرید.','هم‌پوشانی نقش‌ها، تعارض منابع یا پورت و نسخه و مسیر بازگشت را بررسی کنید.','آزمون ایزوله اجرا کنید و رسید واقعی شناسایی، فراخوانی و شواهد را نگه دارید.']}
 };
 const envLabels={
 en:{host:'Target host',compute:'Compute',data:'Data sensitivity',network:'Network permission',unknown:'Unknown',codex:'Codex',claude_code:'Claude Code',other:'Other',cpu_only:'CPU only',gpu_available:'GPU available (capacity not verified)',public:'Public',private:'Private',offline:'Offline only',approved_remote:'Remote allowed by project owner',pin:'Recorded source pin (not selected for install)',missing:'No public source pin recorded',sdd:'Spec-driven workflow · manual review',steps:['Set project constitution','Review specification','Review implementation plan','Review bounded tasks','Validate with tests and receipts'],guide:'Spec Kit pinned source review',flags:{ENVIRONMENT_INPUT_INCOMPLETE:'Environment details incomplete',CPU_MODEL_MEMORY_AND_LATENCY_REVIEW:'Check model memory and inference latency on CPU',PRIVATE_DATA_FLOW_AND_DISCLOSURE_REVIEW:'Review private data flow and disclosure before remote use',OFFLINE_DEPENDENCIES_AND_REMOTE_SERVICE_REVIEW:'Check offline dependency availability and remote service requirements',HOST_SKILL_DISCOVERY_AND_INTEGRATION_REVIEW:'Verify host skill discovery and agent integration',MISSING_PUBLIC_PIN_REVIEW:'Obtain immutable source pins for unpinned references'}},
 fa:{host:'میزبان هدف',compute:'سخت‌افزار',data:'حساسیت داده',network:'مجوز شبکه',unknown:'نامشخص',codex:'Codex',claude_code:'Claude Code',other:'سایر',cpu_only:'فقط CPU',gpu_available:'GPU در دسترس (ظرفیت احراز نشده)',public:'عمومی',private:'خصوصی',offline:'فقط آفلاین',approved_remote:'راه دور با اجازه مالک پروژه',pin:'نسخه مستند منبع (نه نسخه انتخاب‌شده برای نصب)',missing:'نسخه ثابت منبع عمومی ثبت نشده',sdd:'گردش‌کار مبتنی بر مشخصات · بررسی دستی',steps:['تعیین اصول پروژه','بازبینی مشخصات','بازبینی طرح پیاده‌سازی','بازبینی وظایف محدود','اعتبارسنجی با تست و رسید'],guide:'بررسی منبع ثابت Spec Kit',flags:{ENVIRONMENT_INPUT_INCOMPLETE:'جزئیات محیط ناقص است',CPU_MODEL_MEMORY_AND_LATENCY_REVIEW:'حافظه و تأخیر اجرای مدل روی CPU را بررسی کنید',PRIVATE_DATA_FLOW_AND_DISCLOSURE_REVIEW:'قبل از استفاده راه دور، جریان و افشای داده خصوصی را بررسی کنید',OFFLINE_DEPENDENCIES_AND_REMOTE_SERVICE_REVIEW:'وابستگی آفلاین و نیاز به سرویس راه دور را بررسی کنید',HOST_SKILL_DISCOVERY_AND_INTEGRATION_REVIEW:'شناسایی مهارت و اتصال ایجنت به میزبان را احراز کنید',MISSING_PUBLIC_PIN_REVIEW:'نسخه ثابت منابع فاقد نسخه را احراز کنید'}}};
 function renderEnvironment(){
   const t=envLabels[lang];
   for(const [k,opts] of Object.entries(environmentOptions)){const el=$('stack-'+k),prev=el.value;$('stack-'+k+'-label').textContent=t[k];el.replaceChildren(...opts.map(v=>{const o=document.createElement('option');o.value=v;o.textContent=t[v];return o}));el.value=opts.includes(prev)?prev:'unknown'}
 }
 function updateStackDraft(){
   const t=stackStrings[lang],d=makeStackDraft(config,selected(),[...stackSelection],Object.fromEntries(Object.keys(environmentOptions).map(k=>[k,$('stack-'+k).value])));
   const e=envLabels[lang];$('stack-fit').replaceChildren(...d.review_flags.map(f=>{const li=document.createElement('li');li.textContent=e.flags[f];return li}));$('stack-sdd').hidden=!d.sdd;$('stack-sdd-title').textContent=e.sdd;$('stack-sdd-guide').textContent=e.guide;$('stack-sdd-steps').replaceChildren(...e.steps.map(v=>{const li=document.createElement('li');li.textContent=v;return li}));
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
     source.textContent=t.source;source.href=c.source;detail.append(profile,document.createTextNode(' · '),source);const ev=document.createElement('p'),e=envLabels[lang];ev.textContent=c.evidence?.source_pin?e.pin+': '+c.evidence.source_pin.slice(0,12):e.missing;if(c.evidence?.documentation?.length){const a=document.createElement('a');a.textContent=' · '+t.source;a.href=c.evidence.documentation[0];ev.append(a)}row.append(label,detail,ev);return row;
   });
   if(!nodes.length){const p=document.createElement('p');p.textContent=t.empty;nodes.push(p)}
   $('stack-candidates').replaceChildren(...nodes);
   $('stack-checks').replaceChildren(...t.items.map(text=>{const li=document.createElement('li');li.textContent=text;return li}));
   updateStackDraft();
 }

 function listItems(id,items){$(id).replaceChildren(...items.map(v=>{const el=document.createElement('li');el.textContent=v;return el}));}
 function sourceLinks(id,items){$(id).replaceChildren(...items.map(v=>{const el=document.createElement('li'),a=document.createElement('a');a.textContent=v.name||v.repo;a.href=v.url;a.rel='noopener';el.append(a);return el}));}
 function updateStageVisual(d){
   const fa=lang==='fa',status=d?'REFERENCE_SELECTED':'REVIEW_REQUIRED';
   $('atlas-stage-title').textContent=fa?'مسیر معماری، ساخت، آزمون و انتشار':'Architecture → build → test → release';
   $('atlas-stage-note').textContent=fa?'فقط مرجع آموزشی؛ شواهد نصب، ساخت، آزمون یا انتشار در این فرم ثبت نمی‌شود.':'Educational reference only. No installation, build, test or release evidence is recorded.';
   for(const [id,en,per] of [['architecture','Architecture','معماری'],['build','Build','ساخت'],['test','Test','آزمون'],['release','Release','انتشار']])$('atlas-stage-'+id).textContent=fa?per:en;
   $('atlas-stage-architecture-status').textContent=status;
   $('atlas-stage-list').firstElementChild.dataset.stageState=status;
   $('atlas-stage-detail').textContent=d?(fa?'مرجع انتخاب‌شده: ':'Selected reference: ')+d.blueprint_id+' · '+d.tier.toUpperCase()+' · '+(fa?'بازبینی لازم است':'review required'):(fa?'الگوی معتبری انتخاب نشده است.':'No validated blueprint selected.');
 }
 function updateBlueprintDraft(){
  const d=makeBlueprintDraft(config,selected(),$('blueprint-select').value,$('blueprint-tier').value);
  updateStageVisual(d);
  if(!d){listItems('blueprint-tree',[]);listItems('blueprint-gates',[]);sourceLinks('blueprint-sources',[]);listItems('blueprint-execution-phases',[]);for(const id of ['blueprint-contract','blueprint-alternative','blueprint-token-minimal','blueprint-execution-note'])$(id).textContent='';$('blueprint-draft').value='';return}
  listItems('blueprint-tree',d.tree.map(t=>t.path+' — '+t[lang]));listItems('blueprint-gates',d.acceptance.map(t=>t[lang]));$('blueprint-contract').textContent=d.contracts[lang];$('blueprint-alternative').textContent=d.alternative[lang]+' · '+d.limits[lang];$('blueprint-token-minimal').textContent=d.token_minimal?.[lang]||(lang==='fa'?'فقط فایل‌ها، قراردادها و رسیدهای مرتبط با وظیفه؛ از بارگذاری کل پروژه خودداری کنید.':'Use only task-relevant files, contracts and receipts; avoid loading the entire project.');$('blueprint-execution-note').textContent=config.executionOverlay.limits[lang];listItems('blueprint-execution-phases',[...config.executionOverlay.phases.map(p=>p.title[lang]+' — '+p.contract[lang]),...config.executionOverlay.quality_gates.map(g=>g.title[lang]+' — '+g.evidence[lang])]);sourceLinks('blueprint-sources',[...d.source_references,...config.executionOverlay.quality_sources]);$('blueprint-draft').value=JSON.stringify(d,null,2);
 }
 function renderBlueprints(){
  const fa=lang==='fa', sel=$('blueprint-select'),prev=sel.value,opts=eligibleBlueprints(config,selected());
  const labels=fa?{'blueprint-title':'ساختار مرجع پروژه','blueprint-note':'ساختارهای پیشنهادی مبتنی بر منبع، نه پروژه نصب یا اجراشده. MVP و Production را جدا بررسی کنید.','blueprint-label':'الگوی ساختار','blueprint-tier-label':'سطح پروژه','blueprint-tree-title':'فایل‌ها و نقش‌ها','blueprint-gates-title':'معیارهای پذیرش پیشنهادی','blueprint-token-title':'زمینه کمینه و مدیریت توکن','blueprint-execution-title':'مسیر اجرای canonical در Codex','blueprint-draft-label':'پیش‌نویس ساختار JSON'}:{'blueprint-title':'Project structure blueprints','blueprint-note':'Source-backed reference designs, not deployed templates. Choose MVP or Production.','blueprint-label':'Structure pattern','blueprint-tier-label':'Project tier','blueprint-tree-title':'Files and responsibilities','blueprint-gates-title':'Proposed acceptance checks','blueprint-token-title':'Minimal context and token management','blueprint-execution-title':'Canonical Codex execution handoff','blueprint-draft-label':'Copyable architecture JSON'};
  for(const [id,t] of Object.entries(labels))$(id).textContent=t;
  sel.replaceChildren(...opts.map(b=>{const o=document.createElement('option');o.value=b.id;o.textContent=b.title[lang];return o}));
  if(opts.some(b=>b.id===prev))sel.value=prev;updateBlueprintDraft();render();
 }
 function updateSeoDraft(){
  const d=makeSeoDraft(config,$('seo-platform').value),p=config.seoOverlay.platforms.find(x=>x.id===d?.platform);
  if(!d||!p)return;
  listItems('seo-paths',p.paths);listItems('seo-platform-checks',p.checks.map(x=>x[lang]));listItems('seo-common',config.seoOverlay.common.map(x=>x[lang]));sourceLinks('seo-sources',d.sources.filter((x,i,a)=>a.findIndex(y=>y.url===x.url)===i));$('seo-draft').value=JSON.stringify(d,null,2);
 }
 function renderSeo(){
  const fa=lang==='fa',sel=$('seo-platform'),prev=sel.value;
  const labels=fa?{'seo-title':'سئو فنی وب‌سایت','seo-note':config.seoOverlay.limits.fa,'seo-platform-label':'نوع وب‌سایت','seo-platform-title':'ساختار و آزمون‌های ویژه پلتفرم','seo-common-title':'چک‌لیست مشترک سئو، کارایی و دسترس‌پذیری','seo-draft-label':'پیش‌نویس آزمون سئو JSON'}:{'seo-title':'Technical SEO for websites','seo-note':config.seoOverlay.limits.en,'seo-platform-label':'Website platform','seo-platform-title':'Platform-specific structure and checks','seo-common-title':'Shared SEO, performance and accessibility checklist','seo-draft-label':'Copyable SEO review JSON'};
  for(const [id,t] of Object.entries(labels))$(id).textContent=t;
  sel.replaceChildren(...config.seoOverlay.platforms.map(p=>{const o=document.createElement('option');o.value=p.id;o.textContent=p.title[lang];return o}));if(config.seoOverlay.platforms.some(p=>p.id===prev))sel.value=prev;updateSeoDraft();
 }
 function renderTeam(){
  const fa=lang==='fa',d=makeTeamDraft(config,selected(),$('blueprint-select').value,$('team-mode').value,$('team-customer').checked,$('blueprint-tier').value);
  const t=fa?{'team-title':'تیم و مالکیت تحویل · پیش‌نویس آموزشی','team-mode-label':'نحوه همکاری','team-customer-label':'پروژه مشتری · رابط تحویل اختیاری','team-hats-title':'نقش‌ها و شیوه تعامل','team-deliverables-title':'تحویل‌دادنی، مالک پاسخگو و بازبین','team-draft-label':'پیش‌نویس JSON نقش‌ها و مالکیت'}:{'team-title':'Team & ownership · educational draft','team-mode-label':'Working mode','team-customer-label':'Client project · optional customer-delivery interface','team-hats-title':'Hats and interaction modes','team-deliverables-title':'Deliverables, accountable owner and reviewer','team-draft-label':'Copyable team ownership JSON'};
  for(const [id,value] of Object.entries(t))$(id).textContent=value;
  $('team-note').textContent=config.teamOverlay.limits[lang];
  $('team-mode').options[0].textContent=fa?'فردی · ترکیب نقش‌ها':'Solo · combine hats';
  $('team-mode').options[1].textContent=fa?'سازمانی · تفکیک با دلیل':'Enterprise · justify separation';
  $('team-status').textContent=d.blueprint_id?(fa?'الگوی منتخب: ':'Selected blueprint: ')+d.blueprint_id+' · '+d.primary_hat+' · REVIEW_REQUIRED · HOLD':(fa?'الگوی معتبر انتخاب کنید. ':'Select a valid blueprint. ')+'REVIEW_REQUIRED · HOLD';
  listItems('team-hats',[...d.hat_types.map(h=>h[lang]+(h.id===d.primary_hat?(fa?' · نقش اصلی':' · primary hat'):'')+ ' ('+h.id+')'),(fa?'شیوه تعامل: ':'Interaction modes: ')+d.interaction_modes.join(', ')]);
  listItems('team-deliverables',d.deliverables.map(x=>x.artifact[lang]+' — DRI: '+x.dri_role+' · '+(fa?'بازبین: ':'Reviewer: ')+x.reviewer_role+' · '+x.evidence_required[lang]));
  $('team-skills').textContent=(fa?'حوزه‌های مهارتی پیشنهادی (نه نصب‌شده): ':'Suggested skill topics (not installed): ')+(d.skill_categories||[]).join(', ');
  sourceLinks('team-sources',d.sources);$('team-draft').value=JSON.stringify(d,null,2);
 }
 function renderSecurity(){
  const d=makeSecurityDraft(config,selected(),$('blueprint-select').value||null),fa=lang==='fa';
  const labels=fa?{'security-title':'پذیرش اجباری امنیت','security-note':config.securityOverlay.limits.fa+' '+config.securityOverlay.licensing_note.fa,'security-common-title':'دروازه‌های مشترک · اجباری','security-layers-title':'دروازه‌های اختصاصی و بررسی کاربردپذیری','security-tools-title':'ابزار و موضوع مهارتی · نصب احراز نشده','security-draft-label':'پیش‌نویس امنیت JSON','security-details-summary':'جزئیات لایه‌ها و ابزارها'}:{'security-title':'Mandatory security acceptance','security-note':config.securityOverlay.limits.en+' '+config.securityOverlay.licensing_note.en,'security-common-title':'Common gates · required','security-layers-title':'Layer gates and applicability review','security-tools-title':'Tools and skill topics · installation unverified','security-draft-label':'Copyable security plan JSON','security-details-summary':'Layer and tool details'};
  for(const [id,t] of Object.entries(labels))$(id).textContent=t;
  const labelsFor={REQUIRED:fa?'اجباری':'REQUIRED',REVIEW_REQUIRED:fa?'بررسی کاربردپذیری':'REVIEW REQUIRED'};
  $('security-release').textContent=fa?'وضع انتشار: HOLD — هیچ شاهد اجرایی در این فرم ثبت نمی‌شود.':'Release: HOLD — this form records no execution evidence.';
  listItems('security-common',d?d.common.map(g=>g.id+' · '+g.title[lang]+' — '+g.required_evidence[lang]):[]);
  listItems('security-layers',d?d.layers.flatMap(l=>l.gates.map(g=>l.title[lang]+' · '+labelsFor[l.applicability]+' · '+g.id+' — '+g.title[lang]+' — '+g.required_evidence[lang])):[]);
  listItems('security-tools',d?d.tools.filter(t=>t.selected_for_required_layer).map(t=>t.name+' — '+t.purpose[lang]+' · '+t.limits[lang]):[]);
  sourceLinks('security-sources',d?d.sources:[]);$('security-draft').value=d?JSON.stringify(d,null,2):'';renderTeam();
 }
 function selected(){return Array.from($('profiles').selectedOptions).map(o=>o.value)}
 function render(){
  const p=makePlan(config,selected(),$('project').value,$('source').value,$('mode').value,$('task').value,lang,$('blueprint-select').value||null,$('blueprint-tier').value);
  $('commands').value=p.commands;$('prompt').value=p.prompt;$('skill-list').replaceChildren(...p.names.map(v=>{const el=document.createElement('li');el.textContent=v;return el}));
 }
 function renderOverview(){
  const fa=lang==='fa';
  const labels=fa?{'overview-toggle':'نمای کلی پروژه · اختیاری','overview-title':'برنامه‌ریزی پروژه در یک نگاه','overview-note':'تنظیمات راهنمای مرجع عمومی را مرور کنید. اعداد نشان‌دهنده تعداد موارد راهنما هستند، نه ابزار نصب‌شده یا آزمون پاس‌شده. بازبینی امنیت همچنان اجباری است.','overview-profiles-label':'پروفایل‌های پروژه','overview-profiles-hint':'انتخاب حوزه پروژه','overview-blueprints-label':'الگوهای ساختار','overview-blueprints-hint':'بررسی ساختار و سطح پروژه','overview-security-label':'دروازه‌های مشترک امنیت','overview-security-hint':'اجباری · وضعیت انتشار HOLD','overview-seo-label':'پوشش‌های سئو','overview-seo-hint':'بازبینی سئوی فنی'}:{'overview-toggle':'Project overview · optional','overview-title':'Plan your project at a glance','overview-note':'Explore the public reference configuration. These counts describe the guide, not installed tools or completed tests. Every security review remains mandatory.','overview-profiles-label':'Project profiles','overview-profiles-hint':'Choose your scope','overview-blueprints-label':'Structure blueprints','overview-blueprints-hint':'Review structure and tier','overview-security-label':'Common security gates','overview-security-hint':'Required · release HOLD','overview-seo-label':'SEO platform overlays','overview-seo-hint':'Review technical SEO'};
  for(const [id,value] of Object.entries(labels))$(id).textContent=value;
  for(const [id,value] of Object.entries({'overview-profiles-count':Object.keys(config.profiles).length,'overview-blueprints-count':config.projectBlueprints.length,'overview-security-count':config.securityOverlay.common.length,'overview-seo-count':config.seoOverlay.platforms.length}))$(id).textContent=String(value);
 }
 function localize(){
   const prev=selected();document.documentElement.lang=lang;document.documentElement.dir=lang==='fa'?'rtl':'ltr';$('language').textContent=lang==='fa'?'English':'فارسی';$('language').setAttribute('aria-label',lang==='fa'?'English — تغییر زبان':'فارسی — Change language');
   const shell=lang==='fa'?{'skip':'رفتن به تنظیم پروژه','crumb-current':'آماده‌سازی پروژه','hero-kicker':'مهندسی پروژه','hero-title':'آماده‌سازی یکپارچه پروژه و مهارت‌های Native اطلس','start':'تنظیم پروژه','browse-skills':'مشاهده مهارت‌ها','nav-catalogue':'کاتالوگ','nav-compare':'مقایسه','nav-profiles':'پروفایل‌ها','nav-bootstrap':'آماده‌سازی پروژه','nav-guide':'راهنما'}:{'skip':'Skip to configurator','crumb-current':'Project Bootstrap','hero-kicker':'Project engineering','hero-title':'Atlas Universal Project Bootstrap & Native Skills','start':'Configure project','browse-skills':'Browse skills','nav-catalogue':'Catalogue','nav-compare':'Compare','nav-profiles':'Profiles','nav-bootstrap':'Project Bootstrap','nav-guide':'Guide'};
   for(const [id,value] of Object.entries(shell)){if($(id))$(id).textContent=value}
   const dict=labels[lang];for(const k of Object.keys(dict)){const id=k.replace(/[A-Z]/g,c=>'-'+c.toLowerCase());$(id).textContent=dict[k]}
   $('scope-badge').textContent=config.scope[lang];$('boundary').textContent=config.boundary[lang];$('source-label').textContent=config.sourceLabel[lang];$('registry-note').textContent=config.registryNote[lang];
   $('mode').options[0].textContent=lang==='fa'?'پروژه جدید':'New project';$('mode').options[1].textContent=lang==='fa'?'ادامه پروژه':'Resume project';
   $('profiles').replaceChildren(...Object.keys(config.profiles).map(p=>{const o=document.createElement('option');o.value=p;o.textContent=(config.profileLabels[p]?.[lang]||p)+' · '+p;o.selected=prev.length?prev.includes(p):p==='fullstack';return o}));
   $('registry').replaceChildren(...config.registry.map(v=>{const li=document.createElement('li');li.textContent=v;return li}));
   $('modules').replaceChildren(...config.modules.map(m=>{const sec=document.createElement('section'),h=document.createElement('h2'),p=document.createElement('p');sec.className='card';h.textContent=m.title[lang];p.textContent=m.text[lang];sec.append(h,p);return sec}));
   document.querySelectorAll('.copy').forEach(b=>{b.textContent=copyText[lang];const label=document.querySelector('label[for="'+b.dataset.copy+'"]');b.setAttribute('aria-label',copyText[lang]+' '+(label?.textContent||b.dataset.copy))});render();renderEnvironment();renderStack();renderBlueprints();renderSeo();renderSecurity();renderOverview();document.querySelectorAll('.copy').forEach(b=>{const label=document.querySelector('label[for="'+b.dataset.copy+'"]');b.setAttribute('aria-label',copyText[lang]+' '+(label?.textContent||b.dataset.copy))});
 }
 $('language').addEventListener('click',()=>{lang=lang==='en'?'fa':'en';try{localStorage.setItem('atlas-ui-language',lang)}catch(_){};const u=new URL(location.href);u.searchParams.set('lang',lang);history.replaceState(null,'',u.href);localize()});
 for(const id of ['project','source','task','mode','profiles'])$(id).addEventListener('input',render);
 $('profiles').addEventListener('input',renderStack);
 $('profiles').addEventListener('input',renderBlueprints);
 $('profiles').addEventListener('input',renderSecurity);
 $('blueprint-select').addEventListener('change',()=>{updateBlueprintDraft();renderSecurity();render()});
 $('blueprint-tier').addEventListener('change',()=>{updateBlueprintDraft();renderTeam();render()});
 $('team-mode').addEventListener('change',renderTeam);
 $('team-customer').addEventListener('change',renderTeam);
 $('seo-platform').addEventListener('change',updateSeoDraft);
 for(const k of Object.keys(environmentOptions))$('stack-'+k).addEventListener('change',updateStackDraft);
 document.querySelectorAll('[data-copy]').forEach(b=>b.addEventListener('click',async()=>{const el=$(b.dataset.copy);try{await navigator.clipboard.writeText(el.value);$('copy-status').textContent=lang==='fa'?'کپی شد':'Copied'}catch{el.focus();el.select();$('copy-status').textContent=lang==='fa'?'متن را دستی کپی کنید':'Copy the selected text manually'}}));
 localize();
}
