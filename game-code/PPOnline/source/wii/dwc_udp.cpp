#include "wii/udp.h"
#include <revolution/types.h>
#include <DWC/nonport.h>
// DWC ABI from BrawlHeaders nt/d_net_connect.h. Avoid the nested SO.h C linkage.
enum { AF_INET = 2, SOCK_DGRAM = 2, INADDR_ANY = 0, MSG_DONTWAIT = 0x40 };
struct sockaddr_in { short sin_family; unsigned short sin_port; struct { u32 s_addr; } sin_addr; };
#include <OS/OSThread.h>

namespace wii {
namespace {
static_assert(sizeof(sockaddr_in) == 8, "Brawl DWC address ABI");
struct Dwc {
    int fd;
    bool bindPort(unsigned short port) {
        fd = socket(AF_INET, SOCK_DGRAM, 0);
        sockaddr_in local = {AF_INET, port, {INADDR_ANY}};
        return fd >= 0 && bind(fd, (sockaddr*)&local, sizeof(local)) == 0;
    }
    int write(Endpoint to, const void* bytes, unsigned n) {
        sockaddr_in dst = {AF_INET, to.port, {to.ip}};
        return (int)sendto(fd, bytes, n, 0, (sockaddr*)&dst, sizeof(dst));
    }
    int read(Endpoint& from, void* bytes, unsigned n) {
        if (!CanReceiveOnSocket(fd)) return 0;
        sockaddr_in src = {};
        u32 len = sizeof(src);
        int got = (int)recvfrom(fd, bytes, n, MSG_DONTWAIT, (sockaddr*)&src, &len);
        if (got <= 0 || len != sizeof(src) || src.sin_family != AF_INET) return -1;
        from.ip = src.sin_addr.s_addr;
        from.port = src.sin_port;
        return got;
    }
    void closePort() { if (fd >= 0) closesocket(fd); fd = -1; }
};
alignas(32) unsigned char stack[8192];
alignas(32) OSThread thread;
Transport session;
bool active;
void* worker(void*) {
    Dwc io = {-1};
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
