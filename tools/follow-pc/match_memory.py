"""Compare Wii match initialization with the corresponding 0.2.76 PC functions on Linux."""
from pathlib import Path
import subprocess as sp
import sys
import tempfile

root=Path(sys.argv[1]).resolve()
pc=(root/'core/src/Rollback/GameplayRollback.cpp').read_text()
blocks=pc[pc.index('std::vector<std::pair<u32, u32>> ReadFreeBlocks('):pc.index('\nnamespace\n{',pc.index('std::vector<std::pair<u32, u32>> ReadFreeBlocks('))]
serial=pc[pc.index('u32 TaskIdCounterFrom('):pc.index('FreeMemoryFill FillFreeMatchMemory(')]
main=r"""
#include "wii/match_memory.h"
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <cstring>
#include <optional>
#include <random>
#include <span>
#include <vector>
using u32=unsigned;
using namespace wii::startMemory;
struct HeapInfo {u32 start,end;};
constexpr u32 Base=0x80590000,Heap=0x80592000,Vars=0x935f0000;
struct Guest {
    std::array<unsigned char,0x10000> mem{};
    u32 vars{},total{};
    u32 word(u32 a) const {
        if(a==0x80585540) return 0x4809aac0; // -> 0x80620000
        if(a==0x8062000c) return 0x3d80935f;
        if(a>=0x80620000 && a<0x80620040) return 0;
        if(a==0x805a0068) return Base;
        if(a==0x80494968) return Base+0x180;
        if(a==0x8049496c) return Heap;
        if(a==0x80494970) return total;
        if(a>=0x80494958 && a<0x80494958+16*0x48) return 0;
        assert(!(a&3) && a>=Base && a<=Base+mem.size()-4);
        u32 v; std::memcpy(&v,mem.data()+a-Base,4); return v;
    }
    std::optional<u32> U32(u32 a) const {return word(a);}
    unsigned char byte(u32 a) const {return mem.at(a-Base);}
    void put(u32 a,u32 v) {
        assert(!(a&3) && a>=Base && a<=Base+mem.size()-4);
        std::memcpy(mem.data()+a-Base,&v,4);
    }
    void fill(u32 a,int value,u32 n) {
        if(a==Vars) {assert(!value && n==0x2200); ++vars; return;}
        assert(a>=Heap && a<=Heap+total && n<=Heap+total-a);
        std::memset(mem.data()+a-Base,value,n);
    }
};
constexpr u32 KEPT_TASK_ID_BASE=0x7fff0000;
"""
body=r"""
int main() {
    static Guest g,ref;
    std::mt19937 rnd(1076);
    for(unsigned it=0;it<12000;++it) {
        g.mem.fill(0); g.vars=0;
        auto put=[&](u32 a,u32 n){g.put(a,n);};
        std::memcpy(&g.mem[0x180],"FighterTechqniq",16);
        u32 sentinel=Heap+64;
        put(Heap+32,sentinel);
        std::vector<u32> free;
        u32 a=sentinel+32;
        for(u32 k=1+rnd()%45;k;k--) {
            u32 n=32+4*(rnd()%201);
            put(a,Heap);put(a+4,n);
            if(n>32 && rnd()%2) free.push_back(a);
            a+=n;
        }
        g.total=a-Heap;
        std::shuffle(free.begin(),free.end(),rnd);
        u32 link=sentinel;
        for(auto p:free){put(link+8,p);link=p;}
        put(link+8,it%2?sentinel:0);
        if(it%4==1 && free.size()) put(link+8,free[0]);
        if(it%4==2) put(sentinel+8,sentinel+36);
        if(it%4==3) put(sentinel+32+4,0);
        ref=g;
        auto blocks=ReadFreeBlocks(ref,{Heap,a});
        u32 bytes=0;
        for(auto [at,n]:blocks) {ref.fill(at,0xcc,n);bytes+=n;}
        auto n=prepare(g);
        assert(n==bytes+0x2200 && g.vars==1 && ref.mem==g.mem);
        std::vector<u32> ids;
        u32 last[18]={};
        u32 want=First+rnd()%512;
        for(int j=0;j<48;++j) {
            u32 task=Base+0x200+64*j;
            int list=rnd()%18;
            put(last[list]?last[list]+8:Base+(list==17?0x130:20+4*list),task);
            last[list]=task;
            u32 id=j%3==0?Kept+rnd()%35:rnd()%0x10700;
            ids.push_back(id);put(task+40,id);
        }
        assert(counter(g,want)==TaskIdCounterFrom(want,ids));
        std::vector<u32> keep=ids;
        u32 next=Kept;
        for(u32 i=0;i<18;++i) for(u32 t=g.word(Base+(i==17?0x130:20+i*4));t;t=g.word(t+8)){
            auto& id=keep[(t-Base-0x200)/64];
            if(id<First || id>=Kept)continue;
            while(std::find(keep.begin(),keep.end(),next)!=keep.end())++next;
            id=next++;
        }
        begin(g);
        assert(g.word(0x8059c668)==First);
        for(int j=0;j<48;++j) assert(g.word(Base+0x200+j*64+40)==keep[j]);
    }
    puts("PASS 12000 heap layouts, 12000 task lists, 576000 task ids and 12000 fighter record resets");
}
"""
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    (d/'test.cpp').write_text(main+blocks+serial+body)
    sp.run(['g++','-std=c++20','-O1','-g','-fsanitize=address,undefined','-fno-sanitize-recover=all',
            '-I'+str(root/'game-code/PPOnline/include'),'test.cpp','-o','test'],cwd=d,check=True)
    sp.run([d/'test'],cwd=d,check=True)
