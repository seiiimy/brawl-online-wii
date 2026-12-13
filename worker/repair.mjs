// Exact raw DEFLATE spans of the four shared 3.2.1 Wii menu assets.
// Never accept a client URL, filesystem path or arbitrary archive range.
const archive = "https://github.com/Project-Plus-Development-Team/PPlusReleases/releases/download/v3.2.1/Project%2B.v3.2.1.Wii.Lite.zip";
const assets = [
  [446667142,301464,353458,"e41f1763c7389fee81a08624c77dbc671f5875ae147a2dae25f4d2465b20071b"],
  [448939303,355573,415175,"ff52d0fcab176a169b9c699b1836ed0c7a29d968194d0c8da0f09a491ab173bd"],
  [472565982,127471,356324,"3ed314630df40d38c21fd78a4a39470bf3ca4c332e47346cdd6748d629e9092d"],
  [457811384,4562206,5048053,"9a3691456aef4a4b60c20ce28de271956f3bc493ccff93fdd5d8f7aa99ce4982"]
];
const chunk = 524288;
// One bounded, verified public asset per warm isolate. Never cache request data.
let recent;
export async function repairPart(id,offset,get=fetch) {
  const item=assets[id];
  if(!item || !Number.isInteger(id) || !Number.isInteger(offset) ||
     offset<0 || offset%chunk || offset>=item[2]) throw Error("invalid part");
  if(get===fetch && recent?.id===id) return recent.bytes.slice(offset,offset+chunk);
  const [start,length,size,digest]=item, end=start+length-1;
  const response=await get(archive,{headers:{Range:"bytes="+start+"-"+end,"Accept-Encoding":"identity"}});
  if(response.status!==206 || response.headers.get("content-range")!=="bytes "+start+"-"+end+"/1561917280" ||
     Number(response.headers.get("content-length"))!==length) {
    await response.body?.cancel();
    throw Error("archive range unavailable");
  }
  const reader=response.body.pipeThrough(new DecompressionStream("deflate-raw")).getReader();
  const output=new Uint8Array(size);
  let used=0;
  try {
    while(true) {
      const {done,value}=await reader.read();
      if(done) break;
      if(used+value.length>size) throw Error("oversize");
      output.set(value,used);
      used+=value.length;
    }
  } finally { await reader.cancel(); }
  if(used!==size) throw Error("short asset");
  const hash=new Uint8Array(await crypto.subtle.digest("SHA-256",output));
  if(Array.from(hash,x=>x.toString(16).padStart(2,"0")).join("")!==digest) throw Error("wrong asset");
  if(get===fetch) recent={id,bytes:output};
  return output.slice(offset,offset+chunk);
}
