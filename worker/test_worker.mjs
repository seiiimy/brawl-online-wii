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
let reports=0;
async function send(kind,version,words=[],bad=false,path="/v1",releases){
  const msg=new Uint8Array(64);
  msg.set(new TextEncoder().encode(kind));
  const view=new DataView(msg.buffer);
  view.setUint32(4,version);
  msg[11]=42;
  words.forEach((word,i)=>view.setUint32(16+4*i,word));
  msg.set(new Uint8Array(await webcrypto.subtle.sign("HMAC",key,msg.slice(0,32))),32);
  if(bad)msg[63]^=1;
  const r=await handler.fetch(new Request("https://test.invalid"+path,{method:"POST",headers:{"content-length":"64"},body:msg}),
    {RELEASES:releases,REPORTS:{put:async()=>{reports++;}}});
  if(r.status===404)return null;
  if(path==="/prep")return r.status===204?204:[...new Uint8Array(await r.arrayBuffer())];
  assert.equal(r.status,200);
  const reply=new Uint8Array(await r.arrayBuffer());
  assert(await webcrypto.subtle.verify("HMAC",key,reply.slice(-32),reply.slice(0,-32)));
  assert.deepEqual(reply.slice(8,16),msg.slice(8,16));
  assert.equal(new DataView(reply.buffer).getUint32(16),reply.length-52);
  return [new DataView(reply.buffer).getUint32(4),...reply.slice(20,-32)];
}
const live={idFromName:x=>x,get:()=>({fetch:async url=>{
  assert.equal(url,"https://internal/game-small");
  return new Response(Uint8Array.of(66,87,71,49,0,0,0,8,11,22));
}})};
assert.deepEqual(await send("BWG2",7,[],false,"/v1",live),[8,11,22]);
assert.deepEqual(await send("BWG2",8,[],false,"/v1",live),[8]);
assert.deepEqual(await send("BWG1",6,[],false,"/v1",live),[7,42,43]);
for(const kind of ["BWU1","BWG1","BWG2"]){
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
const ticket=(await send("BWD2",42,[6,120,0,1])).slice(1);
assert.equal(ticket.length,32);
let saved;
async function logEvent(type, tamper=false) {
  const body=new Uint8Array(80);
  body.set(ticket);
  if(tamper) body[31]^=1;
  const v=new DataView(body.buffer);
  [1,type,111,5,4,3000,2,0x80012344].slice(0,type===2?8:6).forEach((n,i)=>v.setUint32(32+4*i,n));
  return (await handler.fetch(new Request("http://test.invalid/v1/game-report",
    {method:"POST",headers:{"content-length":"80"},body}),
    {REPORTS:{put:async(k,b,o)=>{saved=[k,JSON.parse(b),o]}}})).status;
}
assert.equal(await logEvent(2,true),404);
assert.equal(await logEvent(3),404);
for(const [i,name] of ["game","freeze","crash"].entries()) {
  assert.equal(await logEvent(i),204);
  assert(saved[0].startsWith(name+"-"));
  assert.deepEqual(saved[1],saved[2].metadata);
  assert.equal(saved[1].pc,i===2?0x80012344:0);
}
console.log("Game, freeze and crash routes verified");
