// Exact raw DEFLATE spans of the shared 3.2.1 Wii menu assets.
// Never accept a client URL, filesystem path or arbitrary archive range.
const archive = "https://github.com/Project-Plus-Development-Team/PPlusReleases/releases/download/v3.2.1/Project%2B.v3.2.1.Wii.Lite.zip";
const assets = [
  [446667142,301464,353458,"e41f1763c7389fee81a08624c77dbc671f5875ae147a2dae25f4d2465b20071b"],
  [448939303,355573,415175,"ff52d0fcab176a169b9c699b1836ed0c7a29d968194d0c8da0f09a491ab173bd"],
  [472565982,127471,356324,"3ed314630df40d38c21fd78a4a39470bf3ca4c332e47346cdd6748d629e9092d"],
  [457811384,4562206,5048053,"9a3691456aef4a4b60c20ce28de271956f3bc493ccff93fdd5d8f7aa99ce4982"],
  [446968701,369934,430487,"1b7e5cc07d36efbe08a5b18f2565021436208537e752dccc16cbcc7cd3f1f21b"],
  [447338724,420687,485150,"8ac787f81daa5af37d096cff7c9758133694b96122636b39a115434240d23fb8"],
  [447759503,454332,523092,"144d3cebd0ab301999a52abd7b63bcca8998f9c26c564f2be33ef122f4ad10b5"],
  [448213926,375161,436818,"3fe846c912144d966d6b649d4a15b585b794e0bdf7e727dc237cf1623c3b16fc"],
  [448589173,350038,406897,"1206ba64cfddf79ee1a346967d74f3e0fc636f27a0a05de06bec9d25b1536ba8"],
  [457451215,360079,423886,"9a98df185af7acf9dbcfcbae3f2808c7800f44d28d7376c7ee139e6b4f40b8cb"],
  [462373682,897071,966846,"5340b7ebdf54187181150196b49f1ce40a192733ebcc9521c747f2f6bd58e162"],
  [463270856,897081,966843,"fdae5b38637d4c6da3e91732c2330538af64b16fa67325a3bdb22699eb0fc007"],
  [467212297,702124,755168,"0310ff18988c3b11bbeaddcb4170e0b3266588d453360b30e70fdd9c214f6ddf"],
  [464168031,684587,744605,"a25520606f5357456b1b0a0a95e45f8ca7100c46c5f6f276f5b9cb8763698d39"],
  [464852713,657858,743611,"20f852f57646229020052e302cbb1d4b15bafe7297c6ddf2e652ccfacb1324c8"],
  [465510659,1701547,1838995,"4bc4bd773cade2a57ec35eeb89aaabd4917decb585dabbc8da057a3184edef86"],
  [467914508,2305228,2523859,"6be2da3d20d86e5008228749766c4c7eb209a4f7a0da38f7c3a2f04fcfe42cbe"]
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
