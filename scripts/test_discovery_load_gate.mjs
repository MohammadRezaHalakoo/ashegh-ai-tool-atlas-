import test from 'node:test';
import assert from 'node:assert/strict';
import {createSingleFlight} from '../src/lib/discovery-load.ts';
const deferred=()=>{let resolve,reject;const promise=new Promise((a,b)=>{resolve=a;reject=b});return{promise,resolve,reject}};
test('simultaneous events issue one catalogue pair; successful completion stays cached while React commit is delayed',async()=>{
 const gate=createSingleFlight();let calls=0;const slow=deferred();const load=()=>{calls++;return slow.promise};
 const a=gate.run(load),b=gate.run(load);assert.equal(a.started,true);assert.equal(b.started,false);assert.equal(a.promise,b.promise);
 await Promise.resolve();assert.equal(calls,1);slow.resolve(['catalogue','evidence']);await a.promise;
 const c=gate.run(load);assert.equal(c.started,false);assert.equal(c.promise,a.promise);assert.deepEqual(await c.promise,['catalogue','evidence']);assert.equal(calls,1);
});
test('failed request releases cache, explicit retry is single-flight, then retains success',async()=>{
 const gate=createSingleFlight();let calls=0;const first=deferred();const a=gate.run(()=>{calls++;return first.promise});await Promise.resolve();first.reject(new Error('network'));await assert.rejects(a.promise,/network/);
 const second=deferred();const retry=()=>{calls++;return second.promise};const b=gate.run(retry),c=gate.run(retry);assert.equal(b.started,true);assert.equal(c.started,false);assert.equal(b.promise,c.promise);await Promise.resolve();assert.equal(calls,2);second.resolve('ok');assert.equal(await b.promise,'ok');assert.equal(gate.run(retry).started,false);assert.equal(calls,2);
});
test('synchronous loader throw rejects and releases cache without unhandled rejection',async()=>{
 const gate=createSingleFlight();const first=gate.run(()=>{throw Error('sync failure')});await assert.rejects(first.promise,/sync failure/);const retry=gate.run(()=>Promise.resolve('ok'));assert.equal(retry.started,true);assert.equal(await retry.promise,'ok');
});
