"""Pack the Brawl Online channel: banner, icon and sound from this repository, plus the forwarder, as channel.wad.
usage: bash build.sh   (compiles the forwarder, then runs this)
The certificates, ticket and header layout come from tools/wii-channel/base.wad (Open Shop Channel, hash pinned)."""
from pathlib import Path
import hashlib, struct, sys
from Crypto.Cipher import AES
here=Path(__file__).resolve().parent
channel=here.parent
sys.path.insert(0,str(channel))
from archive import u8
TITLE=b"BOWI"
VERSION=2          # raise it with each change: the launcher replaces an older channel
IOS=58
NAME="Brawl Online"
BASE="e4ff454f5d03a7a783f49919345f3679530519a8af43915e957fb221cf0765b5"
COMMON=bytes.fromhex("ebe42a225e8593e448d9c5457381aaf7")
sha1=lambda b:hashlib.sha1(b).digest()
align=lambda n:(n+63)&~63
pad=lambda b,n=64:b+bytes(-len(b)%n)

def unpack(d):
    size=int.from_bytes(d[5:8],"little"); out=bytearray(); i=8
    while len(out)<size:
        flags=d[i]; i+=1
        for bit in range(7,-1,-1):
            if len(out)>=size: break
            if flags>>bit&1:
                v=d[i]<<8|d[i+1]; i+=2
                for _ in range(3+(v>>12)): out.append(out[-1-(v&4095)])
            else: out.append(d[i]); i+=1
    return bytes(out)

def pack(a):
    """LZ77 type 10, the Wii Menu's format."""
    out=bytearray(b"LZ77\x10"+len(a).to_bytes(3,"little")); last={}; j=0; n=len(a)
    while j<n:
        at=len(out); out.append(0)
        for bit in range(7,-1,-1):
            if j>=n: break
            p=last.get(a[j:j+3]) if j+3<=n else None
            size=0
            if p is not None and 2<=j-p<=4096:
                while size<18 and j+size<n and a[p+size]==a[j+size]: size+=1
            if size>=3:
                out[at]|=1<<bit
                v=(size-3)<<12|(j-p-1); out+=bytes((v>>8,v&255))
            else: out.append(a[j]); size=1
            for k in range(j,j+size): last[a[k:k+3]]=k
            j+=size
    return pad(bytes(out),4)

def imd5(b): return b"IMD5"+struct.pack(">I8x",len(b))+hashlib.md5(b).digest()+b

def contents(wad):
    h,_,cert,crl,tik,tmd,_,_=struct.unpack(">8I",wad[:32])
    t=align(h)+align(cert)+align(crl); m=t+align(tik); at=m+align(tmd)
    ticket=wad[t:t+tik]; title=wad[m:m+tmd]
    key=AES.new(COMMON,AES.MODE_CBC,ticket[0x1dc:0x1e4]+bytes(8)).decrypt(ticket[0x1bf:0x1cf])
    apps=[]
    for i in range(struct.unpack(">H",title[0x1de:0x1e0])[0]):
        r=title[0x1e4+36*i:0x208+36*i]; size=struct.unpack(">Q",r[8:16])[0]
        d=AES.new(key,AES.MODE_CBC,r[4:6]+bytes(14)).decrypt(wad[at:at+((size+15)&~15)])[:size]
        assert sha1(d)==r[16:36],i
        apps.append(d); at+=align(size)
    return wad[:t],ticket,title,key,apps

