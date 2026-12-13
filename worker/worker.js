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
export default {
  async fetch(req,env) {
    const url=new URL(req.url);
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
    } else if(kind==="BPT1") {
      // A session is one menu visit or Play attempt, never a device identifier.
      const stage=view.getUint32(16);
      if(version!==1 || stage<1 || stage>13 || !msg.slice(8,16).some(Boolean) ||
         msg.slice(20,32).some(Boolean)) return deny();
      const id=Array.from(msg.slice(8,16),b=>b.toString(16).padStart(2,"0")).join("");
      await env.REPORTS.put("play-"+id,JSON.stringify({version,stage,at:new Date().toISOString()}),
        {expirationTtl:604800});
      offer=stage;
    } else if(kind==="BWD1") {
      // Explicit operator action only. No free text, device ID, paths or IP.
      const build=view.getUint32(16), count=view.getUint32(20), failures=view.getUint32(24), reason=view.getUint32(28);
      if(count>120 || failures>1 || ![1,2,3].includes(reason)) return deny();
      const id=Array.from(msg.slice(8,16),b=>b.toString(16).padStart(2,"0")).join("");
      await env.REPORTS.put("report-"+id,JSON.stringify({version,build,count,failures,reason,at:new Date().toISOString()}),{expirationTtl:2592000});
    } else {
      if(!["BWU1","BWG1"].includes(kind) || msg.slice(16,32).some(Boolean)) return deny();
      let pack=kind==="BWG1"?game:checker;
      if(kind==="BWU1" && version>=11 && env.RELEASES) {
        const store=env.RELEASES.get(env.RELEASES.idFromName("checker-v1"));
        const res=await store.fetch("https://internal/current");
        if(res.status===200) pack=await res.arrayBuffer();
        else if(res.status!==204) return deny();
      }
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
