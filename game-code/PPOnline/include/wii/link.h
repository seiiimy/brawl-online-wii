#pragma once
#include "wii/udp.h"
namespace wii {
// The game thread owns the link. The pad thread can publish queuedEarly()
// while input is active. Each committed frame requires both confirmed pads.
struct Link {
    using Byte=unsigned char;
    struct Pad { Byte data[64]; };
    // Match Sarahkittyy's PeerData::SanitizePad on big-endian guest bytes.
    static void sanitize(Pad& pad) {
        Byte* p=pad.data;
        if(p[60] || p[61] || p[62] || p[63]>3) p[60]=p[61]=p[62]=p[63]=0;
        if(p[56]<253) p[56]=0;
        for(unsigned i=24;i<=44;i+=4) {
            unsigned magnitude=(unsigned(p[i]&127)<<24)|(unsigned(p[i+1])<<16)|
                               (unsigned(p[i+2])<<8)|p[i+3];
            if(magnitude>0x49742400u) p[i]=p[i+1]=p[i+2]=p[i+3]=0;
        }
    }
    enum { Window=64 };
    struct Cell { Pad pad; unsigned tag; };
    Cell own[Window],other[Window];
    unsigned magic,peer,syncs,lastSync,lastInput,next,submitted,acked,received;
    // Single pad-thread producer, game-thread consumer. Exclusive bound
    // on the early frames actually queued for the current handshake.
    unsigned earlyLimit,earlyAcks;
    void queuedEarly(unsigned frame) {
        if(frame<0x40000000u)
            __atomic_store_n(&earlyLimit,frame+1,__ATOMIC_RELEASE);
    }
    bool sendSync,ackPending,stopped,conflict;
    Byte scratch[1024];
    bool begin(unsigned sessionMagic,unsigned now);
    bool ready() const { return magic && syncs==4 && !stopped && !conflict; }
    bool submit(unsigned frame,const Pad& pad);
    bool consume(unsigned frame,Pad& local,Pad& remote);
    bool accept(const Byte* wire,unsigned n,Transport& net);
    void pump(Transport& net,unsigned now);
};
extern Link link1v1;
}
