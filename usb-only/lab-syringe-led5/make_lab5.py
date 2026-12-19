"""Offline LAB 4 to LAB 5 diagnostic delta for the exact private build.
Usage: python make_lab5.py Preview059-LED-LAB4.zip lab5.zip
Does not replace an existing output file. Never run against an installed app.
"""
from pathlib import Path as P
import sys,struct,hashlib,zipfile
def patch(source):
 assert hashlib.sha256(source).hexdigest()=='b93c4cc08187eae9f190d0b845a09894b267308894922dde0f247082f6ec216a'
 b=bytearray(source)

 def off(x):
  assert 0xe1a0<=x<0xe760 or 0xe9a0<=x<0xee40
  return 1495816+x-0xe1a0 if x<0xe760 else 1497288+x-0xe9a0
 def put(x,*w):struct.pack_into('>'+str(len(w))+'I',b,off(x),*w)
 def br(x,y):return 0x48000000|((y-x)&0x3fffffc)
 put(0xe57c,0x3c608000);put(0xe5ec,0x3c60803f);put(0xe708,0x90850008)
 # sy_core rank: archive lookup 4, initializing 2, loading 3, each loaded 1, done 4.
 # Use only USB-installed code space. Replace 4 external OSReport relocations in RAM.
 for addr,n in [(0xe9fc,1),(0xebc8,2),(0xebd0,3),(0xea0c,4)]:
  put(addr,0x39600000+n,br(addr+4,0xe9ac))
 # compact driver's callback setup. Fail closed if the expected relocation is absent.
 w=[0x7c0802a6,0x9421fff0,0x90010014,0x3ca08041,0x60a5f3b8,0x3d80803f]
 for i,addr in enumerate([0xe2b4,0xe300,0xe308,0xe364,0xe37c,0xe384,0xe4c0,0xe4e8]):
  w.extend([0x388c0000+addr,0x90850000+i*4])
 put(0xe1a0,*w,0x3c608059,br(0xe1fc,0xe21c))
 put(0xe758,0x40820000+((0xe200-0xe758)&65535))
 # Check the initializing OSReport target on the pinned build.
 put(0xe200,0x818311d4,0x3d8c7fe3,0x280c8600,0x40820000+0xe75c-0xe20c,br(0xe210,0xeb0c))
 put(0xeb08,br(0xeb08,0xeb18),0x3d80803e,0x618cebc8,br(0xeb14,0xea18),0x3ca08000,0x3cc0803f,0x60bc0001)
 put(0xea18,0x918311d4,0x398c0008,0x918311dc,0x398cfe2c,0x918311a4,0x398c0010,0x918311e4,br(0xea34,0xea0c))
 if hashlib.sha256(b).hexdigest()!='bee650f7c4ddf2a602efd82510c9798eb06ae55670cb46621c6e835bd593bec3':
  raise ValueError('Unexpected output')
 return bytes(b)
if __name__=='__main__':
 prefix='apps/bo-preview/'
 with zipfile.ZipFile(sys.argv[1]) as z:
  data=patch(z.read(prefix+'boot.dol'))
  meta=z.read(prefix+'meta.xml')
 if b'LED LAB 4' not in meta:raise ValueError('Expected LED LAB 4')
 with zipfile.ZipFile(sys.argv[2],'x',compression=8) as z:
  z.writestr(prefix+'boot.dol',data)
  z.writestr(prefix+'meta.xml',meta.replace(b'LED LAB 4',b'SYR LAB 5'))
