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
const {eligibleBlueprints,makeBlueprintDraft,makeSeoDraft,makeSecurityDraft,makeExecutionSummary}=require('./ui.js');
assert.equal(config.projectBlueprints.length,14);
assert.equal(new Set(config.projectBlueprints.map(b=>b.id)).size,14);
const addedBlueprintIds=['devops-iac-opentofu','database-postgres-migrations','security-assurance-asvs','python-cli-core','mobile-expo-react-native','api-contract-openapi','async-events-asyncapi','ml-lifecycle-mlflow','observability-otel','wordpress-block-theme'];
assert.deepEqual(config.projectBlueprints.slice(4).map(b=>b.id),addedBlueprintIds);
assert.deepEqual(eligibleBlueprints(config,['mobile']).map(b=>b.id),['mobile-expo-react-native']);
assert.equal(makeBlueprintDraft(config,['mobile'],'frontend-react-ts','mvp'),null);
assert.deepEqual(config.profiles.mobile,['frontend','security','testing evidence']);
assert.deepEqual(eligibleBlueprints(config,['bad']),[]);
assert.equal(makeBlueprintDraft(config,['frontend'],'ai-agent-rag','mvp'),null);
for(const b of config.projectBlueprints){
 const a=makeBlueprintDraft(config,b.profiles,b.id,'mvp'),z=makeBlueprintDraft(config,b.profiles,b.id,'production');
 assert.deepEqual(makeBlueprintDraft(config,b.profiles,b.id,'invalid'),a);
 assert.deepEqual(z.tree.slice(0,a.tree.length),a.tree);
 assert(z.tree.length>a.tree.length && z.acceptance.length>a.acceptance.length);
 assert.equal(new Set(z.tree.map(t=>t.path)).size,z.tree.length);
 assert(z.tree.every(t=>!t.path.startsWith('/')&&t.en&&t.fa));
 assert(z.source_references.every(r=>/^[a-f0-9]{40}$/.test(r.pin)&&/^[a-f0-9]{40}$/.test(r.readme_blob)&&/^[a-f0-9]{40}$/.test(r.license_blob)&&r.url.endsWith(r.pin)));
 assert.equal(z.runtime_status,'NOT_RUN');assert.equal(z.installation_authorized,false);
 if(addedBlueprintIds.includes(b.id)){assert(z.token_minimal.en&&z.token_minimal.fa);assert(z.source_references.every(r=>r.readme_path&&r.license_path))}else assert(z.token_minimal.en&&z.token_minimal.fa);
}
assert.equal(makeSeoDraft(config,'bad'),null);
assert.equal(config.seoOverlay.platforms.length,4);
for(const p of config.seoOverlay.platforms){
 const d=makeSeoDraft(config,p.id);
 assert.equal(d.indexing_status,'UNKNOWN');assert.equal(d.runtime_status,'NOT_RUN');assert.equal(d.installation_authorized,false);
 assert(d.checks.some(c=>c.id==='CANONICAL') && d.checks.some(c=>c.id==='VITALS') && d.checks.some(c=>c.id==='ROBOTS'));
 assert(d.sources.every(x=>x.url.startsWith('https://')));
 assert(d.paths.length>=3&&d.checks.every(c=>c.en&&c.fa));
}
for(const b of config.projectBlueprints.slice(9)){assert(b.source_references.every(r=>r.reference_blobs?.length&&r.reference_blobs.every(x=>/^[0-9a-f]{40}$/.test(x.blob))))}
console.log('14 reference blueprints and four SEO platform overlays: all checks PASS');

assert.equal(config.securityOverlay.mandatory,true);
assert.equal(config.securityOverlay.common.length,7);
assert.equal(config.securityOverlay.layers.length,9);
assert.equal(new Set([...config.securityOverlay.common,...config.securityOverlay.layers.flatMap(l=>l.gates)].map(g=>g.id)).size,25);
assert.equal(makeSecurityDraft(config,['unknown']),null);
for(const profile of Object.keys(config.profiles)){
 const d=makeSecurityDraft(config,[profile]);
 assert.equal(d.release_status,'HOLD');assert.equal(d.runtime_status,'NOT_RUN');assert.equal(d.installation_authorized,false);
 assert(d.common.every(g=>g.applicability==='REQUIRED'&&g.status==='NOT_RUN'));
 assert(d.layers.every(l=>['REQUIRED','REVIEW_REQUIRED'].includes(l.applicability)&&l.gates.every(g=>g.status==='NOT_RUN')));
 assert.equal(d.layers.find(l=>l.id==='supply-chain').applicability,'REQUIRED');
 assert(d.tools.every(t=>['NOT_VERIFIED','ARTIFACT_VERIFIED_NOT_EXECUTED'].includes(t.installation_status)&&t.runtime_status==='NOT_RUN'));
 assert(makePlan(config,[profile],'/tmp/p','/tmp/s','new','test','en').names.includes('security'));
 assert(makePlan(config,[profile],'/tmp/p','/tmp/s','new','test','fa').prompt.includes('امنیت اجباری'));
}
for(const b of config.projectBlueprints){
 const sec=makeBlueprintDraft(config,b.profiles,b.id,'production').security;
 assert.equal(sec.mandatory,true);assert.equal(sec.release_status,'HOLD');assert.equal(sec.required_common.length,7);assert.equal(sec.layer_review.length,9);
}
console.log('Mandatory security plan: every profile, 25 controls, HOLD and non-execution boundaries PASS');

