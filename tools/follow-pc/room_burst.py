"""Exercise the Wii ENet allocator with four-player room updates. Linux, no sockets or credentials."""
from pathlib import Path
import re
import subprocess as sp
import sys
import tempfile

root = Path(sys.argv[1]).resolve()
game = root / 'game-code/PPOnline'
enet = root / 'dolphin/Externals/enet/enet'
source = (game / 'source/wii/mmlink.cpp').read_text()
kib = int(re.search(r'unsigned char pool\[(\d+)\*1024\]', source)[1])
assert 'maximumWaitingData=12*1024' in source
test = r"""
#include <enet/enet.h>
#include "wii/enet_context.h"
#include <cassert>
#include <cstring>
#include <cstdio>
#include <deque>
#include <vector>
#include <algorithm>
namespace wii { EnetContext matchEnet; }
using Bytes=std::vector<unsigned char>;
struct Side {
    wii::EnetContext ctx{};
    ENetHost* host{};
    ENetPeer* peer{};
    std::deque<Bytes> inbound;
    unsigned received{}, connected{};
};
Side side[2];
unsigned at;
int deliver(unsigned, unsigned short port, const void* buffers, unsigned count) {
    const ENetBuffer* b=(const ENetBuffer*)buffers;
    assert(port==side[1-at].ctx.port);
    Bytes bytes;
    for(unsigned i=0;i<count;++i) {
        auto ptr=(const unsigned char*)b[i].data;
        bytes.insert(bytes.end(),ptr,ptr+b[i].dataLength);
    }
    assert(bytes.size()<=1472);
    side[1-at].inbound.push_back(bytes);
    return int(bytes.size());
}
int take(unsigned& ip,unsigned short& port,void* output,unsigned size) {
    auto& q=side[at].inbound;
    if(q.empty()) return 0;
    ip=0x7f000001; port=side[1-at].ctx.port;
    const Bytes& b=q.front();
    int n=int(b.size());
    assert(b.size()<=size);
    std::memcpy(output,b.data(),b.size());
    q.pop_front();
    return n;
}
void current(unsigned s,unsigned now) {
    at=s;
    wii::matchEnet=side[s].ctx;
    wii::matchEnet.clock=now;
}
bool service(unsigned i,unsigned now) {
    current(i,now);
    Side& s=side[i];
    for(unsigned budget=0;budget<16;++budget) {
        ENetEvent e{};
        int n=enet_host_service(s.host,&e,0);
        if(wii::matchEnet.exhausted) return false;
        assert(n>=0);
        if(!n) break;
        if(e.type==ENET_EVENT_TYPE_CONNECT) {s.connected++;s.peer=e.peer;}
        else {
            assert(e.type==ENET_EVENT_TYPE_RECEIVE && e.channelID==0);
            auto p=e.packet;
            assert(p->dataLength>=64);
            unsigned key=s.received++;
            for(unsigned j=0;j<p->dataLength;++j) assert(p->data[j]==(unsigned char)(key+j));
            enet_packet_destroy(p);
        }
    }
    return true;
}
void queue(unsigned i,unsigned now,unsigned key,unsigned n) {
    current(i,now);
    auto p=enet_packet_create(nullptr,n,ENET_PACKET_FLAG_RELIABLE);
    assert(p);
    for(unsigned j=0;j<n;++j) p->data[j]=(unsigned char)(key+j);
    assert(!enet_peer_send(side[i].peer,0,p));
    enet_host_flush(side[i].host);
    assert(!wii::matchEnet.exhausted);
}
unsigned exercise(unsigned capacity,unsigned rounds) {
    alignas(8) static unsigned char client[POOL_BYTES];
    alignas(8) static unsigned char server[128*1024];
    for(unsigned i=0;i<2;++i) {
        Side& s=side[i]; s=Side{};
        s.ctx={i?server:client,i?unsigned(sizeof server):capacity,0,(unsigned short)(43324+i),false,deliver,take};
        s.ctx.reset(); current(i,0);
        ENetAddress addr{ENET_HOST_ANY,s.ctx.port};
        s.host=enet_host_create(&addr,1,3,0,0);
        assert(s.host && !wii::matchEnet.exhausted);
    }
    current(0,0);
    side[0].host->maximumPacketSize=8192;
    side[0].host->maximumWaitingData=12*1024;
    ENetAddress addr{ENET_HOST_TO_NET_32(0x7f000001),side[1].ctx.port};
    assert(enet_host_connect(side[0].host,&addr,3,0));
    for(unsigned t=1;t<100;t+=5) assert(service(0,t) && service(1,t));
    assert(side[0].connected==1 && side[1].connected==1);
    unsigned r=0,expected=0;
    for(;r<rounds;++r) {
        unsigned t=100+r*40;
        // One request in flight, then a burst of state updates within the 12 KiB receive limit.
        queue(0,t,r,128+r%1856);
        unsigned messages=3+r%4;
        unsigned bytes=12288-(r*53)%6000;
        for(unsigned m=0;m<messages;++m) queue(1,t,expected++,bytes/messages);
        if(!service(0,t+2)) break;
        assert(service(1,t+4) && service(0,t+6) && service(1,t+8));
        assert(side[0].received==expected && side[1].received==r+1);
    }
    for(unsigned i=0;i<2;++i) { current(i,0); enet_host_destroy(side[i].host); }
    return r;
}
int main() {
    constexpr unsigned rounds=3072;
    auto control=exercise(24*1024,rounds);
    std::printf("24 KiB comparison completed %u of %u bursts\n",control,rounds);
    auto candidate=exercise(POOL_BYTES,rounds);
    std::printf("%u KiB completed %u of %u bursts\n",POOL_BYTES/1024,candidate,rounds);
    return int(candidate!=rounds);
}
"""
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    (d / 'test.cpp').write_text(test)
    cc = ['-O1', '-g', '-fsanitize=undefined', '-fno-sanitize-recover=all', '-I'+str(enet/'include')]
    files = [enet/(name+'.c') for name in ('host','list','packet','peer','protocol','compress')]
    sp.run(['gcc', *cc, '-c', *files], cwd=d, check=True)
    sp.run(['g++', '-std=c++17', *cc, '-DWII_HOST_TEST=1', '-DPOOL_BYTES='+str(kib*1024),
            '-I'+str(game/'include'), game/'source/wii/enet_context.cpp', 'test.cpp',
            *sorted(d.glob('*.o')), '-o', 'test'], cwd=d, check=True)
    sp.run([d/'test'], cwd=d, check=True)
