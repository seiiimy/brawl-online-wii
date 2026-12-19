from pathlib import Path
import sys,struct
D=Path(__file__).resolve().parent

from elftools.elf.elffile import ELFFile
from unicorn import *
from unicorn.ppc_const import *
def run(fix=True,mode='normal'):
 u=Uc(UC_ARCH_PPC,UC_MODE_PPC32|UC_MODE_BIG_ENDIAN)
 u.mem_map(0x80000000,0x1800000)
 u.mem_map(0x90000000,0x800000)
 u.mem_map(0xcd000000,0x1000)
 if fix:
  g=Path('lab50.gct').read_bytes()
  u.mem_write(0x80566528,g)
  code=g[102376+1664:]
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
   if fix:assert n<=8 and r(0xcd0000c0)&32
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
   if (struct.unpack_from(">I",g,102376+(a-0x803ee1a0 if a<0x803ee9a0 else a-0x803ee9a0+1664))[0] if fix and not 0x803ee820<=a<0x803ee9a0 else r(a))&0xfc1fffff in (0x7c0c42a6,0x7c0c42e6):
    u.hook_add(UC_HOOK_CODE,clock,begin=a,end=a)
 def call(a,*args):
  put(1,0x817f0000)
  for i,x in enumerate(args):put(3+i,x)
  u.reg_write(UC_PPC_REG_LR,0x80010000)
  u.emu_start(a,0x80010000,count=15000000)
  assert stop or u.reg_read(UC_PPC_REG_PC)==0x80010000,hex(u.reg_read(UC_PPC_REG_PC))
  if fix:assert bool(r(0xcd0000c0)&32)==(mode=="hang" and bool(stop))
  return reg(3)
 if fix:
  call(0x80566528+102112)
  assert bytes(u.mem_read(0x803ee1a0,1664))==g[102376:102376+1664]
  with open('ram50.elf','rb') as f:
   addr=ELFFile(f).get_section_by_name('.symtab').get_symbol_by_name('g_seen_clean')[0].entry.st_value
  expected=bytearray(code);expected[addr-0x803ee9a0]=1
  assert bytes(u.mem_read(0x803ee9a0,len(code)))==expected
 else:call(0x803ee1a0)
 t=0x8041f3b8
 disk=0x80601000
 assert call(r(t),disk)==0
 mount=call(r(t+8),disk)
 if stop:return stop[0],len(reads)
 assert mount==0
 done=0x80602000
 if mode=='overlay':
  buf=0x80610000
  def rd(start,n=1):
   assert call(r(t+20),disk,buf,start,n,done)==0 and r(done)==n
   return bytes(u.mem_read(buf,512*n))
  def wr(start,data):
   u.mem_write(buf,data)
   rc=call(r(t+24),disk,buf,start,len(data)//512,done)
   return rc,r(done)
  if mode=='overlay':
   assert wr(241791615,bytes(1024))==(21,0)
   assert wr(0xffffffff,bytes(512))==(21,0)
   assert wr(8,b'a'*1024)==(0,2)
   assert wr(9,b'b'*512)==(0,1)
   call(0x80566528+102112)
   assert rd(7,4)==bytes([36231%256])*512+b'a'*512+b'b'*512+bytes([36231%256])*512
   assert wr(20,b'c'*512*94)==(0,94)
   assert rd(20,94)==b'c'*512*94
   wr(200,bytes(512))
   assert stop==['BO USB RAM full']
   print('PASS bounds, overlap, re-install, 96 sector limit')
   return
 rc=call(r(t+20),disk,0x80610000,7,17,done)
 if rc:return 'silent read '+hex(rc),len(reads)
 if mode=='recover':
  assert reads[:31]==[(0,1)]*31
  reads[:31]=[]
 assert reads==([(0,1),(36231,8),(36239,8),(36247,1)] if fix else [(0,1),(36231,16),(36247,1)]) and r(done)==17
 assert bytes(u.mem_read(0x80610000,17*512))==(bytes([36231%256])*4096+bytes([(36239 if fix else 36231)%256])*4096)+bytes([36247%256])*512
 assert call(r(t+24),disk,0x80610000,7,1,done)==0 and r(done)==1
 return 'OK',len(reads)+(31 if mode=='recover' else 0)
run(True,'overlay')
for m in ['recover','normal','mark','cap','fail','hang','oom','mem1','alignment']:
 b=run(True,m)
 print(m,b)
 assert b[0].startswith(dict(recover='OK',normal='OK',mark='BO USB no USB from loader',cap='BO USB capacity',fail='BO USB read error',hang='IOS pending',oom='BO USB no MEM2',mem1='BO USB no MEM2',alignment='OK')[m])
 if m=='fail':assert b[1]==32
 if m=='oom':assert b[1]==0
 if m=='alignment':assert b[1]==4
 if m=='normal':assert b==('OK',4)

