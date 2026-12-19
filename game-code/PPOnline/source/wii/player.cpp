#ifndef WII_STAGING
#include "wii/player.h"
#include "wii/menu.h"
#include "online.h"
#include <gf/gf_file_io_handle.h>
#include <gf/gf_heap_manager.h>
#include <gf/gf_memory_pool.h>
#include <memory.h>
namespace wii {
extern unsigned liveAuth;
namespace {
PlayerProfile profile;
Identity player;
Transport* socket;
bool tried,verified,loggingIn,denied;
unsigned retryAt;
char lan[22];
bool readProfile() {
    gfFileIOHandle file;
    file.read("plugins/bo-player.bin",Heaps::MenuInstance,0);
    void* p=file.getBuffer();
    bool ok=p && file.getSize()==sizeof(profile);
    if(ok) {
        memcpy(&profile,p,sizeof(profile));
        ((PlayerProfile*)p)->clear();
        ok=profile.valid();
    }
    if(p) free(p);
    file.release();
    if(!ok) profile.clear();
    return ok;
}
}
Transport* startPlayerUdp(char* endpoint);
void playerTick(unsigned ms) {
    if(!tried && Online::inScene("muMenuMain")) {
        tried=true;
        if(!readProfile()) {
            liveAuth=1;
            menu.loginNotice="Companion > Account > Link Wii. Then restart.";
            return;
        }
        player={profile.uid,profile.key,profile.code,profile.name,"0.2.59","0.1.0-wii",profile.game};
    }
    if(!player.uid || denied) return;
    if(socket && socket->state()==Failed && !menu.inRoom) {
        if(loggingIn) cancelTicket();
        loggingIn=false;
        menu.detach();
        if(!stopUdp()) return;
        socket=nullptr;
        verified=false;
        retryAt=ms+30000;
        menu.loginNotice="Check Wii internet. Retrying in 30 seconds.";
    }
    if(!socket) {
        if(retryAt && int(ms-retryAt)<0) return;
        menu.loginNotice="Connecting to Brawl Online...";
        socket=startPlayerUdp(lan);
        retryAt=socket ? 0 : ms+30000;
    }
    // Cleanup is requested by the game when a player backs out. Rebind
    // only after leaving the battle so its disconnect UI gets the error.
    if(socket && menu.needsClose && !menu.inRoom &&
       PPOM::g_block.local.screen!=PPOM::SCREEN_MATCH) {
        menu.detach();
        if(!stopUdp()) { menu.needsClose=true; return; }
        socket=nullptr;
        verified=false;
        retryAt=0;
        return;
    }
    if(!socket || socket->state()!=Searching || menu.net || menu.opening || menu.needsClose) return;
    // Never claim that an SD profile or an open socket is a login.
    // Authenticate with the same Hello as the desktop before enabling
    // the game's UI. Each actual ticket is validated again by mm.
    if(!verified) {
        if(retryAt && int(ms-retryAt)<0) return;
        menu.loginNotice="Signing in to Brawl Online...";
        TicketState result=loggingIn ? pollTicket(ms)
            : beginTicket(*socket,ms,player,Hello,lan,nullptr,0);
        liveAuth=unsigned(result);
        loggingIn=result==Connecting || result==AwaitingLogin;
        if(loggingIn) return;
        verified=result==Authenticated;
        if(!verified) {
            denied=result==Rejected || result==InvalidReply;
            menu.loginNotice=denied ? "Check updates and your account in Companion."
                                    : "Connection lost. Retrying in 30 seconds.";
            retryAt=ms+30000;
            return;
        }
    }
    if(menu.connect(*socket,player,lan,ms)) menu.loginNotice=nullptr;
}
}
#endif
