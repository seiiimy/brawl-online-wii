// Run with Node 22.13+ from worker/. No release credentials or network.
import { DatabaseSync } from "node:sqlite";
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { WiiPublisher } from "./publisher.mjs";

const db=new DatabaseSync(":memory:");
let ready,material;
const storage={
  get:async()=>material,put:async(k,v)=>{material=v;},
  transactionSync(f){
    db.exec("BEGIN");
    try { f(); db.exec("COMMIT"); } catch(e) { db.exec("ROLLBACK"); throw e; }
  },
  sql:{exec(q,...args){
    const stmt=db.prepare(q);
    const rows=stmt.all(...args.map(x=>x instanceof ArrayBuffer?new Uint8Array(x):x));
    return {toArray:()=>rows.map(row=>Object.fromEntries(Object.entries(row).map(
      ([k,v])=>[k,v instanceof Uint8Array?v.slice().buffer:v])))};
  }}
};
const init=async()=>{
  const service=new WiiPublisher({storage,blockConcurrencyWhile:f=>{ready=f();}});
  await ready;
  return service;
};
let publisher=await init();
const submit=(v,data,game=false)=>publisher.fetch(new Request("https://internal/"+(game?"game-update":"update"),{
  method:"POST",body:data,headers:{"x-build":String(v),"x-run":String(v),"x-actor":"test","x-sha":"local","x-digest":"fixture"}}));
const channel=crypto.getRandomValues(new Uint8Array(32));
const key=await crypto.subtle.importKey("raw",channel,{name:"HMAC",hash:"SHA-256"},false,["sign","verify"]);
const source=readFileSync("worker.js","utf8").replace(/^import .*;$/gm,"").replace("export {WiiPublisher};","").replace("export default {","return {");
const handler=new Function("channel","prepClient","checker","game",source)(channel,channel,new ArrayBuffer(8),new ArrayBuffer(8));
const env={RELEASES:{idFromName:x=>x,get:()=>({fetch:url=>publisher.fetch(new Request(url))})}};
async function check(kind,version,expected,body) {
  const msg=new Uint8Array(64);
  msg.set(new TextEncoder().encode(kind));
  new DataView(msg.buffer).setUint32(4,version);
  msg.set(crypto.getRandomValues(new Uint8Array(8)),8);
  msg.set(new Uint8Array(await crypto.subtle.sign("HMAC",key,msg.slice(0,32))),32);
  const res=await handler.fetch(new Request("https://test.invalid/v1",{method:"POST",headers:{"content-length":"64"},body:msg}),env);
  assert.equal(res.status,200);
  const bytes=new Uint8Array(await res.arrayBuffer());
  assert(await crypto.subtle.verify("HMAC",key,bytes.slice(-32),bytes.slice(0,-32)));
  const view=new DataView(bytes.buffer);
  assert.equal(view.getUint32(4),expected);
  assert.deepEqual(bytes.slice(8,16),msg.slice(8,16));
  assert.equal(view.getUint32(16),bytes.length-52);
  if(!body) return assert.equal(bytes.length,52);
  assert.deepEqual(bytes.slice(84,-32),body);
  const signed=new Uint8Array(body.length+8);
  signed.set(new TextEncoder().encode(kind.startsWith("BWU")?"BWC1":"BWG1"));
  new DataView(signed.buffer).setUint32(4,expected);
  signed.set(body,8);
  assert(await crypto.subtle.verify({name:"ECDSA",hash:"SHA-256"},publisher.pair.publicKey,bytes.slice(20,84),signed));
}
// Optionally replay the real migration pair with an ephemeral test key.
if(process.argv.length>2) {
  const bridge=new Uint8Array(readFileSync(process.argv[2]));
  const next=new Uint8Array(readFileSync(process.argv[3]));
  assert(bridge.length+64<=1024*1024 && next.length+64>1024*1024);
  assert(Buffer.from(bridge).includes("BOWII-BUILD-TAG:41;"));
  assert(Buffer.from(bridge).includes("BWU2") && Buffer.from(bridge).includes("BWG3"));
  db.prepare("INSERT INTO live VALUES (1,40,'local','test','40','fixture',?)").run(new Uint8Array(128));
  assert.equal((await submit(41,bridge)).status,200);
  assert.equal((await submit(42,next)).status,200);
  publisher=await init();
  await check("BWU1",40,41,bridge);
  await check("BWU2",41,42,next);
  console.log("Verified local v40 request -> compatible launcher -> large DOL",bridge.length,next.length);
  db.exec("DELETE FROM live; DELETE FROM packet_parts");
}
const small=new Uint8Array(1024*1024-64).fill(7);
const preview=new Uint8Array(1514080).fill(31);
const big=new Uint8Array(4*1024*1024-64).fill(99);
for(let i=0;i<big.length;i+=65536) big[i]=i/65536;
assert.equal((await submit(12,preview)).status,409);
assert.equal((await submit(12,small)).status,200);
assert.equal((await submit(13,preview)).status,200);
await check("BWU1",11,12,small);
await check("BWU2",12,13,preview);
assert.equal((await submit(14,big)).status,200);
assert.equal((await submit(15,new Uint8Array(big.length+1))).status,403);
assert.equal((await submit(4,small,true)).status,200);
assert.equal((await submit(5,big,true)).status,200);
publisher=await init();
await check("BWU1",11,12,small);
await check("BWU1",12,12);
await check("BWU2",12,14,big);
await check("BWU2",14,14);
await check("BWG2",3,4,small);
await check("BWG3",4,5,big);
db.exec("CREATE TRIGGER fail_write BEFORE INSERT ON packet_parts WHEN NEW.pos=524288 BEGIN SELECT RAISE(ABORT,'simulated storage error'); END");
await assert.rejects(submit(15,preview),/simulated storage error/);
await check("BWU2",12,14,big);
assert.equal((await submit(15,small)).status,200);
await check("BWU2",14,15,small);
assert.equal(db.prepare("SELECT count(*) n FROM packet_parts WHERE product=1").get().n,0);
console.log("Verified legacy to large updates, 4 MiB signed app and game, oversize rejection, restart and rollback.");
