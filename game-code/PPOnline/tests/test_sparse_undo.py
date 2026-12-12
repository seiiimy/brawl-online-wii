"""Exercise the bounded journal with online deltas, errors and forks."""
from pathlib import Path
import subprocess
import tempfile

with tempfile.TemporaryDirectory() as tmp:
    src=Path(tmp)/"sparse.cpp"
    src.write_text(r"""
#include "wii/sparse_undo.h"
#include "wii/sparse_layout.h"
#include <cassert>
#include <cstdio>
#include <random>
#include <vector>
using Undo=wii::SparseUndo;
using Image=std::vector<unsigned>;
constexpr unsigned P=Undo::Page;
int main() {
    std::mt19937 rng(31337);
    Image pool(736*256,0), live(48*P,0), prev[8], warm=live;
    Image bits(P,0);
    auto blank=Undo::tag(bits.data());
    for(unsigned k=0;k<P*32;++k) {
        bits[k/32]=1u<<(k%32);
        assert(Undo::tag(bits.data())!=blank);
        bits[k/32]=0;
    }
    Undo u{};
    assert(!u.start(live.data()) && !u.capture(live.data()));
    assert(!u.warm(nullptr,P,pool.data(),pool.size()));
    assert(!u.warm(live.data(),P-1,pool.data(),pool.size()));
    assert(!u.warm(live.data(),P,pool.data(),8));
    for(unsigned p=0;p<12;++p) warm[p*P]=5;
    assert(u.warm(warm.data(),live.size(),pool.data(),pool.size()));
    assert(u.start(live.data()) && u.hot==12 && !u.start(live.data()));
    unsigned id=0;
    prev[0]=live;
    for(unsigned round=0;round<160;++round) {
        for(unsigned tick=0;tick<11;++tick) {
            for(unsigned i=0;i<12*P;++i) {
                unsigned mode=(tick+round)%5;
                if(mode==0) live[i]^=rng();
                if(mode==1) live[i]^=i%9;
                if(mode==2) live[i]^=i%3?0:0x1000000;
                if(mode==3) live[i]^=i%2?0x80000000:0x13;
            }
            for(unsigned k=0;k<4;++k) {
                unsigned offset=(12+rng()%36)*P;
                for(unsigned j=0;j<51;++j)
                    live[offset+rng()%P]^=rng()>>(8*(k%4));
            }
            assert(u.capture(live.data()));
            prev[++id%8]=live;
        }
        assert(!u.restore(live.data(),id-8));
        assert(!u.restore(live.data(),id));
        live[0]^=1;
        assert(!u.restore(live.data(),id-1));
        live[0]^=1;
        id-=1+rng()%7;
        assert(u.restore(live.data(),id));
        assert(live==prev[id%8]);
    }
    // A correction arrives one tick beyond the last committed image.
    // Verify every target, then continue on the corrected branch.
    for(unsigned round=0;round<350;++round) {
        for(unsigned i=0;i<7;++i) {
            live[rng()%(12*P)]^=rng();
            live[12*P+rng()%(36*P)]^=rng();
            assert(u.capture(live.data()));
            prev[++id%8]=live;
        }
        for(unsigned j=0;j<12*P;++j) live[j]^=rng();
        for(unsigned j=0;j<4;++j) live[12*P+rng()%(36*P)]^=rng();
        assert(!u.restorePending(live.data(),id-7));
        assert(!u.restorePending(live.data(),id+1));
        id-=round%7;
        assert(u.restorePending(live.data(),id));
        assert(!u.failed && u.next==id && live==prev[id%8]);
    }
    std::puts("350 pending corrections with continued capture passed");
    // Both a fully hot and a fully cold image can be stationary.
    for(unsigned kind=0;kind<2;++kind) {
        warm=live;
        if(kind) for(unsigned p=0;p<48;++p) warm[p*P]^=1;
        assert(u.warm(warm.data(),live.size(),pool.data(),pool.size()));
        assert(u.start(live.data()) && u.hot==kind*48);
        for(unsigned i=0;i<8;++i) assert(u.capture(live.data()));
        assert(u.restore(live.data(),1) && live==prev[id%8]);
    }
    // Split pages, nonmonotonic backing addresses and guard words.
    using Layout=wii::SparseLayout;
    Layout layout;
    for(unsigned cut=1;cut<=P;++cut) {
        Image buf(5*P,0xfeedface);
        Layout::Span spans[]={{buf.data()+3*P,cut},{buf.data()+1,2*P-cut},
                              {buf.data()+2*P+1,P-1},{buf.data()+4*P,1}};
        auto* space=pool.data();
        unsigned left=0;
        assert(!layout.build(spans,4,3*P,space,left));
        space=pool.data(); left=pool.size();
        assert(layout.build(spans,4,3*P,space,left));
        Undo mapped{};
        mapped.mapped=layout.pages;
        layout.transfer(false);
        assert(mapped.warm(buf.data(),3*P,space,left));
        spans[0].data[0]^=1;
        layout.transfer(false);
        assert(mapped.start(buf.data()));
        Image start=buf;
        for(unsigned t=0;t<7;++t) {
            for(auto& s:spans) {
                s.data[0]^=rng();
                s.data[s.words-1]^=rng();
            }
            layout.transfer(false);
            assert(mapped.capture(buf.data()));
        }
        assert(mapped.restore(buf.data(),0));
        layout.transfer(true);
        assert(buf==start);
    }
    std::puts("256 split layouts with seven-frame rewind and guards passed");
    // Too little space for even a single dense log. Never allow a
    // partial journal to roll back.
    assert(u.warm(warm.data(),live.size(),pool.data(),Undo::Buckets*P+48+live.size()+4));
    assert(u.start(live.data()));
    for(auto& v:live) v=rng();
    assert(!u.capture(live.data()) && u.failed);
    assert(!u.start(live.data()) && !u.restore(live.data(),0));

    // Find two independent pages that map to the same three stripes.
    // Ambiguous recovery must invalidate the capture.
    Image seen(Undo::Width*Undo::Width*Undo::Width,0);
    unsigned a=0,b=0;
    for(unsigned i=1;i<8192;++i) {
        unsigned key=0;
        for(unsigned j=0;j<3;++j) key=key*Undo::Width+(Undo::bucket(i,j)%Undo::Width);
        if(seen[key]) {a=seen[key]; b=i; break;}
        seen[key]=i;
    }
    assert(a && b);
    live.assign((b+1)*P,0);
    assert(u.warm(live.data(),live.size(),pool.data(),pool.size()));
    assert(u.start(live.data()));
    live[a*P]=1; live[b*P]=2;
    assert(!u.capture(live.data()) && u.failed && !u.restore(live.data(),0));
    live[a*P]=0; live[b*P]=0;
    assert(u.warm(live.data(),live.size(),pool.data(),pool.size()));
    assert(u.start(live.data()));
    live[a*P]=1; live[b*P]=2;
    assert(!u.restorePending(live.data(),0) && u.failed);
    std::puts("1760 captures, 160 forks, stationary rings, overflow and ambiguous parity passed");
}
""")
    exe=src.with_suffix(".exe")
    for flags in ([],["-DBO_SPARSE_SMALL"],["-DWII_SPARSE_AUDIT"]):
        subprocess.run(["g++","-std=c++17","-O2","-Wall","-Wextra","-Iinclude",*flags,src,"-o",exe],check=True)
        subprocess.run([exe],check=True)
