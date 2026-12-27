#include "wii/udp.h"
#include "wii/suggest.h"
#include "wii/net_start.h"
#include <revolution/types.h>
#include <OS/OSThread.h>
#include <OS/OSError.h>
#include <IPC/ipcclt.h>
namespace wii {
#ifndef WII_STAGING
bool takeLive(unsigned&,void*);
#endif
namespace {
// Brawl's DWC wrappers are inactive on the offline P+ boot path. Open
// the IOS UDP device on our sole network thread. IPC buffers own their
// cache lines and never alias the game-side rings.
enum { Bind=2,Close=3,Recv=12,Send=13,Socket=15,Nonblocking=4 };
alignas(32) char path[32]="/dev/net/ip/top";
alignas(32) IPCIOVector vec[4];
alignas(32) unsigned arg[16];
alignas(32) unsigned addr[8];
alignas(32) unsigned char payload[1504];
// One handle for good: closing one might take the started network with it.
int device=-1;
bool openDevice() { return device>=0 || (device=IOS_Open(path,IPC_OPEN_NONE))>=0; }
// For the screen when it fails: what the starts answered, the last step (1 device, 2 address, 3 lookup, 4 socket,
// 5 bind), and IOS's answer there.
unsigned started,step;
int answer;
struct IosUdp {
    int fd;
    bool bindPort(unsigned short port) {
        step=4;
        if(!openDevice()) return false;
        arg[0]=2; arg[1]=2; arg[2]=0;
        fd=answer=IOS_Ioctl(device,Socket,arg,12,nullptr,0);
        if(fd<0) return false;
        step=5;
        arg[0]=fd; arg[1]=1; arg[2]=0x08020000|port; arg[3]=0;
        answer=IOS_Ioctl(device,Bind,arg,BindBytes,nullptr,0);
        return answer>=0;
    }
    int write(Endpoint to,const void* bytes,unsigned n) {
        if(n>MaxUdp) return -1;
        for(unsigned i=0;i<n;++i) payload[i]=((const unsigned char*)bytes)[i];
        arg[0]=fd; arg[1]=0; arg[2]=1;
        arg[3]=0x08020000|to.port; arg[4]=to.ip;
        vec[0]={payload,n}; vec[1]={arg,SendBytes};
        return IOS_Ioctlv(device,Send,2,0,vec);
    }
    int read(Endpoint& from,void* bytes,unsigned n) {
        if(n>sizeof(payload)) return -1;
        arg[0]=fd; arg[1]=Nonblocking;
        addr[0]=0x08020000; addr[1]=0;
        vec[0]={arg,8}; vec[1]={payload,n}; vec[2]={addr,8};
        int got=IOS_Ioctlv(device,Recv,1,2,vec);
        if(got==-6) return 0;
        if(got<=0 || unsigned(got)>n || ((addr[0]>>16)&255)!=2) return -1;
        from={addr[1],(unsigned short)addr[0]};
        for(int i=0;i<got;++i) ((unsigned char*)bytes)[i]=payload[i];
        return got;
    }
    void closePort() {
        if(fd>=0) { arg[0]=fd; IOS_Ioctl(device,Close,arg,4,nullptr,0); fd=-1; }
    }
};
// The network worker's stack: 1,320 bytes was its deepest in a bench set with input suggestions (e64b-r40-sg1,
// filled with 0xA5 first in test builds); 4 KB leaves three times that (8 KB until 2026-12-20).
alignas(32) unsigned char stack[4096];
#ifdef WII_LOCAL
}
// The bench: the worker's stack, filled with 0xA5 before the thread starts (how deep it went).
extern "C" { unsigned char* boWorkerStack; unsigned boWorkerStackSize; }
namespace {
#endif
alignas(32) OSThread thread;
Transport session;
bool active;
#ifndef WII_STAGING
// Only the IOS worker resolves the service. No network destination is
// accepted from a card profile. Publish LAN text before Searching.
static char* localAddress;
#ifdef WII_LOCAL
static bool resolvePlayer(Endpoint& server) {
    server={0x7f000001,43314};
    unsigned i=0;
    for(char c:"127.0.0.1:43323") localAddress[i++]=c;
    return true;
}
#else
alignas(32) char officialHost[32]="mm.brawlonline.net";
static bool resolvePlayer(Endpoint& server) {
    // No datagram is on its way yet: the worker's own buffer takes the answers.
    static_assert(sizeof payload>=0x460,"DNS answer");
    unsigned* const dns=(unsigned*)payload;
    step=1;
    if(!openDevice()) return false;
    step=2;
    if(!waitNet(device,&session.stop,1)) return false;
    step=3;
    answer=IOS_Ioctl(device,17,officialHost,sizeof("mm.brawlonline.net"),dns,0x460);
    unsigned local=IOS_Ioctl(device,16,nullptr,0,nullptr,0);
    if(!local || local>=0xe0000000u) return false;
    server={resolved(answer,dns),43113};
    if(!server.valid() || server.ip>>24==127) return false;
    char* p=localAddress;
    for(int shift=24;shift>=0;shift-=8) {
        unsigned n=(local>>shift)&255;
        if(n>=100) *p++='0'+n/100;
        if(n>=10) *p++='0'+n/10%10;
        *p++='0'+n%10;
        if(shift) *p++='.';
    }
    for(char c:":43323") *p++=c;
    return true;
}
#endif
#endif
#ifndef WII_STAGING
// Separate ephemeral socket. Never redirect a match packet to the log listener.
static void pumpLog(IosUdp& out) {
    unsigned ip;
    unsigned char packet[64];
    if(!takeLive(ip,packet)) return;
    if(out.fd<0 && !out.bindPort(0)) { out.closePort(); return; }
    out.write({ip,43282},packet,sizeof packet);
}
#endif
void* worker(void* logOnly) {
#ifndef WII_STAGING
    IosUdp log={-1};
    if(logOnly) {
        while(!__atomic_load_n(&session.stop,__ATOMIC_ACQUIRE)) {
            pumpLog(log);
            OSSleepTicks(3037500);
        }
        log.closePort();
        return nullptr;
    }
    if(localAddress && !resolvePlayer(session.server)) {
        session.set(Failed);
        return nullptr;
    }
#endif
    IosUdp io = {-1};
#ifdef WII_LOCAL
    unsigned loops=0, last=0;
#endif
    while (suggest::pump(), session.step(io)) {
#ifdef WII_LOCAL
        unsigned now; asm volatile("mftb %0":"=r"(now));
        ++loops;
        if(now-last>=60750000u) {
            OSReport("[BO-Udp] %u rx %u/%u tx %u/%u dropped %u errors %u\n",loops,session.rx.head,session.rx.tail,session.tx.head,session.tx.tail,session.dropped,session.sendErrors);
            last=now;
        }
#endif
#ifndef WII_STAGING
        if(!session.tx.front() && !__atomic_load_n(&session.earlyReady,__ATOMIC_ACQUIRE))
            pumpLog(log);
#endif
        OSSleepTicks(60750);
    }
#ifndef WII_STAGING
    log.closePort();
#endif
    return nullptr;
}
}

static Transport* startWorker(Endpoint server, unsigned short port) {
    if (active || !port) return nullptr;
    session.tx.head = session.tx.tail = session.rx.head = session.rx.tail = 0;
    session.dropped = session.sendErrors = session.stop = 0;
    session.earlyReady=session.hintReady=0;
    session.otherCount=0;
    for(auto& p : session.tx.data) p.source={0,0};
    session.port = port;
#ifdef WII_LOCAL
    for(unsigned i=0;i<sizeof stack;++i) stack[i]=0xA5;
    boWorkerStack=stack; boWorkerStackSize=sizeof stack;
#endif
    session.server = server;
    session.set(Opening);
    if (!OSCreateThread(&thread, worker, nullptr, stack + sizeof(stack), sizeof(stack), 18, 0)) {
        session.set(Failed);
        return nullptr;
    }
    active = true;
    OSResumeThread(&thread);
    return &session;
}

#ifndef WII_PLAYER
Transport* startUdp(Endpoint server, unsigned short port) {
    if(active || !server.valid()) return nullptr;
#ifndef WII_STAGING
    localAddress=nullptr;
#endif
    return startWorker(server,port);
}
#endif
#ifndef WII_STAGING
// At boot, before any thread of ours: the datagram buffer takes the answer.
void bootNet() {
#ifndef WII_LOCAL
    openDevice();
    started=startNet(device,(unsigned*)payload);
#endif
}
// "Check Wii internet. IISSLL0T AAAAAAAA": the IOS, the two starts, the step and its answer.
const char* netTrouble() {
    static char text[]="Check Wii internet. 00000000 00000000";
    unsigned v[2]={runningIos()<<24|started<<8|step,unsigned(answer)};
    for(unsigned i=0;i<16;++i) {
        const unsigned d=v[i/8]>>(28-i%8*4)&15;
        text[20+i+i/8]=char(d+(d<10?'0':'A'-10));
    }
    return text;
}
void startOfflineLog() {
    if(active) return;
    session.stop=0;
    if(!OSCreateThread(&thread,worker,&session,stack+sizeof(stack),sizeof(stack),24,0)) return;
    active=true;
    OSResumeThread(&thread);
}
Transport* startPlayerUdp(char* endpoint) {
    if(active || !endpoint) return nullptr;
    localAddress=endpoint;
    return startWorker({},43323);
}
#endif
bool stopUdp() {
    if (!active) return true;
    __atomic_store_n(&session.stop, 1u, __ATOMIC_RELEASE);
    if (!OSJoinThread(&thread, nullptr)) return false;
    active = false;
    return true;
}
}
