// Run from companion with Node 22+. Synthetic fixtures only.
import {readFileSync} from "node:fs";
import assert from "node:assert/strict";
const js=readFileSync("Brawl-SD-Test.html","utf8").split("<script>")[1].split("</script>")[0];
new Function(js);
const inspect=new Function(js.split("const game=document")[0]+";return inspectGame")();
const header=new Uint8Array(32);
header.set(new TextEncoder().encode("RSBE01"));
new DataView(header.buffer).setUint32(24,0x5d1c9ea3);
assert.equal(await inspect(new File([header],"test.ISO")),"us");
const block=new Uint8Array(32768);
block.set([87,66,70,83,0,0,0,0,9,15,0,0,1]);
assert.equal(await inspect(new File([block,header],"test.wbfs")),"us");
assert.equal(await inspect(new File([block],"bad.wbfs")),"invalid");
header[3]=80;
assert.equal(await inspect(new File([header],"pal.iso")),"region");
assert.equal(await inspect(new File([header],"game.wbf1")),"invalid");
assert.equal(await inspect({size:4294967296}),"oversize");
console.log("SD header checks passed");
