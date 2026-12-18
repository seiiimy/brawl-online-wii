import sys,struct,re,hashlib
from pathlib import Path
from unicorn import *
from unicorn.ppc_const import *
def run(config,sz):
 u=Uc(UC_ARCH_PPC,UC_MODE_PPC32|UC_MODE_BIG_ENDIAN)
 u.mem_map(0x80000000,0x1800000)
 u.mem_map(0x90000000,0x800000)
 u.mem_write(0x80afff00,b)
 def w(a,v):u.mem_write(a,struct.pack('>I',v&0xffffffff))
 def r(a):return struct.unpack('>I',u.mem_read(a,4))[0]
 def reg(i):return u.reg_read(UC_PPC_REG_0+i)
 def c(a):return bytes(u.mem_read(a,512)).split(b'\0')[0]
 def hook(u,pc,length,x):
  a,d,n=reg(3),reg(4),reg(5)
  result=0
  if pc==0x80cb1814:result=len(bytes(u.mem_read(a,20000)).split(b'\0')[0])
  elif pc==0x80ca33d0: result=int(c(a)[:n].lower()!=c(d)[:n].lower())
  elif pc==0x80cacd3c:
   fmt=c(d)
   data=c(a).splitlines()[0]
   numbers=re.findall(rb'[A-Fa-f0-9]+',data)
   assert len(numbers)==fmt.count(b'%x'),(fmt,data)
   for i,v in enumerate(numbers):w(reg(5+i),int(v,16))
   result=len(numbers)
  elif pc==0x80ca30ac:u.mem_write(a,bytes([d&255])*n);result=a
  elif pc==0x80cad658:u.mem_write(a,bytes(u.mem_read(d,n)));result=a
  u.reg_write(UC_PPC_REG_3,result)
 for addr in (0x80cb1814,0x80ca33d0,0x80cacd3c,0x80bb841c,0x80bbf36c,0x80ca30ac,0x80cad658,0x80b8d8ac):
  w(addr,0x4e800020);u.hook_add(UC_HOOK_CODE,hook,begin=addr,end=addr)
 u.mem_write(0x80000000,b'RSBE01')
 u.mem_write(0x90010000,config+b'\xaa')
 u.mem_write(0x90030000,g)
 for j,val in enumerate([0x90010000,len(config),0x90020000,0,sz,0x90030000]):w(0x80d67c24+j*4,val)
 for i,val in [(1,0x817f0000),(3,7),(4,0),(5,0)]:u.reg_write(UC_PPC_REG_0+i,val)
 try:u.emu_start(0x80bce564,0x80bcefd8,count=5000000)
 finally:print('pc',hex(u.reg_read(UC_PPC_REG_PC)),hex(r(0x80d2b3dc)),hex(r(0x80d2b3e0)),r(0x80d67c34),'guard',bytes(u.mem_read(0x90010000+len(config),1)).hex())
 assert u.reg_read(UC_PPC_REG_PC)==0x80bcefd8
 if r(0x80d67c34):assert bytes(u.mem_read(0x80566528,len(g)))==g
 assert r(0x80d67c34)==105144 and u.mem_read(0x90010000+len(config),1)==bytes([170])
 print('patch bytes',r(0x80d67c30))
 assert r(0x80d67c30)==704*20
 u.reg_write(UC_PPC_REG_1,0x817f0000)
 u.emu_start(0x80bce3f8,0x80b8f074,count=100000)
 assert u.reg_read(UC_PPC_REG_PC)==0x80b8f074
 assert u.mem_read(0x800042b8,4).hex()=='60000000'
 assert u.mem_read(0x803ee1a0,1216)==g[102376:103592]
 assert u.mem_read(0x803ee9a0,1088)==g[103592:104680]
 assert u.mem_read(0x8041f3b8,32).hex()=='803ee2b4803ee300803ee308803ee36c803ee384803ee38c803ee3cc803ee408'
 print('early install PASS')
from r47 import inputs
b,g,cfg=inputs(sys.argv[1])
run(cfg,len(g))
