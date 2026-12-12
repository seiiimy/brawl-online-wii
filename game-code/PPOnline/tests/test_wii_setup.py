"""Compare with the exact MatchSeeds function in the upstream checkout."""
from pathlib import Path
import subprocess,tempfile
core=Path("../../core/src/Rollback/GameplaySession.cpp").read_text(encoding="utf8")
start=core.index("std::array<u32, 3> MatchSeeds(")
with tempfile.TemporaryDirectory() as tmp:
    src=Path(tmp)/"reference.cpp"
    src.write_text("""
#include <array>
#include <random>
#include <cassert>
#include "wii/setup.h"
using u32=unsigned;
"""+core[start:core.index("\n}",start)+2]+"""
int main() {
    for(unsigned i=0;i<32;++i) for(unsigned v=0;v<256;++v) {
        unsigned char local[32]={},host[32]={};
        host[i]=v;
        bool valid=!v || (i==20 && v<16);
        assert(wii::mergeVariant(local,host)==valid);
        for(unsigned j=0;j<32;++j) assert(local[j]==(valid?host[j]:0));
    }
    std::mt19937 prng(42);
    for(unsigned i=0;i<10000;i++) {
        unsigned s=i==0?0:i==1?~0u:prng(), n=i<3?0:prng(), out[3];
        wii::matchSeeds(s,n,out);
        auto pc=MatchSeeds(s,n);
        for(int j=0;j<3;j++) assert(out[j]==pc[j]);
    }
    wii::Barrier h={},j={},bad={};
    assert(!h.enter(0,0,true));
    assert(h.enter(42,1,true) && j.enter(42,1,false) && bad.enter(42,2,false));
    assert(!bad.observe(h.local,false,0,20,true) && bad.mismatch);
    assert(!h.observe(j.local,true,0,20,true) && !h.countdown);
    j.local.applied=true;
    assert(!j.observe(h.local,false,0xfffffffbu,20,false) && !j.countdown);
    assert(!j.observe(h.local,false,5,20,false) && j.countdown);
    assert(!h.observe(j.local,true,5,20,false) && h.countdown);
    j.local.atStart=h.local.atStart=true;
    assert(!h.observe(j.local,true,10,20,false) && !h.local.go);
    assert(!h.observe(j.local,true,11,20,true) && h.local.go);
    assert(!j.observe(h.local,false,12,20,false));
    assert(j.observe(h.local,false,21,20,true));
    assert(h.observe(j.local,true,21,20,true));
}
""")
    exe=src.with_suffix(".exe")
    subprocess.run(["g++","-std=c++17","-O2","-Iinclude",src,"source/wii/setup.cpp","-o",exe],check=True)
    subprocess.run([exe],check=True)
print("PASS 8192 variant cases, 10000 upstream MatchSeeds vectors, mismatch, apply, readiness, wrap and RTT")
