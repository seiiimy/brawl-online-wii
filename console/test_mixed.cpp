#include <cassert>
#include <initializer_list>
#include <cstdio>
#include <cstring>
#include "media.h"
#include "usb_apps.h"
using Byte=unsigned char;
static bool fail=false;
static bool writeExact(const char *path,const Byte *data,unsigned n) {
    if(fail) return false;
    FILE *f=fopen(path,"wb");
    if(!f) return false;
    bool ok=fwrite(data,1,n,f)==n;
    return fclose(f)==0 && ok;
}
#include "sources.h"
#include "navigation.h"

// Run in an empty disposable directory with an empty games/ folder.
int main() {
    for(unsigned mask=0;mask<(1u<<ui::PageCount);++mask) {
        ui::Navigation nav;
        for(int i=0;i<ui::PageCount;i++) nav.enabled[i]=mask&(1u<<i);
        nav.enabled[ui::More]=nav.enabled[ui::Exit]=true;
        nav.focus=nav.home();
        for(int dir:{-1,1}) {
            for(int i=0;i<10;i++) { nav.move(dir); assert(nav.selectable(nav.focus) && nav.focus<ui::Summary); }
            nav.openOptions();
            for(int i=0;i<10;i++) { nav.move(dir); assert(nav.selectable(nav.focus) && nav.focus>=ui::Summary); }
            nav.back();
            assert(nav.focus==ui::More && !nav.advanced);
            nav.back();
            assert(nav.focus==nav.home());
        }
    }
    puts("PASS: menu navigation, disabled Play, options and back");
    const char *path="games/game.iso";
    auto check=[](bool partial) {
        int budget=512;
        media::Scan info;
        media::scan(".",budget,info);
        assert(!info.copies && info.partial==partial && !info.limited);
    };
    auto put=[&](const char *path,unsigned char *data,unsigned n) {
        FILE *f=fopen(path,"wb");
        assert(f && fwrite(data,1,n,f)==n && !fclose(f));
    };
    unsigned char h[32]={};
    memcpy(h+28,"\xc2\x33\x9f\x3d",4);
    put(path,h,32);
    check(false);
    put("games/bad.iso",h,12);
    check(true);
    put("games/bad.iso",h,32);
    check(false);
    put("games/bad.wbfs",h,32);
    check(true);
    memset(h,0,32);
    put(path,h,32);
    assert(media::image(path,false)==media::Unknown);
    puts("PASS: GameCube excluded, malformed ISO, short read and bad WBFS still flagged");
    using namespace loadmethod;
    assert(bootchoice::next(Auto,true)==USB && bootchoice::next(USB,true)==Disc);
    assert(bootchoice::next(Auto,false)==Disc && bootchoice::next(Disc,true)==Auto);
    assert(bootchoice::save(USB) && bootchoice::current()==USB);
    fail=true;
    assert(!bootchoice::save(Disc) && bootchoice::current()==USB);
    fail=false;
    assert(bootchoice::save(Disc) && bootchoice::current()==Disc);
    assert(bootchoice::usbOrigin("usb1:/apps/brawl-wii-check/boot.dol"));
    assert(!bootchoice::usbOrigin("sd:/apps/brawl-wii-check/boot.dol"));
    put("games/boot.dol",h,32);
    usbapps::List list;
    list.scan(".");
    assert(list.opened && list.count==1 && strstr(list.show(-1),"games/boot.dol"));
    assert(media::layout("card:/wbfs/RSBE01/RSBE01.iso",false));
    assert(sources::current().image==sources::Disc);
    assert(sources::turn(sources::Auto,false,true)==sources::SD);
    assert(sources::turn(sources::SD,true,false)==sources::Disc);
    assert(sources::pick(sources::Auto,1,1)==sources::USB);
    assert(sources::pick(sources::Auto,0,1)==sources::SD);
    assert(sources::pick(sources::USB,0,1)==sources::USB);
    for(int i=0;i<4;i++) for(int j=0;j<3;j++) {
        assert(sources::save({sources::Device(i),sources::Device(j)}));
        assert(sources::current().image==i && sources::current().pack==j);
    }
    fail=true;
    assert(!sources::save({sources::USB,sources::USB}));
    assert(sources::current().image==sources::Disc && sources::current().pack==sources::SD);
    puts("PASS: USB Homebrew, source selection, saved choice and failed write");
}

