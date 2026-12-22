const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const text=fs.readFileSync(require('node:path').join(__dirname,'../backend/ai-worker.js'),'utf8');
const start=text.indexOf('async function handleLeadStatus(');
const end=text.indexOf('\nexport default {',start);
assert(start>=0&&end>start);
let row={status:'sent'}, allowed=true, dbAvailable=true, count=0;
const context={
  ALLOWED:/^https:\/\/([a-z0-9-]+\.)?equipcngroup\.com$/,
  json:(data,status,origin)=>new Response(JSON.stringify(data),{status,headers:{'Content-Type':'application/json','Access-Control-Allow-Origin':origin}}),
  rateOk:async()=>allowed,
  db:async()=>dbAvailable?{prepare(sql){assert.equal(sql,'SELECT status FROM leads WHERE id=?');return {bind(id){assert.match(id,/^L[0-9a-f]{32}$/);return {first:async()=>{count++;return row}}}}}}:null,
  Response, URL
};
vm.runInNewContext(text.slice(start,end),context);
const valid='https://worker.example/lead/status?id=L1234567890abcdef1234567890abcdef';
const check=async (origin='https://equipcngroup.com',u=valid)=>context.handleLeadStatus({}, {},origin,new URL(u));
(async()=>{
 let r=await check();assert.equal(r.status,200);assert.equal(r.headers.get('Cache-Control'),'no-store');assert.deepEqual(await r.json(),{ok:true,status:'sent',crm:true});
 row={status:'pending'};r=await check();assert.deepEqual(await r.json(),{ok:true,status:'pending',crm:false});
 row=null;r=await check();assert.equal(r.status,404);
 r=await check('https://unrelated.example');assert.equal(r.status,403);
 r=await check(undefined,'https://worker.example/lead/status?id=phone123456');assert.equal(r.status,400);
 dbAvailable=false;r=await check();assert.equal(r.status,503);
 dbAvailable=true;allowed=false;r=await check();assert.equal(r.status,429);
 assert.equal(count,3);
 console.log('PASS: Worker status endpoint validates origin/opaque ID, rate limits, exposes only status, handles unavailable and unknown leads');
})().catch(e=>{console.error(e);process.exitCode=1});
