#pragma once
// The Brawl Online channel on the Wii Menu, carried inside this signed program (channel/channel.wad, built by
// channel/wad). Added on the first start with hardware access, replaced when the program carries a newer one.
// channel.ver remembers the version added, so a channel the player deleted stays deleted.
#include <ogc/es.h>
#include <malloc.h>
#include "ios_access.h"
asm(".pushsection .rodata\n.balign 64\nboChannel:\n.incbin \"../channel/channel.wad\"\nboChannelEnd:\n.popsection");
extern "C" const Byte boChannel[],boChannelEnd[];
namespace wiichannel {
static constexpr u64 Title=0x00010001424F5749ULL;   // 00010001-BOWI
struct Layout { const Byte *cert,*ticket,*title,*data,*end; unsigned certSize,ticketSize,titleSize; };
static unsigned align64(unsigned n) { return (n+63)&~63u; }
static unsigned half(const Byte *p) { return p[0]<<8|p[1]; }
static bool layout(const Byte *wad,unsigned size,Layout& l) {
    if(size<64 || wire::load(wad)!=32) return false;
    l.certSize=wire::load(wad+8); l.ticketSize=wire::load(wad+16); l.titleSize=wire::load(wad+20);
    if((l.certSize|l.ticketSize|l.titleSize)>0x10000 || l.ticketSize<0x2a4 || l.titleSize<0x1e4) return false;
    unsigned at=64;
    l.cert=wad+at; at+=align64(l.certSize)+align64(wire::load(wad+12));
    l.ticket=wad+at; at+=align64(l.ticketSize);
    l.title=wad+at; at+=align64(l.titleSize);
    l.data=wad+at; l.end=wad+size;
    if(at>size || l.titleSize!=0x1e4+36*half(l.title+0x1de)) return false;
    for(unsigned i=0;i<half(l.title+0x1de);++i) {
        const unsigned n=wire::load(l.title+0x1e4+36*i+12);
        if(n>size) return false;
        at+=align64(n);
    }
    return at<=size;
}
static int installed() {
    u32 size=0;
    if(ES_GetStoredTMDSize(Title,&size)<0 || size<0x1e4 || size>0x4000) return -1;
    Byte *title=(Byte*)memalign(32,align64(size));
    if(!title) return -1;
    const int version=ES_GetStoredTMD(Title,(signed_blob*)title,size)>=0?int(half(title+0x1dc)):-1;
    free(title);
    return version;
}
static Byte *copy(const Byte *from,unsigned size) {
    Byte *to=(Byte*)memalign(32,align64(size));
    if(to) memcpy(to,from,size);
    return to;
}
static const char *step="";
static int contents(const Layout& l,Byte *chunk) {
    const Byte *at=l.data;
    for(unsigned i=0;i<half(l.title+0x1de);++i) {
        const Byte *record=l.title+0x1e4+36*i;
        const unsigned size=(wire::load(record+12)+15)&~15u;
        step="content";
        const int fd=ES_AddContentStart(Title,wire::load(record));
        if(fd<0) return fd;
        for(unsigned done=0;done<size;done+=0x8000) {
            const unsigned n=size-done<0x8000?size-done:0x8000;
            memcpy(chunk,at+done,n);
            const int rc=ES_AddContentData(fd,chunk,n);
            if(rc<0) return rc;
        }
        step="content check";
        const int rc=ES_AddContentFinish(fd);
        if(rc<0) return rc;
        at+=align64(size);
    }
    return 0;
}
static int add(const Layout& l) {
    Byte *cert=copy(l.cert,l.certSize),*ticket=copy(l.ticket,l.ticketSize),*title=copy(l.title,l.titleSize);
    Byte *chunk=(Byte*)memalign(32,0x8000);
    int rc=-1;
    step="memory";
    if(cert && ticket && title && chunk) {
        step="ticket";
        rc=ES_AddTicket((signed_blob*)ticket,l.ticketSize,(signed_blob*)cert,l.certSize,nullptr,0);
        if(rc>=0) {
            step="title";
            rc=ES_AddTitleStart((signed_blob*)title,l.titleSize,(signed_blob*)cert,l.certSize,nullptr,0);
            if(rc>=0) {
                rc=contents(l,chunk);
                if(rc>=0) { step="finish"; rc=ES_AddTitleFinish(); }
                if(rc<0) ES_AddTitleCancel();   // the Wii keeps what it had
            }
        }
    }
    free(cert); free(ticket); free(title); free(chunk);
    return rc;
}
// Called from the app's folder. Never stops the launcher: any refusal leaves the Wii Menu as it was.
static void ensure() {
    Layout l;
    if(!layout(boChannel,boChannelEnd-boChannel,l)) return;
    const int want=half(l.title+0x1dc),have=installed();
    Byte marker[4];
    if(have>=want || (readExact("channel.ver",marker,4) && int(wire::load(marker))>=want)) return;
    // The Wii Menu returns to itself instead of starting a channel whose IOS (58, from 4.3 on) is missing.
    u32 views=0;
    if(ES_GetNumTicketViews(0x0000000100000000ULL|wire::load(l.title+0x188),&views)<0 || !views) return;
    if(!iosAccess()) return;   // right after an update: the next start has hardware access
    ui::draw("Adding Brawl Online to the Wii Menu...");
    const int patched=iosAllowHomebrewTitles();
    const int rc=add(l),now=installed();
    const bool ok=rc>=0 && now==want;
    if(ok) { wire::store(marker,want); writeExact("channel.ver",marker,4); }
    if(FILE *f=fopen("channel.txt","w")) {
        fprintf(f,"app=%u channel=%d before=%d now=%d step=%s rc=%d ios=%d patched=%d\n",
            Build,want,have,now,ok?"done":step,rc,int(IOS_GetVersion()),patched);
        fclose(f);
    }
    SYS_Report("BO channel: want %d before %d now %d step %s rc %d\n",want,have,now,ok?"done":step,rc);
    ui::draw(ok?"Brawl Online is on the Wii Menu.":"Wii Menu channel not added. Start still works.");
    usleep(1500000);
}
}
