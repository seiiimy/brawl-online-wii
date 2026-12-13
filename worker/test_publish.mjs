import assert from "node:assert/strict";
import {allowed,WiiPublisher} from "./publisher.mjs";
import {webcrypto} from "node:crypto";
if(!globalThis.crypto) globalThis.crypto=webcrypto;
const ref="refs/heads/crossplay/input-session";
const id={repository:"seiiimy/brawl-online-wii",repository_id:"1493398107",repository_owner_id:"357441979",
  actor_id:"357441979",ref,event_name:"push",ref_type:"branch",
  workflow_ref:"seiiimy/brawl-online-wii/.github/workflows/publish-wii.yml@"+ref,
  runner_environment:"github-hosted",iss:"https://token.actions.githubusercontent.com",aud:"test",
  sha:"a".repeat(40),workflow_sha:"a".repeat(40),nbf:100,exp:400,run_id:"1"};
assert(allowed(id,120,"test"));
assert(allowed({...id,actor_id:"3076363"},120,"test"));
for(const field of Object.keys(id)) assert(!allowed({...id,[field]:"invalid"},120,"test"),field);
assert(!allowed(id,401,"test"));
assert(!allowed(id,120,"other"));
let row,material,ready;
const ctx={blockConcurrencyWhile:f=>{ready=f();},storage:{
  get:async()=>material,put:async(k,v)=>{material=v;},
  sql:{exec:(query,version,sha,actor,run,digest,packet)=>{
    if(query.startsWith("INSERT")) row={version,sha,actor,run,digest,packet};
    return {toArray:()=>row?[row]:[]};
  }}
}};
const signer=new WiiPublisher(ctx);
await ready;
const submit=(v,r)=>signer.fetch(new Request("https://internal/update",{method:"POST",
  headers:{"x-build":String(v),"x-sha":id.sha,"x-actor":id.actor_id,"x-run":String(r),"x-digest":"test"},
  body:new Uint8Array(800000)}));
assert.equal((await submit(13,1)).status,409);
assert.equal((await submit(12,2)).status,200);
assert.equal((await submit(12,3)).status,409);
assert.equal((await submit(13,1)).status,409);
const results=await Promise.all([submit(13,3),submit(13,4)]);
assert.deepEqual(results.map(x=>x.status).sort(),[200,409]);
const after=new WiiPublisher(ctx);
await ready;
assert.equal(after.pub,signer.pub);
console.log("Publisher identity, serialization, signer persistence and replay checks passed");
