"""Verify lab logs locally. No account logs are needed. Use python trace5.py dolphin.log."""
from pathlib import Path
import sys,re
t=Path(sys.argv[1]).read_text(errors='replace')
def check(q):
 global pos
 i=t.find(q,pos)
 if i<0:raise ValueError('Missing or out of order '+q)
 pos=i+len(q)
 print(t[t.rfind('\n',0,i)+1:][:9],q)
pos=0
check('common2.pac (size:2583219')
check('pc=8057f28c r3=921623e0')
check('pc=803eea0c')
check('lr=817c96fc')
check('lr=817c9730')
for n in ['AsyncRSP','lavaInjectLoader','lavaNeutralSpawns','PPOnline']:
 check('/pluglab/'+n+'.rel')
 if n=='PPOnline':
  check('/pluglab/PPOnline.rel')
  check('pc=90f583d8')
  check('[PPOnline] plugin PPOnline linked at 90f2e9c0')
 check('lr=817c95e0')
check('lr=817c9748')
check('pc=90f41f28')
print('Loader MMU warnings',t.count('Unable to resolve read'))
print('Specific to the observed addresses in Hero Dolphin. Confirm Online separately.')