def banner(template):
    """Content 0: the IMET header (names, unpacked sizes, MD5), then banner.bin, icon.bin and sound.bin."""
    head=bytearray(template[:1728]); assert head[128:132]==b"IMET" and head[1600:1604]==b"U\xaa8-"
    table=1600+32; count=struct.unpack(">I",head[table+8:table+12])[0]; names=table+12*count
    parts=[]; at=1728; raw={}
    for i in range(1,count):
        node=table+12*i
        if head[node]: continue
        off=names+int.from_bytes(head[node+1:node+4],"big"); name=bytes(head[off:head.index(0,off)]).decode()
        if name=="sound.bin":
            data=(here/name).read_bytes()
            assert data[:4]==b"IMD5" and data[32:36]==b"BNS " and data[16:32]==hashlib.md5(data[32:]).digest()
            raw[name]=len(data)-32
        else:
            art=(channel/name.replace(".bin",".u8")).read_bytes(); u8(art)
            packed=pack(art); assert unpack(packed)==art
            data=imd5(packed); raw[name]=len(art)
        struct.pack_into(">II",head,node+4,at-1600,len(data))
        parts.append(pad(data,32)); at+=len(parts[-1])
    assert set(raw)=={"banner.bin","icon.bin","sound.bin"}
    struct.pack_into(">3I",head,140,raw["icon.bin"],raw["banner.bin"],raw["sound.bin"])
    head[156:156+840]=NAME.encode("utf-16-be").ljust(84,b"\0")*10
    head[1584:1600]=bytes(16); head[1584:1600]=hashlib.md5(head[64:1600]).digest()
    return bytes(head)+b"".join(parts)

def check_program(dol):
    """IOS starts the program at 0x3400 in real mode: one code section must begin there."""
    h=struct.unpack(">57I",dol[:228])
    starts={h[18+i]&0x3fffffff for i in range(7) if h[36+i]}
    assert 0x3400 in starts,[hex(s) for s in starts]
    assert all((h[i]|h[18+i]|h[36+i])%32==0 for i in range(18) if h[36+i]),"sections must be 32-byte aligned"
    return dol

def unsigned(b,counter):
    b[4:260]=bytes(256)
    for i in range(65536):
        struct.pack_into(">H",b,counter,i)
        if not sha1(b[320:])[0]: return
    raise SystemExit("No counter found")

def main():
    base=(channel.parent/"tools/wii-channel/base.wad").read_bytes()
    assert hashlib.sha256(base).hexdigest()==BASE
    head,ticket,title,key,apps=contents(base)
    ticket=bytearray(ticket); title=bytearray(title[:0x1e4+36*2])
    tid=struct.pack(">I",0x10001)+TITLE
    ticket[0x1dc:0x1e4]=tid
    ticket[0x1bf:0x1cf]=AES.new(COMMON,AES.MODE_CBC,tid+bytes(8)).encrypt(key)
    title[0x184:0x18c]=struct.pack(">Q",1<<32|IOS)
    title[0x18c:0x194]=tid
    struct.pack_into(">I",title,0x194,1)
    struct.pack_into(">H",title,0x19c,3)       # region free
    struct.pack_into(">I",title,0x1d8,3)       # hardware access (AHB, disc video), as <ahb_access/> in Homebrew Channel
    struct.pack_into(">HHH",title,0x1dc,VERSION,2,1)
    data=b""
    for i,app in enumerate((banner(apps[0]),check_program((here/"build/forwarder.dol").read_bytes()))):
        r=0x1e4+36*i
        struct.pack_into(">IHHQ",title,r,i,i,1,len(app)); title[r+16:r+36]=sha1(app)
        data+=pad(AES.new(key,AES.MODE_CBC,struct.pack(">H",i)+bytes(14)).encrypt(pad(app,16)))
    unsigned(title,0x1d4); unsigned(ticket,0x1f2)
    head=bytearray(head); struct.pack_into(">III",head,20,len(title),len(data),0)
    wad=bytes(head)+pad(bytes(ticket))+pad(bytes(title))+data
    _,_,t,_,back=contents(wad); assert len(back)==2 and t[0x18c:0x194]==tid
    (channel/"channel.wad").write_bytes(wad)
    print("channel.wad",len(wad),hashlib.sha256(wad).hexdigest())
if __name__=="__main__":main()
