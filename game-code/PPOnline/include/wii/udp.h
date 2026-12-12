#pragma once

namespace wii {
// IPv4 in host order (0x7f000001 for loopback). Gekko is big-endian.
struct Endpoint {
    unsigned ip;
    unsigned short port;
    bool valid() const { return ip && ip < 0xe0000000u && port; }
    bool same(Endpoint b) const { return ip == b.ip && port == b.port; }
};

enum { MaxUdp = 1472, Slots = 4 };
struct Packet {
    Endpoint source;
    unsigned size;
    unsigned char bytes[MaxUdp + 1]; // one spare byte detects truncated input
};

// Single producer / single consumer. Only the owner of a slot touches its data.
struct Ring {
    unsigned head, tail;
    Packet data[Slots];
    Packet* reserve() {
        return head - __atomic_load_n(&tail, __ATOMIC_ACQUIRE) == Slots ?
            nullptr : &data[head % Slots];
    }
    void publish() { __atomic_store_n(&head, head + 1, __ATOMIC_RELEASE); }
    Packet* front() {
        return tail == __atomic_load_n(&head, __ATOMIC_ACQUIRE) ?
            nullptr : &data[tail % Slots];
    }
    void pop() { __atomic_store_n(&tail, tail + 1, __ATOMIC_RELEASE); }
};

enum Phase { Idle, Opening, Searching, Switching, Playing, Failed, Closing, Closed };
struct Transport {
    Ring tx, rx;
    Endpoint server, peer;
    unsigned short port;
    unsigned phase, stop;
    unsigned dropped, sendErrors; // worker-owned counters, read after join
    Phase state() const { return (Phase)__atomic_load_n(&phase, __ATOMIC_ACQUIRE); }
    void set(Phase p) { __atomic_store_n(&phase, (unsigned)p, __ATOMIC_RELEASE); }
    // Below: one caller on the game side. Never calls IOS.
    bool send(const void* bytes, unsigned size);
    bool handoff(Endpoint opponent);
    const Packet* receive(); // valid until release or handoff
    void release() { rx.pop(); }
    // Network worker only. Backend provides bindPort, write, read and closePort.
    template<class Backend> bool step(Backend& io) {
        if (__atomic_load_n(&stop, __ATOMIC_ACQUIRE)) {
            set(Closing);
            io.closePort();
            set(Closed);
            return false;
        }
        Phase p = state();
        if (p == Opening) {
            if (!io.bindPort(port)) { io.closePort(); set(Failed); return false; }
            set(Searching);
            return true;
        }
        if (p == Switching) {
            // Finish any reliable acknowledgements before changing destination.
            if (!tx.front()) { set(Playing); return true; }
        } else if (p != Searching && p != Playing) return false;
        Endpoint remote = p == Playing ? peer : server;
        if (Packet* out = tx.front()) {
            int n = io.write(remote, out->bytes, out->size);
            if (n < 0 || (unsigned)n != out->size) ++sendErrors;
            tx.pop();
        }
        Packet* in = rx.reserve();
        if (!in || p == Switching) return true;
        int n = io.read(in->source, in->bytes, MaxUdp + 1);
        if (n > 0 && n <= MaxUdp && remote.same(in->source)) {
            in->size = (unsigned)n;
            rx.publish();
        } else if (n != 0) ++dropped;
        return true;
    }
};
// Start only after Brawl networking is available. Join outside the frame loop.
Transport* startUdp(Endpoint server, unsigned short localPort);
bool stopUdp();
}
