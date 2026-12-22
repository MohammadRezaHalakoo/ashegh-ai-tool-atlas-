const assert=require('node:assert/strict');
const {makePlan,quote,cleanPath,eligibleStackCandidates,makeStackDraft}=require('./ui.js');
const config=require('./config.json');
assert.equal(quote("a'b"),"'a'\\''b'");
assert(!cleanPath("relative"));assert(!cleanPath("/a\nwhoami"));
for(const lang of ['en','fa']){
 const a=makePlan(config,['fullstack','security'],"/tmp/a'b","/tmp/source",'new','test',lang);
 assert(a.commands.includes("'/tmp/a'\\''b'"));
 assert(a.commands.includes('git -C "$PROJECT" init'));
 assert(a.prompt.includes('test'));assert(a.names.length>=4);
 const b=makePlan(config,['fullstack'],'/tmp/project','/tmp/source','resume','task',lang);
 assert(!b.commands.includes(' init'));assert(b.commands.includes('status --short'));
 assert(b.commands.includes('codex'));
 if(config.private){assert(b.commands.includes('atlas_runtime.skills doctor'));assert(b.commands.includes('# python3 -m atlas_runtime.skills install'));assert(!makePlan(config,['core'],'/tmp/p','/tmp/s','resume','',lang).commands.includes('--scope project'))}
 else {assert(b.commands.includes('# cp -R'));assert(!b.commands.includes('atlas_runtime.skills'));assert(!b.commands.includes('git clone'))}
 assert.equal(makePlan(config,['unknown'],'/tmp/p','/tmp/s','resume','',lang).prompt,'');
}
console.log('Bootstrap JS tests passed: bilingual generation, new/resume, path quoting, profile scope and review gates');

const publicCatalog=require('../data/public_examples.json');
const publicById=new Map(publicCatalog.items.map(x=>[x.id,x]));
assert.equal(new Set(config.stackCandidates.map(x=>x.id)).size,config.stackCandidates.length);
for(const c of config.stackCandidates){
 const item=publicById.get(c.id);assert(item);assert.equal(c.source,item.url);assert.equal(c.name,item.name);assert.equal(c.sourceStatus,publicCatalog.review_status);
 assert(c.profiles.length>0&&c.profiles.every(p=>Object.hasOwn(config.profiles,p)));
 assert(c.prerequisite.en&&c.prerequisite.fa);
}
assert.deepEqual(eligibleStackCandidates(config,['unknown']),[]);
const opts=eligibleStackCandidates(config,['ai']);
const runtimes=opts.filter(c=>c.role==='model_runtime');
assert(runtimes.length>=2);
const d=makeStackDraft(config,['ai','unknown'],[...runtimes.map(c=>c.id),'github:fake/tool',runtimes[0].id]);
assert.equal(d.candidates.length,runtimes.length);
assert.deepEqual(d.profiles,['ai']);assert.equal(d.compatibility,'UNKNOWN');
assert.equal(d.potential_overlap.length,1);assert.equal(d.potential_overlap[0].status,'REVIEW_NEEDED_NOT_CONFIRMED_CONFLICT');
assert(d.candidates.every(c=>c.compatibility==='UNKNOWN'&&c.review_status==='NOT_RUN'&&c.runtime_status==='NOT_RUN'&&c.version_pin==='NOT_SELECTED'));
assert.equal(d.installation_authorized,false);
assert.equal(d.draft_type,'NON_EXECUTABLE_RESEARCH_REFERENCE_DRAFT');
assert.equal(d.unchecked_review_steps.length,5);
assert(!JSON.stringify(d).includes('git clone'));assert(!JSON.stringify(d).includes('/home/user'));
assert.equal(makeStackDraft(config,['frontend'],runtimes.map(c=>c.id)).candidates.length,0);
console.log('Bootstrap draft tests passed: source identity, profile scope, deduplication, unknown compatibility, overlap warning, non-executable export');
const pins=new Map(require('../data/public_pinned_evidence.json').items.map(x=>[x.id,x]));
for(const c of config.stackCandidates){
 const p=pins.get(c.id);
 assert.equal(c.evidence.source_pin,p?.source_pin??null);
 assert.deepEqual(c.evidence.documentation,p?.documentation.map(x=>x.url)??[]);
 assert.equal(c.evidence.status,p?'PINNED_PUBLIC_REFERENCE':'NO_PUBLIC_PIN_RECORDED');
}
const sdd=makeStackDraft(config,['ai'],['github:github/spec-kit','github:ollama/ollama'],{host:'codex',compute:'cpu_only',data:'private',network:'offline'});
assert.equal(sdd.schema_version,'1.1');
assert.equal(sdd.candidates[0].version_pin,'NOT_SELECTED');
assert(sdd.sdd.includes('CONSTITUTION')&&sdd.sdd.includes('REVIEW_AND_TEST'));
for(const flag of ['CPU_MODEL_MEMORY_AND_LATENCY_REVIEW','PRIVATE_DATA_FLOW_AND_DISCLOSURE_REVIEW','OFFLINE_DEPENDENCIES_AND_REMOTE_SERVICE_REVIEW','HOST_SKILL_DISCOVERY_AND_INTEGRATION_REVIEW','MISSING_PUBLIC_PIN_REVIEW'])assert(sdd.review_flags.includes(flag));
assert(!sdd.review_flags.includes('ENVIRONMENT_INPUT_INCOMPLETE'));
assert.equal(sdd.installation_authorized,false);
assert.equal(makeStackDraft(config,['ai'],[],{host:'<script>'}).environment.host,'unknown');
assert.equal(makeStackDraft(config,['security'],['github:github/spec-kit']).sdd,null);
console.log('Phase 5 environment + source pin + optional SDD boundaries passed');
