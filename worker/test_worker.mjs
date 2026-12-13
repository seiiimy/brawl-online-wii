// Run with Node 22+ from worker/. No service credentials or network.
import {readFileSync} from "node:fs";
import {webcrypto} from "node:crypto";
import assert from "node:assert/strict";
const channel=webcrypto.getRandomValues(new Uint8Array(32));
const key=await webcrypto.subtle.importKey("raw",channel,{name:"HMAC",hash:"SHA-256"},false,["sign","verify"]);
const source=readFileSync("worker.js","utf8").replace(/^import .*;$/gm,"").replace("export {WiiPublisher};","").replace("export default {","return {");
const pack=Uint8Array.of(0,0,0,0,0,0,0,7,42,43).buffer;
const handler=new Function("crypto","channel","checker","game","launcher","prep","prepClient","repairPart",source)(
  webcrypto,channel,pack,pack,pack,pack,channel,async(id,pos)=>{
    if(id!==3 || pos!==524288) throw Error("invalid part");
    return Uint8Array.of(7,8,9);
  });
let reports=0,last;
async function send(kind,version,words=[],bad=false,path="/v1"){
  const msg=new Uint8Array(64);
  msg.set(new TextEncoder().encode(kind));
  const view=new DataView(msg.buffer);
  view.setUint32(4,version);
  msg[11]=42;
  words.forEach((word,i)=>view.setUint32(16+4*i,word));
  msg.set(new Uint8Array(await webcrypto.subtle.sign("HMAC",key,msg.slice(0,32))),32);
  if(bad)msg[63]^=1;
  const r=await handler.fetch(new Request("https://test.invalid"+path,{method:"POST",headers:{"content-length":"64"},body:msg}),
    {REPORTS:{put:async(...args)=>{reports++;last=args;}}});
  if(r.status===404)return null;
  if(path==="/prep")return r.status===204?204:[...new Uint8Array(await r.arrayBuffer())];
  assert.equal(r.status,200);
  const reply=new Uint8Array(await r.arrayBuffer());
  assert(await webcrypto.subtle.verify("HMAC",key,reply.slice(-32),reply.slice(0,-32)));
  assert.deepEqual(reply.slice(8,16),msg.slice(8,16));
  assert.equal(new DataView(reply.buffer).getUint32(16),reply.length-52);
  return [new DataView(reply.buffer).getUint32(4),...reply.slice(20,-32)];
}
for(const kind of ["BWU1","BWG1"]){
  assert.deepEqual(await send(kind,6),[7,42,43]);
  assert.deepEqual(await send(kind,7),[7]);
  assert.deepEqual(await send(kind,9),[7]);
}
assert.deepEqual(await send("BWM1",321,[3,524288]),[524288,7,8,9]);
assert.equal(await send("BWM1",321,[3,524288],true),null);
assert.equal(await send("BWM1",321,[3,524288,1]),null);
assert.equal(await send("BWM1",320,[3,524288]),null);
assert.equal(await send("BWM1",321,[99,0]),null);
assert.deepEqual(await send("BWL2",1),[1,...new Uint8Array(pack)]);
assert.equal(await send("BWL2",2),null);
assert.equal(await send("BWL2",1,[1]),null);
assert.equal(await send("BWL2",1,[],true),null);
assert.equal(reports,0);
assert.deepEqual(await send("BWD1",7,[3,120,0,1]),[0]);
assert.equal(reports,1);
console.log("Update, report and repair framing passed");
assert.deepEqual(await send("BWP2",6,[],false,"/prep"),[...new Uint8Array(pack)]);
assert.equal(await send("BWP2",7,[],false,"/prep"),204);
assert.equal(await send("BWP2",6,[],true,"/prep"),null);
assert.equal(await send("BWU1",6,[],false,"/prep"),null);

for(let stage=1;stage<=13;stage++){
  assert.deepEqual(await send("BPT1",1,[stage]),[stage]);
  assert.match(last[0],/^play-[0-9a-f]{16}$/);
  const data=JSON.parse(last[1]);
  assert.deepEqual(Object.keys(data).sort(),["at","stage","version"]);
  assert.equal(data.stage,stage);
  assert.equal(last[2].expirationTtl,604800);
}
assert.equal(await send("BPT1",1,[0]),null);
assert.equal(await send("BPT1",1,[14]),null);
assert.equal(await send("BPT1",2,[1]),null);
assert.equal(await send("BPT1",1,[1,1]),null);
assert.equal(await send("BPT1",1,[1],true),null);
assert.equal(reports,14);
console.log("Play stage validation and retention passed");
