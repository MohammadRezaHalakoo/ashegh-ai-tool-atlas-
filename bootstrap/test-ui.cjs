const assert=require('node:assert/strict');
const {makePlan,quote,cleanPath}=require('./ui.js');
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
