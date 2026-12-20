import {publish,WiiPublisher} from "./publisher.mjs";
export {WiiPublisher};
import {repairPart} from "./repair.mjs";
// Neither the pairing key nor the release signing key is a server credential.
import channel from "./channel.bin";
import checker from "./checker.bin";
import launcher from "./launcher.bin";
import prep from "./prep.bin";
import prepClient from "./prep-client.bin";
import game from "./game.bin";

const prepKey=crypto.subtle.importKey("raw",prepClient,{name:"HMAC",hash:"SHA-256"},false,["verify"]);
const key=crypto.subtle.importKey("raw", channel, {name:"HMAC", hash:"SHA-256"},false,["sign","verify"]);
const deny=()=>new Response(null,{status:404});
// Anonymous per-launch capability. Only numeric diagnostics are accepted on
// the in-game HTTP route. Channel credentials never enter the game module.
async function tag(header) {
  return new Uint8Array(await crypto.subtle.sign("HMAC",await key,header)).slice(0,16);
}
async function gameplay(req,env) {
  if(req.method!=="POST" || req.headers.get("content-length")!=="80") return deny();
  const buf=new Uint8Array(await req.arrayBuffer());
  if(buf.length!==80) return deny();
  const v=new DataView(buf.buffer), age=Date.now()/1000-v.getUint32(8);
  if(v.getUint32(0)!==0x424f4531 || age< -60 || age>43200) return deny();
  const expected=await tag(buf.slice(0,16));
  let diff=0;
  for(let i=0;i<16;i++) diff|=expected[i]^buf[16+i];
  if(diff) return deny();
  const [seq,type,frame,scene,previous,ms,error,pc,lr,dar,dsisr,srr1]=
    Array.from({length:12},(_,i)=>v.getUint32(32+4*i));
  if(!seq || seq>20000 || type>2 || scene>5 || previous>5 ||
     (type!==2 && (error||pc||lr||dar||dsisr||srr1))) return deny();
  const kind=["game","freeze","crash"][type], session=v.getUint32(12).toString(16);
  const version=v.getUint16(4),build=v.getUint16(6);
  const record={kind,version,build,session,seq,frame,scene,previous,ms,
    error,pc,lr,dar,dsisr,srr1,at:new Date().toISOString()};
  await env.REPORTS.put((build===65534?"test-":"")+kind+"-"+session+"-"+seq,
    JSON.stringify(record),{expirationTtl:2592000,metadata:record});
  return new Response(null,{status:204});
}
export default {
  async fetch(req,env) {
    const url=new URL(req.url);
    if(url.pathname==="/v1/game-report") return gameplay(req,env);
    if(url.protocol==="https:" && url.pathname.startsWith("/release/")) return publish(req,env,channel);
    if(url.protocol!=="https:" || !["/v1","/prep"].includes(url.pathname) || req.method!=="POST" ||
       req.headers.get("content-length")!=="64") return deny();
    const msg=new Uint8Array(await req.arrayBuffer());
    if(msg.length!==64 || !await crypto.subtle.verify("HMAC",await (url.pathname==="/prep"?prepKey:key),msg.subarray(32),msg.subarray(0,32))) return deny();
    const kind=new TextDecoder().decode(msg.subarray(0,4));
    const view=new DataView(msg.buffer);
    const version=view.getUint32(4);
    if(url.pathname==="/prep") {
      if(kind!=="BWP2" || !version) return deny();
      if(version>=new DataView(prep).getUint32(4)) return new Response(null,{status:204});
      return new Response(prep,{headers:{"content-type":"application/octet-stream","cache-control":"no-store"}});
    }
    let offer=0, bytes=new Uint8Array();
    if(kind==="BWL2") {
      if(version!==1 || msg.slice(16,32).some(Boolean)) return deny();
      bytes=new Uint8Array(launcher);
      offer=1;
    } else if(kind==="BWM1") {
      if(version!==321 || msg.slice(24,32).some(Boolean)) return deny();
      const id=view.getUint32(16), offset=view.getUint32(20);
      try { bytes=await repairPart(id,offset); } catch { return deny(); }
      offer=offset;
    } else if(kind==="BWD1" || kind==="BWD2") {
      // Explicit operator action only. No free text, device ID, paths or IP.
      const build=view.getUint32(16), count=view.getUint32(20), failures=view.getUint32(24), reason=view.getUint32(28);
      if(count>120 || failures>1 || ![1,2,3].includes(reason)) return deny();
      const id=Array.from(msg.slice(8,16),b=>b.toString(16).padStart(2,"0")).join("");
      if(kind==="BWD2") {
        if(version<42 || version>65535 || build>65535 || reason!==1) return deny();
        bytes=crypto.getRandomValues(new Uint8Array(32));
        const t=new DataView(bytes.buffer);
        t.setUint32(0,0x424f4531);
        t.setUint16(4,version); t.setUint16(6,build);
        t.setUint32(8,Math.floor(Date.now()/1000));
        bytes.set(await tag(bytes.slice(0,16)),16);
      }
      await env.REPORTS.put((build===65534?"test-report-":"report-")+id,JSON.stringify({version,build,count,failures,reason,at:new Date().toISOString()}),{expirationTtl:2592000});
    } else {
      if(!["BWU1","BWU2","BWG1","BWG2","BWG3"].includes(kind) || msg.slice(16,32).some(Boolean)) return deny();
      const app=kind==="BWU1" || kind==="BWU2";
      const large=kind==="BWU2" || kind==="BWG3";
      let pack=app?checker:game;
      if(((app && version>=11) || kind==="BWG2" || kind==="BWG3") && env.RELEASES) {
        const store=env.RELEASES.get(env.RELEASES.idFromName("checker-v1"));
        const res=await store.fetch("https://internal/"+(app?"":"game-")+(large?"current":"small"));
        if(res.status===200) pack=await res.arrayBuffer();
        else if(res.status!==204) return deny();
      }
      if(pack.byteLength>(large?4:1)*1024*1024+8) return deny();
      offer=new DataView(pack).getUint32(4);
      if(offer>version) bytes=new Uint8Array(pack,8);
    }
    const body=new Uint8Array(20+bytes.length+32);
    body.set([66,87,82,49]);
    const h=new DataView(body.buffer);
    h.setUint32(4,offer); body.set(msg.slice(8,16),8); h.setUint32(16,bytes.length);
    body.set(bytes,20);
    body.set(new Uint8Array(await crypto.subtle.sign("HMAC",await key,body.slice(0,-32))),body.length-32);
    return new Response(body,{headers:{"content-type":"application/octet-stream","cache-control":"no-store, no-transform"}});
  }
};
