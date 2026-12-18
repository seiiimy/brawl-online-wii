"""Reconstruct lab inputs in memory. No installer or I/O to the game drive."""
from pathlib import Path
import hashlib, struct

def checked(data, digest):
 if hashlib.sha256(data).hexdigest()!=digest:
  raise ValueError('Unexpected SHA-256, use the exact lab inputs in the handoff')
 return data

def word(x):return struct.pack('>I',x)
def branch(a,b):
 assert -0x2000000<=b-a<0x2000000 and not (b-a)%4
 return 0x48000000|((b-a)&0x3fffffc)
base=0x8057fe10
def build(original):
 label='P45'
 g=bytearray(original)
 assert hashlib.sha256(g).hexdigest()=='3f092cd2ec4218acb7e65c5eb92462bb0fa88b6d572ff9aafccf44b49ec4017d'
 def patch(addr,value):
  if 0x803ee1a0<=addr<0x803ee660:k=102376+addr-0x803ee1a0
  elif 0x803ee9a0<=addr<0x803eede0:k=103592+addr-0x803ee9a0
  else:raise ValueError(addr)
  g[k:k+4]=word(value)
 extra=bytearray(464)
 def put(a,*words):
  assert base<=a and a+4*len(words)<=base+len(extra)
  for j,w in enumerate(words):extra[a-base+j*4:a-base+j*4+4]=word(w)
 # Color structs by address. Stop at OSFatal, never call it from the Gecko interrupt.
 put(base,0x3c608057,0x6063fe30,0x3ca58058,0x3885fffc,branch(base+16,0x801db7e8))
 # r5 = low 16 bits from signed li offset plus 0x80580000

 put(base+32,0xffffffff,0x002040ff)
 def report(n,msg):
  a=base+40+8*n
  ptr=base+180+32*n
  put(ptr-4,[0xff0000ff,0xff00ffff,0xff7000ff,0x8000ffff,0x00ffffff,0x00ff00ff,0xffff00ff][n])
  data=(label+' '+msg).encode()+b'\0'
  assert len(data)<=28
  extra[ptr-base:ptr-base+len(data)]=data
  put(a,0x38a00000|(ptr&65535),branch(a+4,base))
  return a
 for n,(addr,msg) in enumerate([(0x803ee4fc,'01 USB2 marker missing'),(0x803ee4e0,'02 invalid USB handle'),(0x803ee634,'03 cap or sector'),(0x803eec24,'05 transfer failed')]):
  patch(addr,branch(addr,report(n,msg)))
 # Refuse writes through the game driver in diagnostic apps.
 patch(0x803ee3cc,0x38600015);patch(0x803ee3d0,0x4e800020)
 a=base+164
 patch(0x803eea34,branch(0x803eea34,a))
 put(a,0x40820008,branch(a+4,report(4,'04 no USB buffer')),branch(a+8,0x803eea38))
 # Read-only facade for this particular FAT32 partition. Never redirect WBFS.
 patch(0x803ee440,0x3c800e69);patch(0x803ee444,0x60847280)
 a=base+368
 patch(0x803ee3b4,branch(0x803ee3b4,a))
 # Unsigned start <= size, count <= size - start. Reject overflow before translation.
 put(a,0x3d000e69,0x61087280,0x7c054040,0x41810024,
     0x7d054050,0x7c064040,0x41810018,0x39000000,0x61088d80,
     0x7ca54214,0x38600000,branch(a+44,0x803ee3b8),
     0x38600000,0x90670000,0x38600015,branch(a+60,0x803ee3bc))
 # Clear BPB_HiddSec on the first sector in RAM only.
 a=base+432
 patch(0x803eebec,branch(0x803eebec,a))
 put(a,0x28188d80,0x4082000c,0x38600000,0x9064001c,branch(a+16,base+96))
 a=base+96
 if label=='V45':
  put(a,0x7c832378,0x7ca47a14,0x80c30000,0x6cc61040,0x2806e169,0x40820018,
      0x80c30004,0x6cc60041,0x28065243,0x40820008,branch(a+40,report(5,'08 common2 header')),
      0x38630200,0x7c032840,0x4180ffd4,0x56e3482c,branch(a+60,0x803eebf0))
 else:
  put(a,0x56e3482c,branch(a+4,0x803eebf0))
 assert len(extra)==464 and len(g)+len(extra)<=105176
 return g+extra
