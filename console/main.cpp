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
#define CHECK_BUILD 3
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
static void syncLab(const bench::Metrics& m,bool game=false) {
    unsigned version=Build;
    if(game) {
        if(m.failures || !compatible()) return;
        version=gameVersion();
        if(version==~0u) { puts("Unmanaged or changed REL. Left untouched."); return; }
    }
    Byte cfg[44];
    if(!readExact("pair.bin",cfg,sizeof cfg) || memcmp(cfg,"BWP1",4)) {
        puts("Offline check. Pair in the PC companion for updates."); return;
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
    puts("Checking paired PC. Keep the SD card inserted.");
    char ip[16]={};
    if(if_config(ip,nullptr,nullptr,true,3)<0) { puts("Network unavailable."); return; }
    sockaddr_in addr{};
    addr.sin_len=sizeof addr; addr.sin_family=AF_INET;
    addr.sin_port=htons(43281);
    memcpy(&addr.sin_addr.s_addr,cfg+4,4);
    int fd=net_socket(AF_INET,SOCK_STREAM,0);
    if(fd<0) { puts("No network socket."); return; }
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
    if(!ok) { puts("PC unavailable or invalid reply. Kept installed build."); return; }
    if(game) {
        if(!n) puts("No newer Wii game module.");
        else if(installGame(n,version)) printf("Game module %u installed. Start Project+.\n",wire::load(reply+4));
        else puts("Game update rejected. Check card.");
        return;
    }
    puts(logs?"Timing report delivered to paired PC.":"Reporting off.");
    if(!n) { puts("No newer check from paired PC."); return; }
    if(wire::load(reply+4)<=Build || m.failures || !apply(n,cfg+8))
        puts("Update rejected. Check SD in companion.");
    else puts("Updated. Reopen Wii Check from Homebrew Channel.");
}
int main() {
    VIDEO_Init();
    GXRModeObj* mode=VIDEO_GetPreferredMode(nullptr);
    void* fb=MEM_K0_TO_K1(SYS_AllocateFramebuffer(mode));
    console_init(fb,24,24,mode->fbWidth,mode->xfbHeight,mode->fbWidth*2);
    VIDEO_Configure(mode); VIDEO_SetNextFramebuffer(fb); VIDEO_SetBlack(false);
    VIDEO_Flush(); VIDEO_WaitVSync();
    if(mode->viTVMode&VI_NON_INTERLACE) VIDEO_WaitVSync();
    PAD_Init(); WPAD_Init();
    printf("\x1b[2;0HBRAWL ONLINE   /   WII CHECK   %u\n",Build);
    puts("Sarahkittyy  /  Wii development by Seimy\n");
    puts("Rollback timing test only. No online matches.\n");
    bool sd=fatInitDefault() && chdir(root)==0;
    puts(sd && access("sd:/Project+/RSBE01.GCT",F_OK)==0?
         "Project+ Wii code file detected.":"Project+ Wii code file not detected.");
    auto* fixture=new bench::Fixture;
    if(!fixture) { puts("Not enough memory for timing test."); return 1; }
    puts("Checking 120 corrections...");
    auto m=fixture->run([](){ return uint32_t(gettime()); });
    delete fixture;
    printf("Restored %u/120   Errors %u\n",m.count,m.failures);
    printf("Peak save %u us   Restore %u us\n",unsigned(ticks_to_microsecs(m.savePeak)),
           unsigned(ticks_to_microsecs(m.loadPeak)));
    if(sd) {
        FILE* f=fopen("last.txt","w");
        if(f) {
            fprintf(f,"check=%u count=%u saveTicks=%u restoreTicks=%u failures=%u\n",
                    Build,m.count,m.savePeak,m.loadPeak,m.failures);
            fclose(f);
        }
        syncLab(m);
        if(exists("pair.bin")) syncLab(m,true);
        chdir("sd:/");
        fatUnmount("sd:");
    } else puts("No paired SD installation. Offline test only.");
    puts("\nPress HOME or START to exit.");
    for(;;) {
        WPAD_ScanPads(); PAD_ScanPads();
        if((WPAD_ButtonsDown(0)&WPAD_BUTTON_HOME) || (PAD_ButtonsDown(0)&PAD_BUTTON_START)) break;
        VIDEO_WaitVSync();
    }
    return 0;
}
