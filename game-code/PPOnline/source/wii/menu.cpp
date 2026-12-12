#include "wii/menu.h"
namespace wii {
Menu menu;
namespace {
void text(unsigned short* dst,const char* src,unsigned max) {
    unsigned i=0;
    for(;src && src[i] && i+1<max;++i) dst[i]=unsigned(src[i])<128?src[i]:'?';
    dst[i]=0;
}
}
bool Menu::attach(Transport& t,const Identity& id,const char* endpoint) {
    if(net || t.state()!=Searching || !id.uid || !*id.uid || !id.playKey || !*id.playKey ||
       !id.connectCode || !id.displayName || !endpoint || !*endpoint) return false;
    net=&t; account=&id; lan=endpoint;
    ticket=Off; inRoom=needsClose=false;
    return true;
}
void Menu::detach() {
    if(net) {
        if(inRoom && room.state!=Left && room.state!=Silent) room.leave();
        cancelTicket();
    }
    inRoom=false; needsClose=false;
    ticket=Off; net=nullptr; account=nullptr; lan=nullptr;
}
void Menu::tick(PPOM::Mailbox& mb,unsigned ms) {
    if(net && !needsClose && ticket!=Off) {
        if(!inRoom) {
            ticket=pollTicket(ms);
            if(ticket==Matched) ticket=beginPeer(ms);
            if(ticket==RawReady) {
                inRoom=room.start(*net,ms);
                if(!inRoom) needsClose=true;
            } else if(ticket>=Cancelled && ticket<=IoError) needsClose=true;
        }
        if(inRoom) {
            RoomState s=room.step(ms);
            if(s==Silent || s==Left) needsClose=true;
        }
    }
    if(mb.reqRead==mb.reqWrite || mb.respCount!=mb.respSeen) return;
    const PPOM::Request& req=mb.req[mb.reqRead%PPOM::REQ_SLOTS];
    if(req.seq!=mb.reqRead+1) { mb.reqRead=mb.reqWrite; needsClose=true; return; }
    ++mb.reqRead;
    if(req.cmd==PPOM::CMD_CLEANUP_CONNECTION) {
        if(net && ticket!=Off) {
            if(inRoom && room.state!=Left && room.state!=Silent) room.leave();
            cancelTicket(); needsClose=true; inRoom=false;
        }
        return;
    }
    PPOM::Response& r=mb.resp;
    r.seq=req.seq; r.cmd=req.cmd; r.status=0;
    for(auto& b:r.payload) b=0;
    if(req.cmd==PPOM::CMD_GET_ONLINE_STATUS) {
        auto& status=*(PPOM::OnlineStatus*)r.payload;
        if(account) {
            status.state=1;
            text(status.name,account->displayName,PPOM::NAME_LEN);
            text(status.code,account->connectCode,PPOM::CODE_LEN);
        }
    } else if(req.cmd==PPOM::CMD_SEARCH_GAMES) {
        auto& games=*(PPOM::SearchGamesInfo*)r.payload;
        games.only=games.count=1;
    } else if(req.cmd==PPOM::CMD_FIND_OPPONENT || req.cmd==PPOM::CMD_GET_MATCH_STATE) {
        r.cmd=PPOM::CMD_GET_MATCH_STATE;
        auto& status=*(PPOM::MatchState*)r.payload;
        const char* error=nullptr;
        if(req.cmd==PPOM::CMD_FIND_OPPONENT) {
            const auto& q=*(const PPOM::FindOpponent*)req.payload;
            unsigned char encoded[32];
            unsigned count=0;
            if(q.mode!=PPOM::MODE_DIRECT && q.mode!=PPOM::MODE_UNRANKED)
                error="Only Direct and Unranked are supported.";
            else if(!account || !net) error="Wii sign-in required.";
            else if(ticket!=Off || needsClose) error="Close the previous session first.";
            else {
                if(q.mode==PPOM::MODE_DIRECT) {
                    char code[PPOM::CODE_LEN+1]={};
                    for(int i=0;i<PPOM::CODE_LEN && q.code[i];++i)
                        code[i]=q.code[i]<128?char(q.code[i]):'?';
                    count=lookupBytes(code,encoded,sizeof(encoded));
                    if(!count || code[PPOM::CODE_LEN-1]) error="Invalid connect code.";
                }
                if(!error) {
                    ticket=beginTicket(*net,ms,*account,q.mode==PPOM::MODE_DIRECT?Direct:Unranked,
                                       lan,encoded,count);
                    if(ticket!=Connecting) needsClose=true;
                }
            }
        }
        if(!error && needsClose) error="Connection ended.";
        if(error) {
            status.mmState=PPOM::MM_ERROR;
            text(status.errorText,error,PPOM::ERROR_LEN);
        } else if(inRoom && (room.state==Present || room.state==BothLocked)) {
            status.mmState=PPOM::MM_CONNECTION_SUCCESS;
            status.role=room.match.host?1:2;
            status.sessionPhase=3;
        } else if(ticket>=Matched) status.mmState=PPOM::MM_OPPONENT_CONNECTING;
        else if(ticket!=Off) status.mmState=PPOM::MM_MATCHMAKING;
    } else r.status=1;
    ++mb.respCount;
}
}