def b(a,z):return 0x48000000|((z-a)&0x3fffffc)
def overlay(g,original):
 x=bytearray(g)
 for pc in [0x803ee4fc,0x803ee4e0,0x803ee634,0x803eec24,0x803eea34]:
  pos=(102376+pc-0x803ee1a0 if pc<0x803ee660 else 103592+pc-0x803ee9a0)
  x[pos:pos+4]=original[pos:pos+4]
 ins=[];labels={};fix=[]
 def here():return base+4*len(ins)
 def mark(k):labels[k]=here()
 def emit(*w):ins.extend(w)
 def jump(op,k):fix.append((len(ins),k));emit(op)
 def patch(pc,val):
  pos=(102376+pc-0x803ee1a0 if pc<0x803ee660 else 103592+pc-0x803ee9a0)
  struct.pack_into('>I',x,pos,val)
 # Expand the shared buffer. 8192-byte DMA, separate count and 44 records (516 bytes each).
 patch(0x803ee5d8,0x38807c20)
 patch(0x803ee60c,b(0x803ee60c,here()))
 emit(0x90c40004,0x2c060000,0x4182000c,0x38000000,0x90062000)
 emit(b(here(),0x803ee610))
 # write(disk, buf, relSector, n, done) - leaf, volatile registers only
 patch(0x803ee3cc,b(0x803ee3cc,here()))
 emit(0x2c070000,0x38600015,0x4d820020,0x38000000,0x90070000,0x2c040000,0x4d820020)
 emit(0x3d000e69,0x61087280,0x7c054040,0x4d810020,0x7d054050,0x7c064040,0x4d810020)
 emit(0x39000000,0x61088d80,0x7ca54214,0x38600001)
 jump(0x48000000,'start')
 # On successful reads, merge shadow sectors before returning.
 patch(0x803eec14,b(0x803eec14,here()))
 emit(0x38600000,0x38960001,0x38bc0000,0x38dd0000,0x38fe0000)
 mark('start')
 emit(0x3d00803f,0x8108ed64,0x2c080000)
 jump(0x41820000,'err')
 emit(0x39082000)
 mark('next')
 emit(0x2c060000)
 jump(0x41820000,'done')
 emit(0x39280004,0x81480000)
 mark('search')
 emit(0x2c0a0000)
 jump(0x41820000,'miss')
 emit(0x80090000,0x7c002800)
 jump(0x41820000,'hit')
 emit(0x39290204,0x394affff)
 jump(0x48000000,'search')
 mark('miss')
 emit(0x2c030000)
 jump(0x41820000,'advance')
 emit(0x81480000,0x280a002c)
 jump(0x40800000,'err')
 emit(0x394a0001,0x91480000,0x90a90000)
 mark('hit')
 emit(0x39690003,0x3984ffff,0x2c030000)
 jump(0x41820000,'copy')
 emit(0x3964ffff,0x39890003)
 mark('copy')
 emit(0x38000200,0x7c0903a6,0x8c0b0001,0x9c0c0001,0x4200fff8)
 mark('advance')
 emit(0x38840200,0x38a50001,0x38c6ffff,0x81470000,0x394a0001,0x91470000)
 jump(0x48000000,'next')
 mark('done')
 emit(0x2c030000,0x38600000,0x4c820020)
 emit(b(here(),0x803eec50))
 mark('err')
 emit(0x38600015,0x4e800020)
 for idx,k in fix:ins[idx]|=(labels[k]-(base+4*idx))& (0x3fffffc if ins[idx]==0x48000000 else 0xfffc)
 assert len(ins)<=92,len(ins)
 struct.pack_into('>'+str(len(ins))+'I',x,104680,*ins)
 # Restore displaced shift and return to transfer loop.
 struct.pack_into('>II',x,104680+448,0x56e3482c,b(base+452,0x803eebf0))
 return bytes(x)

def inputs(folder):
 p=Path(folder)
 original=bytearray(checked((p/'RSBE01.GCT').read_bytes(),'68803b76f9175a74f2e7ed561e509c05e3e410934b32a25c593eceec0ee130f1'))
 original[0x19648:0x1964c]=bytes.fromhex('9603ffe0')
 g=checked(overlay(build(original),original),'7e032059f564f74dc72e67a7d6b3d222b179b670ac60b5f46f843cf11fc7e4bf')
 b=(p/'boot.dol').read_bytes()
 for ver in (b'B38',b'P40',b'P41',b'P45',b'W46',b'P46'):
  b=b.replace(b'usb1:/'+ver+b'.log',b'usb1:/R47.log')
 checked(b,'3d7a197ff2e00b6b16259e31137e454ce737073f28903b72ee2e2d89c246f696')
 cfg=(p/'gc.txt').read_bytes()[:256]+b'\r\n'
 for addr,data in [(0x803ee1a0,g[102376:103592]),(0x803ee9a0,g[103592:104680]),(0x8041f3b8,bytes.fromhex('803ee2b4803ee300803ee308803ee36c803ee384803ee38c803ee3cc803ee408')),(base,g[104680:])]:
  for i,(v,) in enumerate(struct.iter_unpack('>I',data)):cfg+=f'poke({addr+4*i:08X}, {v:08X})\r\n'.encode()
 return b,g,checked(cfg+b'\0','53d6d73206282084f8c6b18db9e55c6fe7f447f1c9da9588585206013adf746f')
