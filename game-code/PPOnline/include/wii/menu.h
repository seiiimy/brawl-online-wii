#pragma once
#include "wii/lobby.h"
#include "ppom.h"
namespace wii {
// Attach only after network startup and account validation. Configuration
// is borrowed until detach. The owner must then close and rebind UDP.
struct Menu {
    Transport* net;
    const Identity* account;
    const char* lan;
    TicketState ticket;
    bool inRoom,needsClose;
    unsigned now,lockSeen;
    bool attach(Transport&,const Identity&,const char*);
    void detach();
    void tick(PPOM::Mailbox&,unsigned ms,PPOM::Local* local=nullptr);
};
extern Menu menu;
}