assert.equal(config.executionOverlay.phases.length,6);
assert.equal(makeExecutionSummary(config,['bad']),null);
for(const p of Object.keys(config.profiles)){
 const d=makeExecutionSummary(config,[p]);
 assert.equal(d.runtime_status,'NOT_RUN');assert.equal(d.installation_authorized,false);
 assert(d.required_contracts.includes('security_acceptance'));
 assert(d.phase_ids.includes('GRAPH_MEMORY')&&d.phase_ids.includes('HARNESS')&&d.phase_ids.includes('TOKEN'));
 assert(makePlan(config,[p],'/tmp/p','/tmp/s','new','test','en').prompt.includes('canonical private blueprint'));
}
for(const b of config.projectBlueprints){
 const d=makeBlueprintDraft(config,b.profiles,b.id,'mvp');
 assert.equal(d.execution.draft_type,'NON_EXECUTABLE_PROJECT_HANDOFF');
 assert(d.execution.required_contracts.includes('canonical_project_blueprint'));
 assert.equal(d.execution.installation_authorized,false);
}
console.log('Canonical handoff: six phases, every profile, bounded deployment and private boundary PASS');

for(const [id,p,required] of [['wordpress-block-theme','frontend',['backend','api','database']],['ai-agent-rag','core',['ai','database']],['async-events-asyncapi','core',['devops']],['ml-lifecycle-mlflow','core',['ai']]]){
 const d=makeSecurityDraft(config,[p],id);
 assert.equal(d.blueprint_id,id);
 for(const l of required)assert.equal(d.layers.find(x=>x.id===l).applicability,'REQUIRED');
 assert.equal(makeBlueprintDraft(config,[p],id,'mvp').security.blueprint_id,id);
}
assert.equal(makeSecurityDraft(config,['frontend'],'ai-agent-rag'),null);
console.log('Canonical blueprint security layer propagation (no downgrade) PASS');
const wpRoute=makeBlueprintDraft(config,['frontend'],'wordpress-block-theme','production').execution;
assert.equal(wpRoute.blueprint_id,'wordpress-block-theme');
assert(wpRoute.capability_topics.includes('backend engineering')&&wpRoute.capability_topics.includes('database engineering'));
console.log('Canonical blueprint layer skill routing PASS');

// Team ownership contract: all blueprints, no implicit staffing or release clearance.
const {makeTeamDraft}=require('./ui.js');
assert.equal(config.teamOverlay.schema_version,'atlas-team-ownership/v1');
assert.deepEqual(Object.keys(config.teamOverlay.mapping).sort(),config.projectBlueprints.map(x=>x.id).sort());
assert.equal(config.teamOverlay.hat_types.length,4);
assert.deepEqual(config.teamOverlay.interaction_modes,['collaboration','x-as-a-service','facilitating']);
for(const bp of config.projectBlueprints)for(const mode of ['solo','enterprise'])for(const tier of ['mvp','production']){
 const d=makeTeamDraft(config,[bp.profiles[0]],bp.id,mode,false,tier);
 assert.equal(d.blueprint_id,bp.id);
 assert.equal(d.mode,mode);assert.equal(d.tier,tier);
 assert.equal(d.primary_hat,config.teamOverlay.mapping[bp.id].primary_hat);
 assert.equal(d.security_controls.length,25);
 assert.equal(new Set(d.security_controls.map(x=>x.id)).size,25);
 assert(d.required_security_gate_ids.includes('SEC-01'));
 assert(d.security_controls.every(x=>x.status==='NOT_RUN'));
 assert(d.deliverables.every(x=>typeof x.dri_role==='string'&&x.dri_role&&x.reviewer_role!==x.dri_role&&x.acceptance_refs.length));
 assert.equal(d.independent_security_qa_review,'REVIEW_REQUIRED');
 assert.equal(d.staff_assignment,'NOT_ASSIGNED');
 assert.equal(d.release_status,'HOLD');assert.equal(d.runtime_status,'NOT_RUN');assert.equal(d.installation_authorized,false);
 assert(!d.deliverables.some(x=>x.id==='customer-delivery-interface'));
}
const teamFast=makeTeamDraft(config,['backend'],'backend-fastapi','solo',true,'production');
assert.equal(teamFast.primary_hat,'product-stream');
assert(teamFast.deliverables.some(x=>x.dri_role==='customer-delivery'));
assert.equal(teamFast.hat_types.length,4);assert(teamFast.blueprint_acceptance.length>1);
assert(teamFast.deliverables.find(x=>x.id==='security-acceptance').acceptance_refs.includes('SEC-API-01'));
const missingTeam=makeTeamDraft(config,['backend'],'unknown','enterprise',false);
assert.equal(missingTeam.blueprint_id,null);assert.equal(missingTeam.status,'REVIEW_REQUIRED');assert.equal(missingTeam.release_status,'HOLD');
assert.equal(missingTeam.deliverables.length,0);
assert.equal(makeTeamDraft(config,['mobile'],'backend-fastapi').blueprint_id,null);
console.log('Team ownership: exact 14 blueprints, 56 mode/tier plans, role and mandatory security preservation, customer interface, unresolved unknown');
