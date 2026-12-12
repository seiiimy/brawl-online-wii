#pragma once
#include "wii/ticket.h"
#include "wii/setup.h"
#include "wii/inputs.h"
#include "wii/delay.h"

namespace wii {
// Ordinary 1v1 only. Numbered games share one connection.
struct Pick {
    unsigned css,kind,costume,stage,asl,game;
    bool ready;
    unsigned char controls[60];
    bool valid(unsigned gameNumber=1) const;
};
enum RoomState { Waiting, Present, BothLocked, Left, Silent };
enum Control { Ignore, StateMessage, LeaveMessage };
Control parseRoom(const char*,unsigned,const Match&,Pick&,Offer* = nullptr,unsigned index=0);
struct Lobby {
    Transport* net;
    Match match;
    InputLink inputs;
    bool suggest(int frame,const unsigned char* pad) {
        return net && state==BothLocked && barrier.started && !barrier.mismatch &&
               inputs.send(*net,frame,pad);
    }
    Pick local,remote;
    Offer agreed;
    bool haveInit,peerSmallPieces;
    unsigned char init[32];
    Signals peerStatus;
#ifdef WII_STAGING
    StartData startData;
    bool haveStart;
    unsigned startPackets;
#endif
    Barrier barrier;
    unsigned seeds[3],sequence;
    unsigned index;
    bool nextGame(unsigned now);
    bool configure(unsigned seed,unsigned stage,unsigned asl);
    bool agrees(const Setup&) const;
    RoomState state;
    unsigned heard,sent,pingAt,rtt,pongs;
    InputDelay timing;
    bool seen,inputsActive;
    bool connectInputs(unsigned magic,unsigned now);
    struct Probe { unsigned when; bool pending; unsigned char bytes[9]; } probes[8];
    unsigned cursor;
    // Accept either 1200-byte or 548-byte control datagrams, including tail first.
    struct Assembly {
        unsigned id,count,mask,stride,tail;
        char text[16384],last[1193];
        unsigned add(const unsigned char*,unsigned);
    } parts;
    bool start(Transport& udp,unsigned now);
    bool select(const Pick& pick);
    RoomState step(unsigned now);
    void leave();
};
// Includes fragment storage. Keep this off Brawl's thread stack.
extern Lobby room;
}
