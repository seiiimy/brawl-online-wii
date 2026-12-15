// Disposable 128 MiB FAT32 superfloppy. Never open a volume or existing file for writing.
const fs=require('fs'), assert=require('assert/strict');
const [mode,tag,variant]=process.argv.slice(2);
assert(/^[a-z0-9-]+$/.test(tag));assert(['control','remount','missing','usb21'].includes(variant));
const path=tag+'.raw', sectors=262144, start=4128, count=sectors-start;
const b=mode==='make'?Buffer.alloc(sectors*512):fs.readFileSync(path);
const pos=c=>(start+c-2)*512;
function fat(c,v){for(let i of [32,2080])b.writeUInt32LE(v,i*512+c*4)}
function dir(c,index,name,attr,cluster,size=0){
 let o=pos(c)+index*32;assert.equal(name.length,11);b.write(name,o);b[o+11]=attr;
 b.writeUInt16LE(cluster,o+26);b.writeUInt32LE(size,o+28)
}
function folder(c,parent){dir(c,0,'.          ',16,c);dir(c,1,'..         ',16,parent)}
if(mode==='make'){
 const dol=fs.readFileSync(variant==='usb21'?'signed/boot.dol':(variant==='control'?'control':'remount')+'-offline.dol');
 if(variant==='usb21')assert.equal(require('crypto').createHash('sha256').update(dol).digest('hex'),'f3f2e407be6042319aaacc1cd44fccd208049eca3d0a835fd818289c83e5399c');
 else assert(dol.includes('127.0.0.1')&&!dol.includes('firescribe-share-worker'));
 b.set([235,88,144]);b.write('MSWIN4.1',3);b.writeUInt16LE(512,11);b[13]=1;b[14]=32;b[16]=2;b[21]=248;b[24]=63;b.writeUInt16LE(255,26);
 b.writeUInt32LE(sectors,32);b.writeUInt32LE(2048,36);b[44]=2;b[48]=1;b[50]=6;b[64]=128;b[66]=41;
 b.writeUInt32LE(1234,67);b.write('NO NAME    FAT32   ',71);b[510]=85;b[511]=170;
 b.write('RRaA',512);b.write('rrAa',996);b.fill(255,1000,1008);b[1022]=85;b[1023]=170;b.copy(b,3072,0,1024);
 const end=0xfffffff;fat(0,0xffffff8);fat(1,end);fat(2,end);fat(3,end);
 dir(2,0,'APPS       ',16,3);folder(3,0);
 if(variant!=='missing'){
  const short='BRAWL-~1   ';let sum=0;
  for(const a of Buffer.from(short))sum=(((sum&1)<<7)+(sum>>1)+a)&255;
  const long='brawl-wii-check\0'.padEnd(26,'\uffff');
  for(let j=0;j<2;j++){
   const o=pos(3)+32*(2+j);b[o]=j?1:66;b[o+11]=15;b[o+13]=sum;
   [1,3,5,7,9,14,16,18,20,22,24,28,30].forEach((p,k)=>b.writeUInt16LE(long.charCodeAt((1-j)*13+k),o+p))
  }
  dir(3,4,short,16,4);fat(4,end);folder(4,3);
  dir(4,2,'BOOT    DOL',32,5,dol.length);dol.copy(b,pos(5));
  const last=4+Math.ceil(dol.length/512);for(let c=5;c<=last;c++)fat(c,c===last?end:c+1)
 }
 if(variant==='usb21'){
  let next=5+Math.ceil(dol.length/512),indexes={2:1,3:5,4:3};
  function add(parent,name,data){
   let index=indexes[parent],cluster=next;
   const len=data?Math.ceil(data.length/512):1;
   next+=len;assert(next<count);for(let c=cluster;c<next;c++)fat(c,c===next-1?end:c+1);
   const short=('LAB'+index).padEnd(8)+'   ';let sum=0;
   for(const a of Buffer.from(short))sum=(((sum&1)<<7)+(sum>>1)+a)&255;
   const parts=Math.ceil(name.length/13),long=(name+'\0').padEnd(parts*13,'\uffff');
   for(let j=parts;j>0;j--){
    const o=pos(parent)+32*index++;b[o]=j+(j===parts?64:0);b[o+11]=15;b[o+13]=sum;
    [1,3,5,7,9,14,16,18,20,22,24,28,30].forEach((p,k)=>b.writeUInt16LE(long.charCodeAt((j-1)*13+k),o+p))
   }
   assert(index<16);dir(parent,index,short,data?32:16,cluster,data?.length);indexes[parent]=index+1;
   if(data)data.copy(b,pos(cluster));else{folder(cluster,parent===2?0:parent);indexes[cluster]=2}
   return cluster
  }
  const base=process.env.BO_USB_PACKAGE+'/';
  const read=p=>fs.readFileSync(base+p);
  add(add(3,'project+'),'boot.dol',read('apps/project+/boot.dol'));
  let proj=add(2,'Project+'),pf=add(proj,'pf');add(pf,'plugins');
  add(proj,'RSBE01.GCT',read('Project+/RSBE01.GCT'));
  let dirs={};
  for(let [,d,n,h] of [...fs.readFileSync('port/console/menus.h','utf8').matchAll(/sd:\/Project\+\/pf\/([^/]+)\/([^"]+)","[^"]+",\{([0-9,]+)\}/g)].slice(0,4)){
   const bytes=read('Project+/pf/'+d+'/'+n);
   assert(require('crypto').createHash('sha256').update(bytes).digest().equals(Buffer.from(h.split(',').map(Number))));
   add(dirs[d]??=add(pf,d),n,bytes)
  }
  assert.equal(Object.keys(dirs).length,3)
 }
 fs.writeFileSync(path,b,{flag:'wx'});
}else{
 assert.equal(b.length,sectors*512);assert(b.subarray(32*512,2080*512).equals(b.subarray(2080*512,start*512)));
 const files={};let c=4,seen=new Set;
 while(c>=2&&c<count+2){
  assert(!seen.has(c));seen.add(c);
  for(let o=pos(c);o<pos(c)+512;o+=32){
   if(!b[o]||b[o]===229||b[o+11]&24)continue;
   const name=b.toString('ascii',o,o+11).toUpperCase();let n=b.readUInt16LE(o+26)+65536*b.readUInt16LE(o+20);
   const blocks=[];while(n>=2&&n<count+2){assert(!seen.has(n));seen.add(n);blocks.push(b.subarray(pos(n),pos(n)+512));n=b.readUInt32LE(16384+n*4)&0xfffffff}
   files[name]=Buffer.concat(blocks).subarray(0,b.readUInt32LE(o+28))
  }c=b.readUInt32LE(16384+c*4)&0xfffffff;
 }
 console.log(Object.keys(files));
 if(variant!=='missing')assert(files['BOOT    DOL'].equals(fs.readFileSync(variant==='usb21'?'signed/boot.dol':variant+'-offline.dol')));
 if(variant==='missing')assert.equal(Object.keys(files).length,0);
 if(mode==='verify'){assert.match(files['META    XML'].toString(),/<version>21<\/version>/);assert.equal(files['ICON    PNG'].readUInt32BE(),0x89504e47)}
}
