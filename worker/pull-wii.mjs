// Run from worker/ with an authenticated Wrangler installation.
// Pass WRANGLER_JS to select a local Wrangler JavaScript entrypoint.
import {execFileSync} from "node:child_process";
import {mkdirSync,writeFileSync} from "node:fs";
import {join} from "node:path";
const out=process.argv[2]||"wii-reports";
const invoke=(...args)=>execFileSync(process.execPath,
  [process.env.WRANGLER_JS||"node_modules/wrangler/bin/wrangler.js","kv","key",...args,"--binding","REPORTS","--remote"],
  {encoding:"utf8",maxBuffer:16*1024*1024,env:{...process.env,WRANGLER_HIDE_BANNER:"true"}});
const scenes=["unknown","menu","characters","stage","match","results"];
const rows=JSON.parse(invoke("list")).filter(x=>x.metadata && /^(test-)?(crash|freeze|game)-[0-9a-f]+-\d+$/.test(x.name));
rows.sort((a,b)=>a.metadata.at.localeCompare(b.metadata.at));
for(const {name,metadata:r} of rows) {
  const group=name.split("-")[0],dir=join(out,group);
  mkdirSync(dir,{recursive:true});
  const file=join(dir,name+".json");
  try {writeFileSync(file,JSON.stringify(r,null,2)+"\n",{flag:"wx"});}
  catch(e) {if(e.code==="EEXIST")continue;throw e;}
  const regs=r.kind==="crash"?["pc","lr","dar","dsisr","srr1"].map(k=>k+"="+r[k].toString(16)).join(" "):"";
  console.log(r.at,name,"v"+r.version,"G"+r.build,scenes[r.previous]+" -> "+scenes[r.scene],"frame",r.frame,regs);
}
console.log(rows.length,"stored gameplay events, including isolated tests");
