"""Exercise snapshot/replay ordering and prediction corrections with a deterministic test simulation."""
from pathlib import Path
import subprocess
import tempfile
with tempfile.TemporaryDirectory() as tmp:
    src=Path(tmp)/"exercise.cpp"
    src.write_text("""
#include "wii/rollback.h"
#include <cassert>
#include <cstdio>
#include <random>
using namespace wii;
struct State { unsigned value; int frame; };
State game{},truth{},save[7];
unsigned shown;
bool bad;
void apply(State& s,int f,unsigned a,unsigned b) {
    assert(s.frame==f);
    s.value=1664525*s.value+1013904223+(a*31+b);
    ++s.frame;
}
bool capture(void*,int i,int f) { assert(game.frame==f); save[i]=game; return true; }
bool restore(void*,int i,int f) {
    assert(save[i].frame==f);
    game=save[i];
    return !bad;
}
bool simulate(void*,int f,const unsigned char* a,const unsigned char* b,bool replay) {
    apply(game,f,a[2],b[2]);
    shown+=!replay;
    return true;
}
int main() {
    Rollback r{};
    Simulation sim{nullptr,capture,restore,simulate};
    assert(!r.begin({}) && r.begin(sim));
    std::mt19937 gen(42);
    unsigned char a[64]={},b[7][64]={},hint[64]={};
    for(int base=0;base<700000;base+=7) {
        for(int i=0;i<7;++i) {
            a[2]=gen(); b[i][2]=gen();
            hint[2]=(gen()%2)?b[i][2]:gen();
            r.remote.suggest(base+i,base+i,hint);
            apply(truth,base+i,a[2],b[i][2]);
            assert(r.advance(a));
        }
        assert(!r.advance(a) && !r.fault);
        assert(!r.accept(base+1,b[1]));
        for(int i=0;i<7;++i) assert(r.accept(base+i,b[i]));
        assert(game.value==truth.value && game.frame==truth.frame);
        assert(shown==unsigned(base+7));
    }
    assert(r.maxDepth==7 && r.stalls==100000);
    printf("PASS 700000 fixture frames, %u corrections, %u replayed, depth %u",r.corrections,r.replayed,r.maxDepth);
    bad=true;
    game={};
    assert(r.begin(sim) && r.advance(a));
    b[0][2]=1;
    assert(!r.accept(0,b[0]) && r.fault && !r.advance(a));
}
""")
    exe=src.with_suffix(".exe")
    subprocess.run(["g++","-std=c++17","-O2","-Iinclude",src,"source/wii/rollback.cpp",
                    "source/wii/prediction.cpp","-o",exe],check=True)
    subprocess.run([exe],check=True)
