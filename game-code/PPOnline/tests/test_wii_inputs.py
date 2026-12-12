"""Compare the Wii wire format with the pinned Dolphin implementation."""
from pathlib import Path
import subprocess
import tempfile

src=Path("../../dolphin/Source/Core/Core/Rollback/InputSuggest.cpp").read_text(encoding="utf8")
def function(signature):
    start=src.index(signature)
    return src[start:src.index("\n}",start)+2]
with tempfile.TemporaryDirectory() as tmp:
    cpp=Path(tmp)/"check.cpp"
    cpp.write_text("""
#include <cstring>
#include <cassert>
#include <random>
#include "wii/inputs.h"
#include "wii/udp.h"
using u8=unsigned char;
using u32=unsigned;
using s32=int;
constexpr u8 DATAGRAM='S', VERSION=1;
constexpr unsigned HEADER_SIZE=10;
""" + function("void Encode(s32 frame, u32 seq, const u8* input, std::size_t") + "\n" +
        function("bool Decode(const u8* data, std::size_t size, std::size_t input_bytes") + """
static wii::Transport net{};
static u8 pad[64], wire[74];
static int frame;
static unsigned seq,count;
static void check(int f,unsigned s,const u8* p) {
    assert(f==frame && s==seq && !memcmp(p,pad,64));
    ++count;
}
int main() {
    std::mt19937 rng(77);
    wii::InputLink link{};
    net.set(wii::Playing);
    assert(!link.send(net,0,pad));
    link.peerAccepts=true;
    link.hint=check;
    for(int i=0;i<100000;++i) {
        frame=rng()&0x7fffffff;
        link.sequence=seq=rng();
        for(auto& b:pad) b=rng();
        Encode(frame,seq,pad,64,wire);
        assert(link.receive(wire,74));
        assert(link.send(net,frame,pad));
        auto* p=net.tx.front();
        int f; unsigned s; const u8* in;
        assert(p && Decode(p->bytes,p->size,64,&f,&s,&in));
        assert(f==frame && s==seq && !memcmp(in,pad,64));
        net.tx.pop();
    }
    for(unsigned n=0;n<74;++n) assert(!link.receive(wire,n));
    assert(!link.receive(wire,75));
    wire[1]=2; assert(!link.receive(wire,74));
    wire[1]=1; wire[5]=255; assert(!link.receive(wire,74));
    assert(count==100000 && link.sent==count && link.received==count);
    link.clearGone=true;
    memset(pad+57,1,3);
    assert(link.send(net,frame,pad));
    for(int i=67;i<=69;++i) assert(net.tx.front()->bytes[i]==0);
    assert(link.send(net,frame,pad) && link.send(net,frame,pad));
    assert(!link.send(net,frame,pad) && net.send(pad,64));
    for(int delay=0;delay<=8;++delay) {
        int t=42+1+(delay>0?delay-1:0);
        for(int dt=-1;dt<=33335;++dt) {
            int k=dt<=0?0:(dt+16666)/16667;
            for(int last=t-2;last<=t+1;++last) {
                int expected=k>0 && k<=2 && last+1==t+k-1 ? last+1 : -1;
                assert(wii::earlyTarget(42,last,delay,dt,16667)==expected);
            }
        }
    }
}
""")
    exe=cpp.with_suffix(".exe")
    subprocess.run(["g++","-std=c++17","-O2","-Iinclude",cpp,"source/wii/inputs.cpp",
                    "source/wii/udp.cpp","-o",exe],check=True)
    subprocess.run([exe],check=True)
    print("PASS 100000 Dolphin wire round trips, queue reserve, malformed inputs and early timing boundaries")
