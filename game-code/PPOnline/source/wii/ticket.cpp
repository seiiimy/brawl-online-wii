#include "wii/ticket.h"
#include <enet/enet.h>
#if ENET_VERSION_MAJOR != 1 || ENET_VERSION_MINOR != 3 || ENET_VERSION_PATCH != 18
#error Use the pinned ENet 1.3.18 submodule
#endif
namespace {
using namespace wii;
struct Block { unsigned size, used; };
#if defined(WII_STAGING) || defined(WII_PLAYER) || defined(WII_TEST_ARENA)
// Post-ENet clients run concurrently. Keep the 17,284-byte journal
// (also used for task order during setup) disjoint from pending fragments.
constexpr unsigned journalLimit=18*1024;
alignas(8) unsigned char pool[journalLimit+16392];
#else
alignas(8) unsigned char pool[32768];
#endif
bool exhausted;
Transport* transport;
ENetHost* host;
ENetPeer* server;
unsigned clockMs, since, length;
TicketState state;
bool signingIn;
char request[2048], account[128];
Match result;
#ifdef WII_STAGING
bool mixedRelay;
#endif
void copyBytes(void* dst, const void* src, unsigned n) {
    for(unsigned i=0;i<n;++i) ((unsigned char*)dst)[i]=((const unsigned char*)src)[i];
}
void wipe() {
    volatile char* p=request;
    for(unsigned i=0;i<sizeof(request);++i) p[i]=0;
    volatile unsigned char* q=pool;
    for(unsigned i=0;i<sizeof(pool);++i) q[i]=0;
}
TicketState finish(TicketState next) {
    if(host) {
        if(server && server->state == ENET_PEER_STATE_CONNECTED)
            enet_peer_disconnect_now(server,0);
        enet_host_destroy(host);
    }
    host=nullptr;
    server=nullptr;
    wipe();
    state=next;
    since=clockMs;
    return next;
}
}
// Single ENet host, one network thread consumer (Transport::step).
// The ENet socket handle borrows the already-bound socket and never closes it.
extern "C" {
void* enet_malloc(size_t size) {
    if(size && size <= sizeof(pool)-sizeof(Block)) {
        unsigned need=((unsigned)size+7u)&~7u;
        need+=sizeof(Block);
        for(unsigned off=0;off<sizeof(pool);) {
            Block* b=(Block*)(pool+off);
            if(!b->used) {
                while(off+b->size<sizeof(pool)) {
                    Block* next=(Block*)(pool+off+b->size);
                    if(next->used) break;
                    b->size+=next->size;
                }
                if(b->size>=need) {
                    if(b->size-need>=16) {
                        Block* tail=(Block*)(pool+off+need);
                        tail->size=b->size-need; tail->used=0; b->size=need;
                    }
                    b->used=1;
                    return b+1;
                }
            }
            off+=b->size;
        }
    }
    exhausted=true;
    return nullptr;
}
void enet_free(void* ptr) { if(ptr) ((Block*)ptr)[-1].used=0; }
enet_uint32 enet_time_get() { return clockMs; }
enet_uint32 enet_host_random_seed() { return clockMs ^ (transport->port<<15); }
ENetSocket enet_socket_create(ENetSocketType kind) {
    return kind==ENET_SOCKET_TYPE_DATAGRAM ? 1 : ENET_SOCKET_NULL;
}
int enet_socket_bind(ENetSocket,const ENetAddress* a) { return a->port==transport->port ? 0 : -1; }
int enet_socket_get_address(ENetSocket,ENetAddress* a) {
    a->host=ENET_HOST_ANY; a->port=transport->port; return 0;
}
int enet_socket_set_option(ENetSocket,ENetSocketOption,int) { return 0; }
void enet_socket_destroy(ENetSocket) {}
int enet_socket_wait(ENetSocket,enet_uint32* condition,enet_uint32) {
    *condition=0; return 0; // host_service always uses timeout 0
}
int enet_socket_send(ENetSocket,const ENetAddress* a,const ENetBuffer* v,size_t count) {
    const Phase phase=transport->state();
    if(!a || (phase!=Searching && phase!=Playing)) return -1;
    const Endpoint dest=phase==Playing ? transport->peer : transport->server;
    if(ENET_NET_TO_HOST_32(a->host)!=dest.ip || a->port!=dest.port) return -1;
    wii::Packet* packet=transport->tx.reserve();
    if(!packet) return 0; // ENet retries reliable messages
    unsigned n=0;
    for(size_t i=0;i<count;++i) {
        if(v[i].dataLength>wii::MaxUdp-n) return -1;
        copyBytes(packet->bytes+n,v[i].data,(unsigned)v[i].dataLength);
        n+=(unsigned)v[i].dataLength;
    }
    packet->size=n;
    transport->tx.publish();
    return (int)n;
}
int enet_socket_receive(ENetSocket,ENetAddress* a,ENetBuffer* v,size_t count) {
    const wii::Packet* packet=transport->receive();
    if(!packet) return 0;
    unsigned n=packet->size;
    if(!count || n>v[0].dataLength) { transport->release(); return -1; }
    a->host=ENET_HOST_TO_NET_32(packet->source.ip);
    a->port=packet->source.port;
    copyBytes(v[0].data,packet->bytes,n);
    transport->release();
    return (int)n;
}
}

