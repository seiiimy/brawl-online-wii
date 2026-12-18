import sys,struct
from pathlib import Path
from unicorn import *
from unicorn.ppc_const import *
from r47 import inputs
b,g,cfg=inputs(sys.argv[1])
pac=Path(sys.argv[3]).read_bytes() if len(sys.argv)==4 else None
def scenario(fd=4,fail=0,drop=False,sector=512,case=0,index=15,physical=None):
 u=Uc(UC_ARCH_PPC,UC_MODE_PPC32|UC_MODE_BIG_ENDIAN)
 u.mem_map(0x80000000,0x1800000)
 u.mem_map(0x90000000,0x800000)
 u.mem_write(0x80afff00,b)
 def w(a,v):u.mem_write(a,struct.pack('>I',v&0xffffffff))
 def r(a):return struct.unpack('>I',u.mem_read(a,4))[0]
 def setr(i,v):u.reg_write(UC_PPC_REG_0+i,v&0xffffffff)
 def reg(i):return u.reg_read(UC_PPC_REG_0+i)
 sda=0x80d50000
 setr(13,sda)
 w(0x80d2b3e8,fd)
 for i in range(2):
  host=0x90010000+i*4096
  w(sda+1212+4*i,host);w(host+768,3+i)
 closed=[];reads=[]
 def invoke(pc,*args):
  setr(1,0x817f0000)
  for i,a in enumerate(args):setr(i+3,a)
  u.reg_write(UC_PPC_REG_LR,0x80010000)
  u.emu_start(pc,0x80010000,count=1500000)
  if u.reg_read(UC_PPC_REG_PC)==0x801db7e8:
   msg=bytes(u.mem_read(reg(5),32)).split(b'\0')[0].decode()
   assert r(reg(3))==0xffffffff and r(reg(4))==[0,0xff0000ff,0xff00ffff,0xff7000ff,0x00ffffff,0x8000ffff,0x00ff00ff,0xffff00ff,0x00ff00ff][case]
   raise Display(msg)
  assert u.reg_read(UC_PPC_REG_PC)==0x80010000
  return reg(3)
 def hostcall(u,addr,length,unused):
  if addr==0x801db7e8:u.emu_stop();return
  result=0
  if addr==0x80bd1a44:
   w(reg(4),sector);result=242000000 if r(0x80d2b3e8)==fd else -1
  elif addr==0x80c80e94:closed.append(reg(3))
  elif addr==0x800249e4:result=0 if case==4 else 0x90100000
  elif addr==0x80213090:
   vec=reg(7)
   if reg(3)!=fd or drop or fd in closed:result=-1
   elif reg(4)==0x554d5302:w(r(vec),sector);result=242000000
   else:
    assert reg(4)==0x554d5303
    lba,n=r(r(vec)),r(r(vec+8))
    assert all(a%32==0 for a in [vec,r(vec),r(vec+8),r(vec+16)])
    assert r(vec)!=r(vec+8)
    reads.append((lba,n))
    assert 0<n<=16 and r(vec+20)==512*n
    if len(reads)<=fail:result=1
    else:
     i=(lba-36224)*512
     assert 0<=i and i+n*512<=241791616*512
     if physical:
      physical.seek(lba*512)
      data=physical.read(n*512)
      assert len(data)==512*n
     else:data=payload[i:i+512*n].ljust(n*512,b'\0')
     u.mem_write(r(vec+16),data)
  setr(3,result)
 for a in [0x80bd1a44,0x80bd1ac4,0x80c80e94,0x80c81348,0x80c80c28,0x800249e4,0x80213090,0x801d8600,0x801db7e8]:
  w(a,0x4e800020);u.hook_add(UC_HOOK_CODE,hostcall,begin=a,end=a)
 invoke(0x80cf9d88)
 mark=(r(0x80002ff0),r(0x80002ff4))
 invoke(0x80bd1948);invoke(0x80c87ac8)
 u.mem_write(0x803ee1a0,g[102376:102376+1216])
 u.mem_write(0x803ee9a0,g[102376+1216:102376+2304])
 u.mem_write(0x8041f3b8,bytes.fromhex('803ee2b4803ee300803ee308803ee36c803ee384803ee38c803ee3cc803ee408'))
 u.mem_write(0x80566528,g)
 invoke(0x8057f408)
 tbl=0x8041f3b8
 disk,buf,done=0x80601000,0x80610000,0x80602000
 assert invoke(r(tbl),disk)==0
 if case==1:w(0x80002ff0,0)
 if case==2:w(0x80002ff4,35)
 if drop or sector!=512 or case in [1,2]:
  assert invoke(r(tbl+8),disk)!=0
  return
 assert invoke(r(tbl+8),disk)==0

 assert invoke(r(tbl+28),disk,buf)==0 and r(buf)==241791616
 for start,n in [(241791616,1),(241791615,2),(0xffffffff,3),(1,0xffffffff)]:
  w(done,7)
  assert invoke(r(tbl+20),disk,buf,start,n,done)==21 and r(done)==0 and not reads
 def rd(start,n=1):
  assert invoke(r(tbl+20),disk,buf,start,n,done)==0 and r(done)==n
  return bytes(u.mem_read(buf,n*512))
 def wr(start,data):
  assert len(data)%512==0
  u.mem_write(buf,data);w(done,99)
  before=len(reads)
  code=invoke(r(tbl+24),disk,buf,start,len(data)//512,done)
  assert len(reads)==before
  return code,r(done)
 if fail>=3 or case==4:
  payload=bytes(512)
  assert invoke(r(tbl+20),disk,buf,1,1,done)==21 and r(done)==0
  assert len(reads)==(0 if case==4 else 3)
  if case==4:assert wr(1,bytes(512))==(21,0)
  return
 if physical:
  boot=rd(0)
  assert boot[82:88]==b'FAT32 ' and boot[28:32]==bytes(4) and boot[510:]==b'\x55\xaa'
  def val(buf,pos,n=4):return int.from_bytes(buf[pos:pos+n],'little')
  fat=val(boot,14,2);data=fat+boot[16]*val(boot,36)
  cluster=val(boot,44);spc=boot[13]
  def fetch(c):return rd(data+(c-2)*spc,spc)
  def nxt(c):return val(rd(fat+c//128),(c%128)*4)&0xfffffff
  for name in ['PROJECT+','PF','SYSTEM','COMMON2.PAC']:
   raw=fetch(cluster)
   lfn={};found=False
   for off in range(0,len(raw),32):
    e=raw[off:off+32]
    if e[0]==0:break
    if e[0]==229:lfn={};continue
    if e[11]==15:
     lfn[e[0]&63]=e[1:11]+e[14:26]+e[28:32]
     continue
    longname=b''.join(lfn[i] for i in sorted(lfn)).decode('utf-16-le','replace').split(chr(0))[0].upper()
    lfn={}
    short=(e[:8].rstrip()+b'.'+e[8:11].rstrip()).rstrip(b'.')
    if short==name.encode() or longname==name:
     found=True;print('SFN',short)
     cluster=val(e,20,2)*65536+val(e,26,2)
     print(name,cluster,flush=True)
     break
   else:raise AssertionError(name)
   assert found,name
  assert val(e,28)==len(pac)
  content=bytearray()
  while len(content)<len(pac):
   content.extend(fetch(cluster))
   cluster=nxt(cluster)
  assert content[:len(pac)]==pac
  print('PASS exact PAC',len(pac),len(reads))
  # Rehearse FAT32 create, data, close, lookup and readback in the shadow only.
  directory=data+(val(boot,44)-2)*spc
  root=rd(directory,spc)
  free=next(i for i in range(0,len(root),32) if root[i]==0)
  assert b'LAB47   TMP' not in root
  last=(val(boot,32)-data)//spc+1
  hint=val(rd(val(boot,48,2)),492)
  free_cluster=next(i for i in [hint,*range(last,3,-7919),*range(16384,last,4093)] if 3<=i<=last and nxt(i)==0)
  file_lba=data+(free_cluster-2)*spc
  def change(lba,off,part):
   sector=bytearray(rd(lba));sector[off:off+len(part)]=part
   assert wr(lba,bytes(sector))==(0,1)
  for i in range(boot[16]):
   change(fat+i*val(boot,36)+free_cluster//128,(free_cluster%128)*4,b'\xff\xff\xff\x0f')
  record=bytearray(32);record[:12]=b'LAB47   TMP '
  record[20:22]=(free_cluster>>16).to_bytes(2,'little');record[26:28]=(free_cluster&65535).to_bytes(2,'little')
  record[28:]=int(11).to_bytes(4,'little')
  change(directory+free//512,free%512,record)
  assert wr(file_lba,b'only in RAM'.ljust(512,b'\0'))==(0,1)
  viewed=rd(directory,spc)
  pos=viewed.index(b'LAB47   TMP')
  cl=val(viewed,pos+26,2)+(val(viewed,pos+20,2)<<16)
  assert nxt(cl)==0xfffffff and rd(data+(cl-2)*spc)[:val(viewed,pos+28)]==b'only in RAM'
  physical.seek((directory+36224)*512)
  assert physical.read(len(root))==root
  print('PASS shadow FAT32 directory, FAT mirrors and data readback')
  for sector in [1,36224]:
   before=rd(sector)
   modified=bytes([before[0]^0xff])+before[1:]
   assert wr(sector,modified)==(0,1)
   assert rd(sector)==modified
   physical.seek((36224+sector)*512)
   assert physical.read(512)==before
  print('PASS RAM-only roundtrip / physical sectors unchanged')
  return
 payload=bytearray(bytes(range(256))*34)
 payload=bytes(payload)
 data=rd(0,17)

 assert data==payload[:28]+bytes(4)+payload[32:] and reads[-2:]==[(36224,16),(36240,1)]
 assert rd(241791615)==bytes(512) and reads[-1]==(36224+241791615,1)

 for start,n in [(241791616,1),(241791615,2),(0xffffffff,3)]:
  assert wr(start,bytes(n*512))==(21,0)
 assert wr(1,b'Q'*1024)==(0,2)
 assert wr(2,b'R'*512)==(0,1)
 assert rd(0,4)==data[:512]+b'Q'*512+b'R'*512+data[1536:2048]
 assert wr(3,b'Z'*43*512)==(21,42)
 assert rd(1,44)==b'Q'*512+b'R'*512+b'Z'*42*512
 assert wr(2,b'M'*512)==(0,1) and rd(2)==b'M'*512
 assert wr(45,b'Y'*512)==(21,0)
 print('PASS overlap, 44 sector limit, overflow, bounds, no UMS writes')
if len(sys.argv)==4:
 with open(sys.argv[2],'rb',buffering=0) as stream:scenario(physical=stream)
else:
 for args in [{},{'fail':2},{'fail':3},{'drop':True},{'case':1},{'case':2},{'case':4},{'sector':4096}]:
  scenario(**args)
 print('PASS eight scenarios')
