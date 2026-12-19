"""Test PPOnline 0.2.59 elapsed time accounting in a PPC CPU sandbox.
Usage: python clock_vectors.py path/to/PPOnline.rel
Dependency: unicorn 2.1.4. Reads a local file. No service or device needed.
"""
import struct,sys,hashlib
from pathlib import Path
from unicorn import Uc, UC_ARCH_PPC, UC_MODE_32, UC_MODE_BIG_ENDIAN
from unicorn.ppc_const import UC_PPC_REG_3,UC_PPC_REG_29
b=Path(sys.argv[1]).read_bytes()
if hashlib.sha256(b).hexdigest()!='630c6210bb57a812dfecab52a5ff9c8c913311a88ad67f117001cf0408c42425':
 raise ValueError('Requires the exact Preview PPOnline.rel')
# Original code at file +14588 through +145e4. Map section 6 to a test page.
code=bytearray(b[0x14588:0x145e8])
assert code[4:8].hex()=='7c6c42a6'
code[4:8]=bytes.fromhex('60000000') # supply r3 from the vector
for lo,addr in [(0x92,0x614),(0x9a,0x618),(0xa2,0x614),(0xb2,0x61c),(0xbe,0x618),(0xd2,0x61c),(0xe2,0x618),(0xe6,0x61c)]:
 struct.pack_into('>H',code,lo-0x88,addr)
u=Uc(UC_ARCH_PPC,UC_MODE_32|UC_MODE_BIG_ENDIAN)
u.mem_map(0,0x3000);u.mem_write(0x1000,bytes(code))
def test(prev,ms,rem,now):
 u.mem_write(0x614,struct.pack('>III',prev,ms,rem))
 u.reg_write(UC_PPC_REG_3,now);u.reg_write(UC_PPC_REG_29,(-60750)&0xffffffff)
 u.emu_start(0x1000,0x1060,count=64)
 r=struct.unpack('>III',u.mem_read(0x614,12))
 elapsed,carry=divmod(((now-prev)&0xffffffff)+rem,60750)
 assert r==(now,(ms+elapsed)&0xffffffff,carry),r
 return r
for v in [(0,0,0,0),(0,0,0,60750),(0xfffffff0,500,0,0x20),(1000,15,99,1000),(1000,15,0,999),(0,0,0,0xffffffff),(0,0xffffffff,60749,1),(0,0,0,0x80000000)]:
 print(v,'->',test(*v))
state=(0xffff0000,0,0)
for i in range(12000):state=test(*state,(state[0]+1012500)&0xffffffff)
assert state[1:]==(200000,0)
print('12000 frames and 8 boundary cases passed')