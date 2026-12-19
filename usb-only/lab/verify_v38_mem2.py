from pathlib import Path
import sys,struct
D=Path(__file__).resolve().parent

from elftools.elf.elffile import ELFFile
from unicorn import *
from unicorn.ppc_const import *
def run(fix=False,mode='normal'):
 u=Uc(UC_ARCH_PPC,UC_MODE_PPC32|UC_MODE_BIG_ENDIAN)
 u.mem_map(0x80000000,0x1800000)
 u.mem_map(0x90000000,0x800000)
 if fix:
  with open(sys.argv[1],'rb') as f:
   e=ELFFile(f)
   assert e.header.e_entry==0x803ee1a0
   parts=[e.get_section_by_name(x) for x in ('.blobA','.blobB')]
   size=sum(x.data_size for x in parts)
   assert size<=2800, size
   for x in parts:u.mem_write(x.header.sh_addr,x.data())
   code=parts[1].data()
 else:
  raw=Path(sys.argv[2]).read_text().split('F0000000 00000000',1)[1]
  b=bytes.fromhex(raw)
  assert len(b)==2720
  u.mem_write(0x803ee1a0,b[:1664])
  code=b[1664:]
  u.mem_write(0x803ee9a0,code)
 def w(a,v):u.mem_write(a,struct.pack('>I',v&0xffffffff))
 def r(a):return struct.unpack('>I',u.mem_read(a,4))[0]
 def put(i,v):u.reg_write(UC_PPC_REG_0+i,v&0xffffffff)
 def reg(i):return u.reg_read(UC_PPC_REG_0+i)
 w(0x80002ff0,0 if mode=='mark' else 0x55534232)
 w(0x80002ff4,4)
 reads=[]; stop=[]
 def hook(u,a,size,data):
  if a==0x801db7e8:
   stop.append(bytes(u.mem_read(reg(5),64)).split(b'\0')[0].decode());u.emu_stop()
  elif a==0x800249e4:put(3,{'oom':0,'mem1':0x80710000}.get(mode,0x90100000))
  elif a==0x80213090:
   v=reg(7)
   if reg(4)==0x554d5302:
    w(r(v),512);put(3,0 if mode=='cap' else 242000000);return
   assert reg(4)==0x554d5303
   l,n,p=r(r(v)),r(r(v+8)),r(v+16)
   reads.append((l,n))
   if mode=='hang':
    stop.append('IOS pending (simulated)');u.emu_stop();return
   if (mode=='recover' and len(reads)<32) or mode=='fail' or (mode=='alignment' and r(v+8)%32):
    put(3,1);return
   if fix:assert all(x%32==0 for x in (v,r(v),r(v+8),p))
   buf=bytearray([l%256]*512*n)
   if l==0:
    buf[450]=12;struct.pack_into('<II',buf,454,36224,241791616)
   u.mem_write(p,bytes(buf));put(3,0)
 for a in [0x800249e4,0x80213090,0x801d8600,0x801db7e8]:
  w(a,0x4e800020)
  u.hook_add(UC_HOOK_CODE,hook,begin=a,end=a)
 # Synthetic monotonic time base for mftb (Unicorn may freeze it).
 ticks=[0]
 def clock(uc,a,size,data):
  ticks[0]+=400000
  put((r(a)>>21)&31,ticks[0])
  uc.reg_write(UC_PPC_REG_PC,a+4)
 for start,length in [(0x803ee1a0,1856),(0x803ee9a0,len(code))]:
  for a in range(start,start+length,4):
   if r(a)&0xfc1fffff in (0x7c0c42a6,0x7c0c42e6):
    u.hook_add(UC_HOOK_CODE,clock,begin=a,end=a)
 def call(a,*args):
  put(1,0x817f0000)
  for i,x in enumerate(args):put(3+i,x)
  u.reg_write(UC_PPC_REG_LR,0x80010000)
  u.emu_start(a,0x80010000,count=15000000)
  assert stop or u.reg_read(UC_PPC_REG_PC)==0x80010000,hex(u.reg_read(UC_PPC_REG_PC))
  return reg(3)
 call(0x803ee1a0)
 t=0x8041f3b8
 disk=0x80601000
 assert call(r(t),disk)==0
 mount=call(r(t+8),disk)
 if stop:return stop[0],len(reads)
 assert mount==0
 done=0x80602000
 rc=call(r(t+20),disk,0x80610000,7,17,done)
 if rc:return 'silent read '+hex(rc),len(reads)
 if mode=='recover':
  assert reads[:31]==[(0,1)]*31
  reads[:31]=[]
 assert reads==[(0,1),(36231,16),(36247,1)] and r(done)==17
 assert bytes(u.mem_read(0x80610000,17*512))==bytes([36231%256])*8192+bytes([36247%256])*512
 assert call(r(t+24),disk,0x80610000,7,1,done)==0 and r(done)==1
 return 'OK',len(reads)+(31 if mode=='recover' else 0)
if len(sys.argv)==4:
 actual=run(True)[0]
 print(actual)
 assert actual.startswith('BO USB '+['','before cap','after cap','before read','after read'][int(sys.argv[3])])
 sys.exit()
for m in ['recover','normal','mark','cap','fail','hang','oom','mem1','alignment']:
 a,b=run(False,m),run(True,m)
 print(m,a,b)
 assert b[0].startswith(dict(recover='OK',normal='OK',mark='BO USB no USB from loader',cap='BO USB capacity',fail='BO USB read error',hang='IOS pending',oom='BO USB no MEM2',mem1='BO USB no MEM2',alignment='OK')[m])
 if m=='fail':assert a[1]==b[1]==32
 if m=='oom':assert a==('silent read 0x15',0)
 if m=='alignment':assert a[1]==32
 if m=='normal':assert a==b==('OK',3)
