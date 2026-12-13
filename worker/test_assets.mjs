// node test_assets.mjs /path/to/Project+.v3.2.1.Wii.Lite.zip
import {repairPart} from "./repair.mjs";
import {open} from "node:fs/promises";
import {createHash} from "node:crypto";
import assert from "node:assert/strict";

const zip=await open(process.argv[2],"r");
try {
  assert.equal((await zip.stat()).size,1561917280);
  const hash=createHash("sha256");
  for await(const block of zip.createReadStream({autoClose:false})) hash.update(block);
  assert.equal(hash.digest("hex"),"1691cc998b1244604e9ff3b0d82ac07111d6e388ffcc618e58d788b7be5012df");
  const get=async(url,options)=>{
    const [a,b]=options.headers.Range.slice(6).split("-").map(Number);
    const part=new Uint8Array(b+1-a);
    assert.equal((await zip.read(part,0,part.length,a)).bytesRead,part.length);
    return new Response(part,{status:206,headers:{"content-range":"bytes "+a+"-"+b+"/1561917280","content-length":part.length}});
  };
  for(let id=0;id<17;id++){
    let size=0;
    do {
      const part=await repairPart(id,size,get);
      size+=part.length;
      if(part.length<524288) break;
    } while(true);
    assert.equal(size,[353458,415175,356324,5048053,430487,485150,523092,436818,406897,423886,966846,966843,755168,744605,743611,1838995,2523859][id]);
  }
  await assert.rejects(repairPart(17,0,get));
  await assert.rejects(repairPart(1,1,get));
  await assert.rejects(repairPart(0,0,async()=>new Response("ignored range")));
} finally {await zip.close();}
