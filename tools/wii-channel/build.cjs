'use strict';
const fs = require('node:fs');
const crypto = require('node:crypto');
const check = require('node:assert/strict');
process.chdir(__dirname);
const target = 'Brawl-Online-Wii-Channel.wad';
const expected = '0c1893e1568a23eb1db82e8e6f24c0e9154cdfcad5c9bd869bfd0f986622dd9b';
const hash = (a, type='sha1') => crypto.createHash(type).update(a).digest();
const sha256 = a => hash(a,'sha256').toString('hex');
const u = (b,i) => b.readUInt32BE(i);
const align = n => (n+63)&~63;
const slice = (b,i,n) => b.subarray(i,i+n);
const key=Buffer.from('ebe42a225e8593e448d9c5457381aaf7','hex');
function aes(data,k,iv,encrypt=false) {
  const init = encrypt ? crypto.createCipheriv : crypto.createDecipheriv;
  const cipher = init('aes-128-cbc',k,Buffer.concat([iv,Buffer.alloc(16)]).subarray(0,16));
  cipher.setAutoPadding(false);
  return Buffer.concat([cipher.update(data),cipher.final()]);
}

// Leer los contenidos de la base OSC 1.1 y verificar sus hashes.
const b = fs.readFileSync('base.wad');
check.equal(sha256(b),'e4ff454f5d03a7a783f49919345f3679530519a8af43915e957fb221cf0765b5');
const ticketPos = 64+align(u(b,8))+align(u(b,12));
const ticket = slice(b,ticketPos,u(b,16));
const tmdPos = ticketPos+align(ticket.length);
const tmd = slice(b,tmdPos,556); // Dos contenidos de salida
const id = slice(ticket,476,8);
const titleKey = aes(slice(ticket,447,16),key,id);
let offset = tmdPos+align(u(b,20));
const apps = [];
for(let i=0;i<3;i++) {
  const record = slice(b,tmdPos+484+36*i,36);
  const n = u(record,12);
  const data = aes(slice(b,offset,align(n)),titleKey,slice(record,4,2)).subarray(0,n);
  check(hash(data).equals(record.subarray(16)));
  apps.push(data);
  offset += align(n);
}

// Vistas de los archivos de un contenedor U8.
function files(d,start=0) {
  const root = start+u(d,start+4), count = u(d,root+8), out = {};
  for(let i=1;i<count;i++) {
    const p = root+12*i, pos = root+12*count+(u(d,p)&0xffffff);
    const name = d.toString('ascii',pos,d.indexOf(0,pos));
    if(!d[p]) out[name] = slice(d,start+u(d,p+4),u(d,p+8));
  }
  return out;
}

function unpack(d) {
  const a = Buffer.alloc(d.readUIntLE(37,3));
  let i=40,j=0;
  while(j<a.length) {
    const flags=d[i++];
    for(let bit=128;bit && j<a.length;bit>>=1) {
      if(flags&bit) {
        const n=d.readUInt16BE(i);
        i+=2;
        for(let k=0;k<3+(n>>12);k++,j++) a[j]=a[j-1-(n&4095)];
      } else a[j++]=d[i++];
    }
  }
  return a;
}

// LZ77 tipo 10 con envoltura IMD5.
function pack(a) {
  const out=[76,90,55,55,16,a.length&255,a.length>>8&255,a.length>>16];
  const last=new Map();
  let j=0;
  while(j<a.length) {
    const idx=out.length;
    out.push(0);
    for(let bit=128;bit && j<a.length;bit>>=1) {
      const k=j+3<=a.length?a.readUIntBE(j,3):-1, p=last.get(k);
      let len=0;
      if(p!==undefined && j-p<=4096)
        while(len<18 && j+len<a.length && a[p+len]===a[j+len]) len++;
      if(len>=3) {
        out[idx]|=bit;
        const v=((len-3)<<12)|(j-p-1);
        out.push(v>>8,v&255);
      } else { out.push(a[j]); len=1; }
      while(len--) {
        if(j+3<=a.length) last.set(a.readUIntBE(j,3),j);
        j++;
      }
    }
  }
  while(out.length%4) out.push(0);
  const q=Buffer.from(out), r=Buffer.alloc(32);
  r.write('IMD5');
  r.writeUInt32BE(q.length,4);
  hash(q,'md5').copy(r,16);
  return Buffer.concat([r,q]);
}

