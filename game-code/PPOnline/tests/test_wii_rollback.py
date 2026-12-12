"""Exercise snapshot/replay ordering and prediction corrections with a deterministic test simulation."""
from pathlib import Path
import subprocess
import tempfile
with tempfile.TemporaryDirectory() as tmp:
    src=Path(tmp)/"exercise.cpp"
    src.write_text("""
#include "wii/rollback.h"
#include "wii/journal.h"
#include <cassert>
#include <cstdio>
#include <random>
using namespace wii;
struct State { unsigned value; int frame; };
State game{},truth{};
Journal<4> journal;
Journal<4>::Entry pool[14];
unsigned char bits[1];
unsigned shown;
bool bad;
void apply(State& s,int f,unsigned a,unsigned b) {
    assert(s.frame==f);
    s.value=1664525*s.value+1013904223+(a*31+b);
    ++s.frame;
}
bool capture(void*,int i,int f) { assert(game.frame==f); return journal.begin(i,f); }
bool restore(void*,int i,int f) {
    return !bad && journal.restore(i,f) && game.frame==f;
}
bool simulate(void*,int f,const unsigned char* a,const unsigned char* b,bool replay) {
    assert(journal.before(1,4) && journal.before(0,sizeof(game)));
    apply(game,f,a[2],b[2]);
    shown+=!replay;
    return true;
}
int main() {
    auto bytes=reinterpret_cast<unsigned char*>(&game);
    assert(!journal.init(bytes,sizeof(game),pool,14,bits,0));
    assert(journal.init(bytes,sizeof(game),pool,7,bits,1));
    assert(!journal.before(0,1) && !journal.begin(1,0));
    assert(journal.begin(0,0) && !journal.before(1,~0u));
    assert(!journal.before(0,sizeof(game)) && journal.failed && !journal.restore(0,0));
    assert(journal.init(bytes,sizeof(game),pool,14,bits,1));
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
    assert(!journal.restore(0,0));
    assert(journal.init(bytes,sizeof(game),pool,14,bits,1));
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
