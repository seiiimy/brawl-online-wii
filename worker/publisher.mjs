const base="seiiimy/brawl-online-wii",ref="refs/heads/crossplay/input-session";
const issuer="https://token.actions.githubusercontent.com";
const parse=s=>Uint8Array.from(atob(s.padEnd(Math.ceil(s.length/4)*4,"=").replaceAll("-","+").replaceAll("_","/")),x=>x.charCodeAt(0));
const json=s=>JSON.parse(new TextDecoder().decode(parse(s)));
const enc=new TextEncoder();
let keys,expires=0;
export function allowed(c,now,audience) {
  return c.iss===issuer && c.aud===audience && c.repository===base &&
    c.repository_id==="1493398107" && c.repository_owner_id==="357441979" &&
    ["3076363","357441979"].includes(c.actor_id) &&
    c.ref===ref && c.event_name==="push" && c.ref_type==="branch" &&
    c.workflow_ref===base+"/.github/workflows/publish-wii.yml@"+ref &&
    c.runner_environment==="github-hosted" && c.workflow_sha===c.sha &&
    /^[0-9a-f]{40}$/.test(c.sha) && /^[0-9]+$/.test(c.run_id) &&
    Number.isInteger(c.exp) && c.exp>now && c.exp<=now+900 &&
    Number.isInteger(c.nbf) && c.nbf<=now+15;
}
async function claims(req,aud) {
  const raw=req.headers.get("authorization")||"";
  if(!raw.startsWith("Bearer ") || raw.length>12000) throw Error("header");
  const parts=raw.slice(7).split(".");
  if(parts.length!==3) throw Error("header");
  const [h,p,s]=parts;
  let header,c;
  try {header=json(h);c=json(p);} catch {throw Error("base64");}
  if(header.alg!=="RS256") throw Error("algorithm");
  if(!allowed(c,Date.now()/1000,aud)) {
    if(c.aud!==aud) throw Error("audience");
    if(c.iss!==issuer) throw Error("issuer");
    if(c.exp<=Date.now()/1000 || c.nbf>Date.now()/1000+15) throw Error("time");
    throw Error("claims");
  }
  if(!keys || expires<Date.now()) {
    const res=await fetch(issuer+"/.well-known/jwks",{redirect:"manual",headers:{"User-Agent":"BrawlWii-Publisher/1","Accept":"application/json"}}).catch(()=>{throw Error("fetch");});
    if(!res.ok) throw Error("discovery");
    keys=(await res.json().catch(()=>{throw Error("json");})).keys;
    expires=Date.now()+300000;
  }
  const jwk=keys.find(k=>k.kid===header.kid && k.kty==="RSA");
  if(!jwk) {expires=0;throw Error("key");}
  const k=await crypto.subtle.importKey("jwk",{kty:"RSA",n:jwk.n,e:jwk.e},{name:"RSASSA-PKCS1-v1_5",hash:"SHA-256"},false,["verify"]).catch(()=>{throw Error("import");});
  if(!await crypto.subtle.verify("RSASSA-PKCS1-v1_5",k,parse(s),enc.encode(h+"."+p))) throw Error("signature");
  return c;
}
const denied=()=>new Response("Publisher identity rejected",{status:403});
const hex=b=>Array.from(new Uint8Array(b),v=>v.toString(16).padStart(2,"0")).join("");
export async function publish(req,env,channel) {
  const name=new URL(req.url).pathname;
  const service=env.RELEASES.get(env.RELEASES.idFromName("checker-v1"));
  if(name==="/release/status" && req.method==="GET") return service.fetch("https://internal/status");
  if(name==="/release/game-status" && req.method==="GET") return service.fetch("https://internal/game-status");
  if(req.method!=="POST") return denied();
  const size=Number(req.headers.get("content-length"));
  if(!Number.isInteger(size)||size<0||size>1048512) return denied();
  const bytes=await req.arrayBuffer();
  if(size!==bytes.byteLength) return denied();
  const version=Number(req.headers.get("x-build"));
  const digest=hex(await crypto.subtle.digest("SHA-256",bytes));
  let c;
  try { c=await claims(req,"brawl-wii"+name+"/"+version+"/"+digest); }
  catch (error) {
    const code=["algorithm","audience","issuer","time","claims","discovery","key","signature","header","base64","fetch","json","import"].indexOf(error.message);
    return new Response("Release identity check "+code,{status:403});
  }
  if(name==="/release/config" && !size)
    return new Response(channel,{headers:{"cache-control":"no-store"}});
  const game=name==="/release/game";
  if((!game && name!=="/release/checker") || !Number.isSafeInteger(version) || version<(game?4:12) ||
     version>2147483647 || size<65536 || new DataView(bytes).getUint32(0)!==(game?0x5051:256)) return denied();
  return service.fetch(game?"https://internal/game-update":"https://internal/update",{method:"POST",body:bytes,
    headers:{"x-build":String(version),"x-sha":c.sha,"x-actor":c.actor_id,"x-run":c.run_id,"x-digest":digest}});
}

