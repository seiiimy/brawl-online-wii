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
#include "wii/early.h"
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
    // The pad thread has its own slot, independent of the full game queue.
    wii::InputLink passes{};
    passes.peerAccepts=true;
    assert(passes.send(net,123,pad,true));
    assert(!passes.send(net,124,pad,true));
    assert(net.hintReady==1 && passes.sent==1);
    Encode(123,0,pad,64,wire);
    assert(!memcmp(net.hintBytes,wire,74));
    struct IO {
        int writes=0;
        bool bindPort(unsigned) {return false;}
        void closePort() {}
        int read(wii::Endpoint&,unsigned char*,unsigned) {return 0;}
        int write(wii::Endpoint,const unsigned char* d,unsigned n) {
            if(++writes==5) assert(n==74 && !memcmp(d,wire,74));
            return n;
        }
    } io;
    for(int i=0;i<3;++i) {
        assert(net.step(io) && net.hintReady==1 && io.writes==i+1);
    }
    assert(net.step(io) && net.hintReady==0 && io.writes==5);
    assert(passes.send(net,124,pad,true) && net.step(io) && io.writes==6);
    wii::Link receiver{};
    assert(receiver.begin(79,0));
    receiver.peer=11;
    receiver.syncs=4;
    receiver.submitted=receiver.acked=receiver.next=receiver.received=4;
    wii::EarlyPass early{};
    wii::Link::Pad sample{},booked{};
    sample.data[63]=1;
    sample.data[58]=77;
    for(unsigned f=4;f<10004;++f) {
        unsigned t=rng(),accepted=0;
        unsigned field=1013513;
        early.arm(f,t);
        assert(!early.capture(t,field,sample,accepted));
        assert(!early.capture(t+field+1,field,sample,accepted));
        sample.data[48]=rng();
        assert(early.capture(t+1+rng()%field,field,sample,accepted));
        assert(accepted==f && !early.capture(t+1,field,sample,accepted));
        assert(early.take(f,booked) && !early.take(f,booked));
        assert(booked.data[58]==0 && booked.data[48]==sample.data[48]);
        assert(net.queueEarly(79,f,booked.data));
        assert(!net.queueEarly(79,f+1,booked.data));
        assert(net.earlyBytes[2]==79 && net.earlyBytes[3]==0);
        assert(!memcmp(net.earlyBytes+18,booked.data,64));
        assert(receiver.submit(f,sample));
        assert(receiver.accept(net.earlyBytes,82,net));
        assert(receiver.accept(net.earlyBytes,82,net));
        wii::Link::Pad local{},remote{};
        assert(receiver.consume(f,local,remote));
        receiver.acked=receiver.next;
        assert(!memcmp(remote.data,booked.data,64));
        assert(net.step(io) && !net.earlyReady);
        early.arm(f,t);
        assert(!early.take(f,booked) && !early.capture(t+1,field,sample,accepted));
    }
    for(unsigned f=3;f<20003;f+=2) {
        unsigned t=rng(),accepted=0;
        const unsigned field=1013513;
        early.arm(f,t);
        sample.data[48]=1;
        assert(!early.capture(t+field+1,field,sample,accepted));
        assert(early.capture(t+field,field,sample,accepted) && accepted==f);
        sample.data[48]=2;
        assert(early.capture(t+2*field,field,sample,accepted) && accepted==f+1);
        assert(!early.capture(t+2*field,field,sample,accepted));
        assert(early.take(f,booked) && booked.data[48]==1);
        early.arm(f+1,t+field);
        assert(!early.capture(t+field+1,field,sample,accepted));
        assert(early.take(f+1,booked) && booked.data[48]==2);
        assert(!early.take(f+1,booked));
    }
    unsigned frameUnsigned=0;
    early.arm(12,0);
    sample.data[56]=255;
    assert(!early.capture(1,30,sample,frameUnsigned));
    sample.data[56]=0;
    sample.data[63]=0;
    assert(!early.capture(1,30,sample,frameUnsigned));
    net.set(wii::Closed);
    assert(!passes.send(net,125,pad,true));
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
                    "source/wii/udp.cpp","source/wii/link.cpp","-o",exe],check=True)
    subprocess.run([exe],check=True)
    print("PASS 100000 Dolphin wire round trips, 10000 early commits, 10000 two-field carry tests, queue reserve, malformed inputs and early timing boundaries")
