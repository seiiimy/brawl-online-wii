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
let rows={},material,ready;
const ctx={blockConcurrencyWhile:f=>{ready=f();},storage:{
  transactionSync:f=>f(),get:async()=>material,put:async(k,v)=>{material=v;},
  sql:{exec:(query,version,sha,actor,run,digest,packet)=>{
    const id=query.match(/(?:VALUES [(]|id=)([1234])/ )?.[1];
    if(query.startsWith("INSERT")) rows[id]={version,sha,actor,run,digest,packet};
    const row=rows[id];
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
const game=async(v,r)=>after.fetch(new Request("https://internal/game-update",{method:"POST",
  headers:{"x-build":String(v),"x-sha":id.sha,"x-actor":id.actor_id,"x-run":String(r),"x-digest":"game"},
  body:new Uint8Array(470000)}));
assert.equal((await game(5,5)).status,409);
const response=await game(4,5);
assert.equal(response.status,200);
assert.equal((await game(4,6)).status,409);
assert.equal((await game(5,4)).status,409);
const bytes=new Uint8Array(await response.arrayBuffer());
assert.equal(new TextDecoder().decode(bytes.slice(0,4)),"BWG1");
const signed=new Uint8Array([...bytes.slice(0,8),...bytes.slice(72)]);
const verify=()=>crypto.subtle.verify({name:"ECDSA",hash:"SHA-256"},after.pair.publicKey,bytes.slice(8,72),signed);
assert(await verify());
signed[2]=67;
assert(!(await verify()));
assert.equal(rows[1].version,13);
assert.equal(rows[2].version,4);
assert.deepEqual(await (await after.fetch(new Request("https://internal/game-current"))).arrayBuffer(),bytes.buffer);
console.log("Checker and gameplay signing, independent versions, persistence and replay checks passed");