// The key never leaves this private Durable Object. The product prefix is covered by each signature.
export class WiiPublisher {
  constructor(ctx) {
    this.ctx=ctx;
    this.sql=ctx.storage.sql;
    ctx.blockConcurrencyWhile(async()=>{
      this.sql.exec("CREATE TABLE IF NOT EXISTS live (id INTEGER PRIMARY KEY, version INTEGER, sha TEXT, actor TEXT, run TEXT, digest TEXT, packet BLOB)");
      let pair=await ctx.storage.get("signing-material-v1");
      if(!pair) {
        const fresh=await crypto.subtle.generateKey({name:"ECDSA",namedCurve:"P-256"},true,["sign","verify"]);
        pair={key:await crypto.subtle.exportKey("pkcs8",fresh.privateKey),pub:await crypto.subtle.exportKey("raw",fresh.publicKey)};
        await ctx.storage.put("signing-material-v1",pair);
      }
      const alg={name:"ECDSA",namedCurve:"P-256"};
      this.pair={privateKey:await crypto.subtle.importKey("pkcs8",pair.key,alg,false,["sign"]),
                 publicKey:await crypto.subtle.importKey("raw",pair.pub,alg,false,["verify"])};
      this.pub=hex(pair.pub);
    });
  }
  async fetch(req) {
    const path=new URL(req.url).pathname;
    const game=path.startsWith("/game-");
    const id=game?2:1;
    const read=()=>this.sql.exec("SELECT version,sha,actor,run,digest FROM live WHERE id="+id).toArray()[0]||{version:game?3:11};
    if(path==="/status" || path==="/game-status") {
      const {version,digest}=read();
      return Response.json({version,digest,publicKey:this.pub},{headers:{"cache-control":"no-store"}});
    }
    if(path==="/current" || path==="/game-current") {
      const row=this.sql.exec("SELECT packet FROM live WHERE id="+id).toArray()[0];
      return row?new Response(row.packet):new Response(null,{status:204});
    }
    if((path!=="/update" && path!=="/game-update") || req.method!=="POST") return denied();
    const data=new Uint8Array(await req.arrayBuffer());
    const [v,sha,actor,run,digest]=["build","sha","actor","run","digest"].map(k=>req.headers.get("x-"+k));
    const version=Number(v);
    const valid=()=>{const last=read();return version===last.version+1 && (!last.run || BigInt(run)>BigInt(last.run));};
    if(!valid()) return new Response("Stale or duplicate publish",{status:409});
    const prefix=new Uint8Array(8);
    prefix.set(enc.encode(game?"BWG1":"BWC1"));new DataView(prefix.buffer).setUint32(4,version);
    const payload=new Uint8Array(data.length+8);
    payload.set(prefix);payload.set(data,8);
    const alg={name:"ECDSA",hash:"SHA-256"};
    const sig=await crypto.subtle.sign(alg,this.pair.privateKey,payload);
    if(sig.byteLength!==64 || !await crypto.subtle.verify(alg,this.pair.publicKey,sig,payload)) throw Error("Signing failure");
    const packet=new Uint8Array(data.length+72);
    packet.set(prefix);packet.set(new Uint8Array(sig),8);packet.set(data,72);
    if(!valid()) return new Response("Publisher advanced",{status:409});
    this.sql.exec("INSERT OR REPLACE INTO live VALUES ("+id+",?,?,?,?,?,?)",version,sha,actor,run,digest,packet.buffer);
    return new Response(packet);
  }
}
