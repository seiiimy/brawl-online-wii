#include <gccore.h>
#include <wiiuse/wpad.h>
#include <fat.h>
#include <network.h>
#include <ogc/lwp_watchdog.h>
#include <stdio.h>
#include <unistd.h>
#include <malloc.h>
#include "bench.h"
#include "wire.h"

using wire::Byte;
#ifndef CHECK_BUILD
#define CHECK_BUILD 4
#endif
static constexpr unsigned Build=CHECK_BUILD;
static const char* root="sd:/apps/brawl-wii-check";
alignas(32) static Byte reply[wire::Max+52];
static bool readExact(const char* path,Byte* out,unsigned n) {
    FILE* f=fopen(path,"rb");
    if(!f) return false;
    bool ok=fread(out,1,n,f)==n && fgetc(f)==EOF && !ferror(f);
    fclose(f);
    return ok;
}
static bool writeExact(const char* path,const Byte* data,unsigned n) {
    FILE* f=fopen(path,"wb");
    if(!f) return false;
    bool ok=fwrite(data,1,n,f)==n;
    return fclose(f)==0 && ok;
}
static bool apply(unsigned n,const Byte* key) {
    if(!wire::signedBuild(reply,n,Build) || !writeExact("next.tmp",reply,52+n)) return false;
    memset(reply,0,n+52);
    if(!readExact("next.tmp",reply,n+52) || !wire::valid(key,reply,n+20) || !wire::signedBuild(reply,n,Build)) return false;
    if(!writeExact("next.dol",reply+84,n-64)) return false;
    if(!readExact("next.dol",reply+84,n-64) || !wire::valid(key,reply,n+20) || !wire::signedBuild(reply,n,Build)) return false;
    remove("next.tmp");
    if(access("boot.dol",F_OK)!=0) return false;
    remove("previous.dol");
    if(rename("boot.dol","previous.dol")) return false;
    if(rename("next.dol","boot.dol")) {
        rename("previous.dol","boot.dol");
        return false;
    }
    // libfat can cache the final directory rename. Sync a small
    // marker and check the installed bytes before reporting success.
    if(!writeExact("installed.bin",reply+4,4) ||
       !readExact("boot.dol",reply+84,n-64) || !wire::valid(key,reply,n+20) || !wire::signedBuild(reply,n,Build)) {
        if(rename("boot.dol","failed.dol")==0)
            rename("previous.dol","boot.dol");
        return false;
    }
    return true;
}
static bool transfer(int fd,Byte* data,unsigned n,bool sending) {
    auto start=gettime();
    while(n) {
        if(ticks_to_millisecs(gettime()-start)>15000) return false;
        int k=sending?net_write(fd,data,n):net_read(fd,data,n);
        if(k<=0 || unsigned(k)>n) return false;
        n-=k; data+=k;
    }
    return true;
}
#include "game.h"
#include "ui.h"
static void syncLab(const bench::Metrics& m,bool game=false) {
    unsigned version=Build;
    if(game) {
        if(m.failures || !compatible()) { ui::note(true,"Check Project+ Wii 3.2.1 and your SD card."); return; }
        version=gameVersion();
        if(version==~0u) { ui::note(true,"Custom plugin found. Files kept."); return; }
    }
    Byte cfg[44];
    if(!readExact("pair.bin",cfg,sizeof cfg) || memcmp(cfg,"BWP1",4)) {
        ui::note(false,"Offline. Pair in the Windows app."); return;
    }
    bool logs=!game && wire::load(cfg+40)==1;
    Byte request[64]={};
    memcpy(request,game?"BWG1":logs?"BWL1":"BWU1",4);
    wire::store(request+4,version);
    uint64_t nonce=gettime();
    memcpy(request+8,&nonce,8);
    if(logs) {
        wire::store(request+16,m.count);
        wire::store(request+20,m.savePeak);
        wire::store(request+24,m.loadPeak);
        wire::store(request+28,m.failures);
    }
    if(!wire::mac(cfg+8,request,32,request+32)) return;
    ui::draw(game?"Checking game updates...":"Connecting to your PC...");
    char ip[16]={};
    if(if_config(ip,nullptr,nullptr,true,3)<0) { ui::note(game,"Check your Wii network settings."); return; }
    sockaddr_in addr{};
    addr.sin_len=sizeof addr; addr.sin_family=AF_INET;
    addr.sin_port=htons(43281);
    memcpy(&addr.sin_addr.s_addr,cfg+4,4);
    int fd=net_socket(AF_INET,SOCK_STREAM,0);
    if(fd<0) { ui::note(game,"No network socket."); return; }
    timeval timeout={4,0};
    net_setsockopt(fd,SOL_SOCKET,SO_RCVTIMEO,&timeout,sizeof timeout);
    net_setsockopt(fd,SOL_SOCKET,SO_SNDTIMEO,&timeout,sizeof timeout);
    bool ok=net_connect(fd,(sockaddr*)&addr,sizeof addr)==0 &&
        transfer(fd,request,64,true) && transfer(fd,reply,20,false);
    unsigned n=ok?wire::load(reply+16):0;
    ok=ok && n<=wire::Max && !memcmp(reply,"BWR1",4) &&
       !memcmp(reply+8,request+8,8) && transfer(fd,reply+20,n+32,false) &&
       wire::valid(cfg+8,reply,n+20);
    net_close(fd);
    if(!ok) { ui::note(game,"Open the PC app on the same network."); return; }
    if(game) {
        if(!n && version) snprintf(ui::game,sizeof ui::game,"Game %u installed. No update offered.",version);
        else if(!n) ui::note(true,"Enable game updates in the PC app.");
        else if(installGame(n,version)) snprintf(ui::game,sizeof ui::game,"Game %u installed successfully.",wire::load(reply+4));
        else ui::note(true,"Update rejected. Check the SD card.");
        return;
    }
    ui::note(false,logs?"Connected. Timing sent to your PC.":"Connected. Timing reports off.");
    if(!n) return;
    if(wire::load(reply+4)<=Build || m.failures || !apply(n,cfg+8))
        ui::note(false,"App update rejected. Check the SD card.");
    else {
        ui::restart=true;
        ui::note(false,"Wii Check updated. Reopen it once.");
    }
}
int main() {
    VIDEO_Init();
    GXRModeObj* mode=VIDEO_GetPreferredMode(nullptr);
    void* fb=SYS_AllocateFramebuffer(mode);
    if(!fb) return 1;
    ui::target=static_cast<unsigned int*>(fb);
    ui::stride=mode->fbWidth;
    ui::height=mode->xfbHeight;
    ui::draw("Starting Wii Check...");
    VIDEO_Configure(mode); VIDEO_SetNextFramebuffer(MEM_K0_TO_K1(fb)); VIDEO_SetBlack(false);
    VIDEO_Flush(); VIDEO_WaitVSync();
    if(mode->viTVMode&VI_NON_INTERLACE) VIDEO_WaitVSync();
    PAD_Init(); WPAD_Init();
    bool sd=fatInitDefault() && chdir(root)==0;
    auto* fixture=new bench::Fixture;
    if(!fixture) { ui::draw("Low memory. Restart your Wii.",true); return 1; }
    ui::draw("Testing rollback timing...");
    auto m=fixture->run([](){ return uint32_t(gettime()); });
    delete fixture;
    snprintf(ui::diag,sizeof ui::diag,"%u/120 restored    %u errors    %u us peak restore",
        m.count,m.failures,unsigned(ticks_to_microsecs(m.loadPeak)));
    if(sd) {
        FILE* f=fopen("last.txt","w");
        if(f) {
            fprintf(f,"check=%u count=%u saveTicks=%u restoreTicks=%u failures=%u\n",
                    Build,m.count,m.savePeak,m.loadPeak,m.failures);
            fclose(f);
        }
        syncLab(m);
        if(ui::restart) ui::note(true,"Reopen Wii Check to finish.");
        else if(exists("pair.bin")) syncLab(m,true);
        else ui::note(true,"Pair this card first.");
        chdir("sd:/");
        fatUnmount("sd:");
    } else {
        ui::note(false,"No Wii Check folder on the SD card.");
        ui::note(true,"Offline only.");
    }
    ui::draw(ui::restart?"Exit and open Wii Check again.":
        !strncmp(ui::game,"Game ",5)?"Exit and open Project+ Launcher.":"Check the steps above before launching.",true);
    for(;;) {
        WPAD_ScanPads(); PAD_ScanPads();
        if((WPAD_ButtonsDown(0)&WPAD_BUTTON_HOME) || (PAD_ButtonsDown(0)&PAD_BUTTON_START)) break;
        VIDEO_WaitVSync();
    }
    return 0;
}
