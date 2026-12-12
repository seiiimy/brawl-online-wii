#ifdef WII_STAGING
#include "wii/menu.h"
#include "wii/link.h"
#include "wii/play.h"
#include "wii/stage_session.h"
#include <OS/OSError.h>
#include <gf/gf_file_io_handle.h>
#include <memory.h>

namespace wii {
namespace {
// Explicit emulator fixture. Never contacts a public server. No profile
// files, credentials or server addresses are baked into the build.
struct Fixture {
    unsigned version;
    unsigned seat;
    char uid[64],key[256];
};
Fixture cfg;
Transport* udp;
bool initialized,attached,requested;
unsigned startTime;
Identity id;
// Exercise real UDP and input correction with an independent test state.
// This does not use or modify fighter simulation or Brawl saves.
Play probe;
unsigned value,expected,saves[7],frame,hints;
bool save(void*,int slot,int) { saves[slot]=value; return true; }
bool load(void*,int slot,int) { value=saves[slot]; return true; }
bool step(void*,int,const unsigned char* a,const unsigned char* b,bool) {
    value=value*1664525+a[0]+b[0]+b[63]; return true;
}
void hint(int f,unsigned seq,const unsigned char* p) {
    if(probe.link && f>=0 && f<600 && p[63]==1-cfg.seat &&
       probe.sim.remote.suggest(f,seq,p)) ++hints;
}
void exercise(unsigned now) {
    if(room.state==Present && !room.local.ready) {
        static PPOM::Local local;
        static unsigned seen;
        auto& p=local.lockIn;
        p.seq=1; p.ready=1; p.game=1; p.charKind=p.cssChar=cfg.seat?7:3;
        p.stagePick=65; p.asl=4; local.lockAslHigh=1; p.costume=2;
        local.lockPad=cfg.seat?4:0;
        room.inputs.hint=hint;
        selectFromGame(room,local,seen);
    }
    if(room.state!=BothLocked) return;
    bool host=room.match.host;
    if(!room.agreed.configured) {
        if(host) room.configure(0xfedcba98u,65,0x104);
        return;
    }
    // Isolated PPOM block. Never start a game from an injected selection.
    static PPOM::Session shadow;
    if(!shadow.seq) {
        shadow.state=PPOM::SS_LOBBY;
        shadow.mode=!(cfg.version&1)?PPOM::MODE_UNRANKED:PPOM::MODE_DIRECT;
        shadow.numPlayers=2; shadow.game=1;
        shadow.players[0].present=shadow.players[1].present=1;
        if(!stageSession(room,shadow)) return;
    }
    if(shadow.stageKind!=65 || shadow.special.aslHigh!=1 ||
       shadow.players[room.match.remotePort-1].pv.controller!=1-cfg.seat) return;
    if(!room.inputsActive && !room.connectInputs(cfg.seat?55:99,now)) return;
    Barrier& b=room.barrier;
    if(!b.local.atS) b.enter(0xabcdef12,0x33445566,host);
    if(!host && room.peerStatus.atS) b.local.applied=true;
    if(b.countdown) b.local.atStart=true;
    Link& link=link1v1;
    if(!b.observe(room.peerStatus,host,now,10,link.ready()) || frame>=600) return;
    if(!probe.link && !probe.start(link,{nullptr,save,load,step})) return;
    if(!probe.reconcile()) return;
    unsigned next=probe.sim.next;
    if(next<600 && link.submitted==next) {
        Link::Pad p={};
        p.data[0]=next; p.data[63]=cfg.seat;
        if(!link.submit(next,p)) return;
        // A synthetic advance sample, deliberately stale every 13th frame.
        if(next+1<600) {
            p.data[0]=next+(next%13!=0);
            room.suggest(next+1,p.data);
        }
    }
    if(next<600) probe.advance();
    // Compare the state before the first outstanding speculative frame.
    while(frame<link.next) {
        expected=expected*1664525+2*(frame&255)+1-cfg.seat;
        ++frame;
    }
    unsigned confirmed=frame==unsigned(probe.sim.next)?value:saves[frame%7];
    if(confirmed!=expected || probe.sim.fault) {
        OSReport("[BO-Wii] mismatch frame=%u\n",frame); frame=601; return;
    }
    if(frame==600)
        OSReport("[BO-Wii] verified=%u corrections=%u hints=%u depth=%u stalls=%u\n",
                 frame,probe.sim.corrections,hints,probe.sim.maxDepth,probe.sim.stalls);
}
bool loadFixture() {
    gfFileIOHandle h;
    h.read("plugins/bo-test.bin",Heaps::MenuInstance,0);
    void* p=h.getBuffer();
    bool ok=p && h.getSize()==sizeof(cfg);
    if(ok) memcpy(&cfg,p,sizeof(cfg));
    if(p) free(p);
    h.release();
    return ok && (cfg.version>=1 && cfg.version<=4) && cfg.seat<2 && cfg.uid[0] && cfg.key[0] &&
           !cfg.uid[63] && !cfg.key[255];
}
}
void stagingTick(unsigned ms) {
    if(!initialized) {
        initialized=true;
        if(!loadFixture()) { OSReport("[BO-Wii] missing loopback fixture\n"); return; }
        udp=startUdp({0x7f000001,43314},43321+cfg.seat);
        OSReport("[BO-Wii] startup seat=%u udp=%d\n",cfg.seat,udp!=nullptr);
    }
    if(!udp) return;
    if(udp->state()==Failed) { OSReport("[BO-Wii] bind failed\n"); udp=nullptr; return; }
    if(!attached && udp->state()==Searching) {
        id={cfg.uid,cfg.key,cfg.seat?"BLUE#1":"RED#1",cfg.seat?"Blue":"Red",
            "0.1.0","dev","Project+:00000000000000000000000000000000"};
        const char* relay=cfg.seat?"127.0.0.1:43332":"127.0.0.1:43331";
        attached=menu.attach(*udp,id,cfg.version>2?relay:cfg.seat?"127.0.0.1:43322":"127.0.0.1:43321");
        startTime=ms;
        OSReport("[BO-Wii] attached=%d\n",attached);
    }
    if(!attached) return;
    if(!requested && ms-startTime>8000 && menu.ticket==Off) {
        PPOM::FindOpponent q={};
        q.mode=!(cfg.version&1)?PPOM::MODE_UNRANKED:PPOM::MODE_DIRECT;
        const char* code=cfg.seat?"RED#1":"BLUE#1";
        for(int i=0;code[i];++i) q.code[i]=code[i];
        PPOM::post(PPOM::CMD_FIND_OPPONENT,&q,sizeof(q));
        requested=true;
    }
    if(menu.inRoom) exercise(ms);
    static unsigned previous;
    unsigned current=unsigned(menu.ticket)*16+(menu.inRoom?unsigned(room.state)+1:0);
    if(current!=previous) {
        previous=current;
        OSReport("[BO-Wii] ticket=%u room=%d\n",unsigned(menu.ticket),menu.inRoom?int(room.state):-1);
    }
}
}
#endif
