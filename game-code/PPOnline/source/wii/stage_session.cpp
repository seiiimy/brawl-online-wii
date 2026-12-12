#include "wii/stage_session.h"
namespace wii {
bool stageSession(const Lobby& lobby, PPOM::Session& session) {
    static_assert(sizeof(PPOM::PortValues)==60,"Port layout changed");
    static_assert(sizeof(PPOM::Session)==0x640,"Session layout changed");
    if(lobby.state!=BothLocked || !lobby.agreed.configured || !lobby.agreed.seeded ||
       lobby.barrier.mismatch || !lobby.agrees(lobby.agreed.setup) ||
       session.state!=PPOM::SS_LOBBY || session.game!=1 || session.numPlayers!=2 ||
       (session.mode!=PPOM::MODE_DIRECT && session.mode!=PPOM::MODE_UNRANKED) ||
       session.teams || session.restore || session.setupError ||
       !session.players[0].present || !session.players[1].present ||
       session.players[2].present || session.players[3].present) return false;
    const Setup& s=lobby.agreed.setup;
    session.stageKind=s.stage;
    session.asl=s.asl&255;
    session.special.aslHigh=s.asl>>8;
    for(unsigned i=0;i<2;++i) {
        PPOM::SessionPlayer& player=session.players[i];
        const Fighter& f=s.player[i];
        player.charKind=f.kind;
        player.costume=f.costume;
        player.team=255;
        unsigned char* bytes=(unsigned char*)&player.pv;
        for(unsigned j=0;j<60;++j) bytes[j]=f.controls[j];
    }
    session.state=PPOM::SS_MATCH_READY;
    ++session.seq;
    return true;
}
}
