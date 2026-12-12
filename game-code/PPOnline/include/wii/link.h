#pragma once
#include "wii/udp.h"
namespace wii {
// Game thread only. A committed frame needs one confirmed pad from each side.
struct Link {
    using Byte=unsigned char;
    struct Pad { Byte data[64]; };
    enum { Window=64 };
    struct Cell { Pad pad; unsigned tag; };
    Cell own[Window],other[Window];
    unsigned magic,peer,syncs,lastSync,lastInput,next,submitted,acked,received;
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
