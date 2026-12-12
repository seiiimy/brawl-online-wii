#include "wii/udp.h"
#include <revolution/types.h>
#include <OS/OSThread.h>
#include <OS/OSError.h>
#include <IPC/ipcclt.h>
namespace wii {
namespace {
// Brawl's DWC wrappers are inactive on the offline P+ boot path. Open
// the IOS UDP device on our sole network thread. IPC buffers own their
// cache lines and never alias the game-side rings.
enum { Bind=2,Close=3,Recv=12,Send=13,Socket=15,Nonblocking=4 };
alignas(32) char path[32]="/dev/net/ip/top";
alignas(32) IPCIOVector vec[4];
alignas(32) unsigned arg[8];
alignas(32) unsigned addr[8];
alignas(32) unsigned char payload[1504];
struct IosUdp {
    int device,fd;
    bool bindPort(unsigned short port) {
        device=IOS_Open(path,IPC_OPEN_NONE);
        if(device<0) { OSReport("[BO-Wii] net open %d\n",device); return false; }
        arg[0]=2; arg[1]=2; arg[2]=0;
        fd=IOS_Ioctl(device,Socket,arg,12,nullptr,0);
        if(fd<0) { OSReport("[BO-Wii] socket %d\n",fd); return false; }
        arg[0]=fd; arg[1]=1; arg[2]=0x08020000|port; arg[3]=0;
        int rc=IOS_Ioctl(device,Bind,arg,16,nullptr,0);
        OSReport("[BO-Wii] UDP bind result=%d port=%u\n",rc,unsigned(port));
        return rc==0;
    }
    int write(Endpoint to,const void* bytes,unsigned n) {
        if(n>MaxUdp) return -1;
        for(unsigned i=0;i<n;++i) payload[i]=((const unsigned char*)bytes)[i];
        arg[0]=fd; arg[1]=Nonblocking; arg[2]=1;
        arg[3]=0x08020000|to.port; arg[4]=to.ip;
        vec[0]={payload,n}; vec[1]={arg,20};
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
        if(device>=0) { IOS_Close(device); device=-1; }
    }
};
alignas(32) unsigned char stack[8192];
alignas(32) OSThread thread;
Transport session;
bool active;
void* worker(void*) {
    IosUdp io = {-1,-1};
    while (session.step(io)) OSSleepTicks(60750); // ~1 ms on Wii
    return nullptr;
}
}

Transport* startUdp(Endpoint server, unsigned short port) {
    if (active || !server.valid() || !port) return nullptr;
    session.tx.head = session.tx.tail = session.rx.head = session.rx.tail = 0;
    session.dropped = session.sendErrors = session.stop = 0;
    session.port = port;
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

bool stopUdp() {
    if (!active) return true;
    __atomic_store_n(&session.stop, 1u, __ATOMIC_RELEASE);
    if (!OSJoinThread(&thread, nullptr)) return false;
    active = false;
    return true;
}
}