// Fondo y texto en RGB5A3, por bloques de 4 x 4.
function paint(name,d) {
  const p=u(d,12), w=d.readUInt16BE(p+2), ht=d.readUInt16BE(p);
  let o=u(d,p+8);
  const raw=name.startsWith('Wadder') ? fs.readFileSync('art/'+w+'.raw') : null;
  if(raw) check.equal(raw.length,w*ht*4);
  function pixel(x,y) {
    if(y>=ht || x>=w) return 0;
    if(raw) {
      const k=(y*w+x)*4;
      if(raw[k]===255) return 32768|((raw[k+1]>>3)<<10)|((raw[k+2]>>3)<<5)|(raw[k+3]>>3);
      return ((raw[k]>>5)<<12)|((raw[k+1]>>4)<<8)|((raw[k+2]>>4)<<4)|(raw[k+3]>>4);
    }
    const X=x/w,Y=y/ht,t=Math.abs(X+.32*Y-.66);
    const light=Math.floor(6*(1-Y)), edge=Math.abs(Y-.5);
    let r=1,g=3+light,b=8+light;
    if(t<.21) { g+=2; b+=3; }
    if((t>.27 && t<.285)||(t>.31 && t<.314)) { g+=6; b+=6; }
    if(edge>.438 && edge<.45 && t<.24) { r=6; g=29; b=26; }
    return 32768|(r<<10)|(g<<5)|b;
  }
  for(let j=0;j<ht;j+=4) for(let x=0;x<w;x+=4)
    for(let y=j;y<j+4;y++) for(let z=x;z<x+4;z++) {
      d.writeUInt16BE(pixel(z,y),o);
      o+=2;
    }
  check.equal(o,d.length);
}

const bins=files(apps[0],1600);
const parts=[apps[0].subarray(0,1728)];
let size=1728;
for(const [i,name] of ['banner.bin','icon.bin','sound.bin'].entries()) {
  let v=bins[name];
  if(i<2) {
    // Animated banner/icon built by make_animated.py (custom/banner.u8, custom/icon.u8).
    const custom='custom/'+name.replace('.bin','.u8');
    let a;
    if(fs.existsSync(custom)) a=fs.readFileSync(custom);
    else {
      a=unpack(v);
      for(const [n,d] of Object.entries(files(a))) if(n.endsWith('.tpl')) paint(n,d);
    }
    v=pack(a);
    check(unpack(v).equals(a));
  }
  const pos=1600+32+24+i*12;
  apps[0].writeUInt32BE(size-1600,pos+4);
  apps[0].writeUInt32BE(v.length,pos+8);
  parts.push(v,Buffer.alloc((-v.length)&31));
  size+=(v.length+31)&~31;
}
const meta=Buffer.concat(parts);
meta.fill(0,156,156+10*84);
for(let i=0;i<10;i++) Buffer.from('Brawl Online P+','utf16le').swap16().copy(meta,156+i*84);
meta.fill(0,1584,1600);
hash(meta.subarray(64,1600),'md5').copy(meta,1584);

// Adaptar directamente el ejecutable publicado, sin recompilar libogc.
const dol=apps[2], oldPath='/openshopchannel/downloader/boot.dol';
const path='/apps/project+/boot.dol', s=dol.indexOf(oldPath);
check(s>=0 && path.length<=oldPath.length);
dol.fill(0,s,s+oldPath.length);
dol.write(path,s);
check(dol.includes(path+'\0'));

id.writeUInt32BE(0x10001);
id.write('BOWP',4);
id.copy(tmd,396);
aes(titleKey,key,id,true).copy(ticket,447);
tmd.writeUInt32BE(1,404);
tmd.writeUInt32BE(58,392);
tmd.writeUInt32BE(3,472);
tmd.writeUInt16BE(2,478);
tmd.writeUInt16BE(1,480);

function fakeSign(a,p) {
  a.fill(0,4,260);
  for(let i=0;i<65536;i++) {
    a.writeUInt16BE(i,p);
    if(!hash(a.subarray(320))[0]) return;
  }
  throw Error('No se pudo completar el bloque');
}

const data=Buffer.concat([meta,dol].map((a,i)=>{
  const record=slice(tmd,484+36*i,36);
  record.writeUInt32BE(a.length,12);
  hash(a).copy(record,16);
  return aes(Buffer.concat([a,Buffer.alloc(align(a.length)-a.length)]),titleKey,slice(record,4,2),true);
}));
fakeSign(tmd,0x1d4);
fakeSign(ticket,0x1f2);
b.writeUInt32BE(tmd.length,20);
b.writeUInt32BE(data.length,24);
b.writeUInt32BE(0,28);
const wad=Buffer.concat([b.subarray(0,tmdPos),tmd,Buffer.alloc(align(tmd.length)-tmd.length),data]);
console.log('SHA-256',sha256(wad));
if(!process.argv.includes('--custom')) check.equal(sha256(wad),expected);
fs.writeFileSync(target,wad);
console.log(target,wad.length);