namespace wii {
#if defined(WII_STAGING) || defined(WII_PLAYER) || defined(WII_TEST_ARENA)
// finish(RawReady) has destroyed ENet and zeroed the allocator. It stays
// idle for the lifetime of the raw peer. Never lend it to an active host.
unsigned char* journalStorage(unsigned bytes) {
    return !host && state==RawReady && bytes<=journalLimit ? pool : nullptr;
}
#endif
TicketState beginTicket(Transport& net,unsigned now,const Identity& user,Request mode,
                        const char* lan,const unsigned char* code,unsigned count) {
    if(host || state==Draining) return state;
    clockMs=since=now;
    if(net.state()!=Searching || (mode!=Direct && mode!=Unranked && mode!=Hello)) return finish(IoError);
    signingIn=mode==Hello;
    transport=&net;
#ifdef WII_STAGING
    {
    const char* fixture="127.0.0.1:43331";
    unsigned i=0;
    if(lan) while(fixture[i] && lan[i]==fixture[i]) ++i;
    mixedRelay=lan && !fixture[i] && !lan[i];
    }
#endif
    length=encode(request,sizeof(request),user,mode,lan,code,count);
    if(!length) return finish(IoError);
    unsigned i=0;
    while(user.uid[i] && i+1<sizeof(account)) { account[i]=user.uid[i]; ++i; }
    if(user.uid[i]) return finish(IoError);
    account[i]=0;
    exhausted=false;
    ((Block*)pool)->size=sizeof(pool);
    ((Block*)pool)->used=0;
    ENetAddress local={ENET_HOST_ANY,net.port};
    host=enet_host_create(&local,1,3,0,0);
    if(!host) return finish(exhausted?NoMemory:IoError);
    host->maximumPacketSize=8192;
    host->maximumWaitingData=12288;
    ENetAddress remote={ENET_HOST_TO_NET_32(net.server.ip),net.server.port};
    server=enet_host_connect(host,&remote,3,0);
    if(!server || exhausted) return finish(NoMemory);
    state=Connecting;
    return state;
}
TicketState beginPeer(unsigned now) {
    if(state!=Matched || host) return state;
    if(transport->state()!=Playing) return finish(IoError);
    since=clockMs=now;
    exhausted=false;
    ((Block*)pool)->size=sizeof(pool);
    ((Block*)pool)->used=0;
    ENetAddress local={ENET_HOST_ANY,transport->port};
    // The simultaneous incoming and outgoing connects need two peer slots.
    host=enet_host_create(&local,2,3,0,0);
    if(!host) return finish(exhausted?NoMemory:IoError);
    host->maximumPacketSize=2048;
    host->maximumWaitingData=4096;
    ENetAddress remote={ENET_HOST_TO_NET_32(result.opponent.ip),result.opponent.port};
    if(!enet_host_connect(host,&remote,3,result.localToken) || exhausted) return finish(NoMemory);
    state=Punching;
    return state;
}
static TicketState servicePeer(unsigned now) {
    if(transport->state()!=Playing) return finish(IoError);
    if(state==Punching && now-since>=8000) return finish(Timeout);
    for(unsigned i=0;i<8;++i) {
        ENetEvent event;
        int rc=enet_host_service(host,&event,0);
        if(exhausted) return finish(NoMemory);
        if(rc<0) return finish(IoError);
        if(!rc) break;
        if(event.type==ENET_EVENT_TYPE_CONNECT) {
            // The receive queue already requires the exact IP and UDP port.
            // Outbound connects and older clients report zero.
            if(event.data && event.data!=result.remoteToken) return finish(InvalidReply);
            if(state==Punching) { since=now; state=Settling; }
        } else if(event.type==ENET_EVENT_TYPE_RECEIVE) {
#ifdef WII_TEST_MMCLIENT
            // Rust mmclient --punch only. The PC gameplay core never sends pp-hello.
            const char hello[]="pp-hello";
            bool probe=event.packet->dataLength==8 && event.channelID==0;
            for(unsigned j=0;j<8 && probe;++j) probe=event.packet->data[j]==hello[j];
            if(probe && !enet_peer_send(event.peer,0,event.packet)) continue;
#endif
            enet_packet_destroy(event.packet);
        }
    }
    if(state==Settling && now-since>=500) {
        enet_host_flush(host);
        // The borrowed socket remains open. Do not emit an ENet disconnect.
        return finish(RawReady);
    }
    return state;
}
TicketState pollTicket(unsigned now) {
    clockMs=now;
    if(state==Punching || state==Settling) return servicePeer(now);
    if(state==Draining) {
        if(transport->state()==Playing) state=Matched;
        else if(transport->state()!=Switching || now-since>=5000) state=IoError;
        return state;
    }
    if(!host) return state;
    if(transport->state()!=Searching) return finish(IoError);
    if((state==Connecting && now-since>=10000) ||
       ((state==AwaitingAck || state==AwaitingLogin) && now-since>=5000)) return finish(Timeout);
    for(unsigned budget=0;budget<8;++budget) {
        ENetEvent ev;
        int rc=enet_host_service(host,&ev,0);
        if(exhausted) return finish(NoMemory);
        if(rc<0) return finish(IoError);
        if(!rc) break;
        if(ev.type==ENET_EVENT_TYPE_DISCONNECT) return finish(Disconnected);
        if(ev.type==ENET_EVENT_TYPE_CONNECT && state==Connecting) {
            ENetPacket* pkt=enet_packet_create(request,length,ENET_PACKET_FLAG_RELIABLE);
            if(!pkt || enet_peer_send(server,0,pkt)<0) {
                if(pkt) enet_packet_destroy(pkt);
                return finish(NoMemory);
            }
            since=now;
            state=signingIn?AwaitingLogin:AwaitingAck;
        } else if(ev.type==ENET_EVENT_TYPE_RECEIVE) {
            TicketState next=ev.channelID==0 ? parseReply((const char*)ev.packet->data,
                (unsigned)ev.packet->dataLength,state,account,result) : InvalidReply;
            enet_packet_destroy(ev.packet);
            if(next==Matched) {
                enet_host_flush(host);
                finish(Draining);
#ifdef WII_STAGING
                // Only the disposable loopback relay fixture advertises
                // port 43331 from a local port 43321. Keep production and
                // non-loopback peer addresses untouched.
                if(mixedRelay && transport->port==43323 && transport->server.port==43314) {
                    // Pin the data path to the same companion as matchmaking.
                    if(result.opponent.ip!=0x7f000001) return finish(IoError);
                    result.opponent={transport->server.ip,43332};
                } else if(transport->server.same({0x7f000001,43314}) &&
                          transport->port==43321 && mixedRelay && result.opponent.ip==0x7f000001)
                    result.opponent.port=43332;
#endif
                if(!transport->handoff(result.opponent)) state=IoError;
                return state;
            }
            if(next!=InQueue) return finish(next);
            state=next;
        }
    }
    return state;
}
void cancelTicket() { finish(Cancelled); }
#if defined(WII_STAGING) || defined(WII_PLAYER) || defined(WII_TEST_ARENA)
char* roomScratch(unsigned bytes) {
    // finish(RawReady) has destroyed the ENet host and wiped its arena.
    if(host || state!=RawReady || bytes>sizeof(pool)-journalLimit) return nullptr;
    return reinterpret_cast<char*>(pool+journalLimit);
}
#endif
const Match* ticketResult() { return state==Matched || state==Punching || state==Settling || state==RawReady ? &result : nullptr; }
}
