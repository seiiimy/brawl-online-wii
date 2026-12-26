#include <gccore.h>
#include <wiiuse/wpad.h>
#include <fat.h>
#include <sdcard/wiisd_io.h>
#include <network.h>
#include <ogc/lwp_watchdog.h>
#include <stdio.h>
#include <unistd.h>
#include <fcntl.h>
#include <malloc.h>
#include "gc_pads.h"
#include "media.h"
#include "load_method.h"
#include "bench.h"
#include "wire.h"

using wire::Byte;
#ifndef CHECK_BUILD
#define CHECK_BUILD 10
#endif
#define BO_STR2(x) #x
#define BO_STR(x) BO_STR2(x)
static constexpr unsigned Build=CHECK_BUILD;
static const char* root="sd:/apps/brawl-wii-check";
alignas(32) static Byte reply[wire::Max+52];
#include "ui.h"
#include "opening.h"
#include "wii/player.h"
// Every public build carries this tag with its number. A folder boot.dol without it, or with
// another number, is not the build that is running (a hand-copied lab build, or this app sent
// over Wi-Fi with Wiiload): Start then reinstalls the current signed release into the folder.
__attribute__((used)) static const char buildTag[]="BOWII-BUILD-TAG:" BO_STR(CHECK_BUILD) ";";
static bool folderCurrent() {
    FILE *f=fopen("boot.dol","rb");
    if(!f) return true;   // no folder copy: nothing to repair
    static char chunk[65536+32];
    const size_t prefix=16;   // "BOWII-BUILD-TAG:"
    size_t keep=0;
    bool found=false,same=false;
    for(;;) {
        size_t got=fread(chunk+keep,1,sizeof chunk-keep-1,f);
        if(!got) break;
        size_t len=keep+got;
        for(size_t i=0;i+prefix<=len && !found;++i)
            if(!memcmp(chunk+i,buildTag,prefix)) {
                found=true;
                same=i+sizeof buildTag-1<=len && !memcmp(chunk+i,buildTag,sizeof buildTag-1);
                if(!same && i+sizeof buildTag-1>len) {   // tag split across reads: compare the rest
                    char rest[32]={};
                    size_t have=len-i;
                    memcpy(rest,chunk+i,have);
                    fread(rest+have,1,sizeof buildTag-1-have,f);
                    same=!memcmp(rest,buildTag,sizeof buildTag-1);
                }
            }
        if(found) break;
        keep=len<31?len:31;
        memmove(chunk,chunk+len-keep,keep);
    }
    fclose(f);
    return found && same;
}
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
    bool ok=fwrite(data,1,n,f)==n && !fflush(f) && fsync(fileno(f))==0;
    return fclose(f)==0 && ok;
}
static const char *spaceIssue(unsigned bytes,unsigned files);
#include "homebrew.h"
static const char *updateIssue=nullptr;
static bool apply(unsigned n,const Byte* key,unsigned floor=Build) {
    updateIssue="App verification failed.";
    if(!wire::signedBuild(reply,n,floor) || !wire::valid(key,reply,n+20)) return false;
    const unsigned offered=wire::load(reply+4);
    char stage[40],prior[40];
    snprintf(stage,sizeof stage,"check-%u.tmp",offered);
    snprintf(prior,sizeof prior,"check-%u.bak",Build);
    auto missing=[](const char* path) {
        struct stat st;
        errno=0;
        return stat(path,&st)!=0 && errno==ENOENT;
    };
    auto verified=[&](const char* path) {
        return readExact(path,reply+84,n-64) && wire::valid(key,reply,n+20) &&
            wire::signedBuild(reply,n,floor);
    };
    struct stat st;
    Byte marker[4];
    updateIssue="Check boot.dol and installed.bin.";
    if(stat("boot.dol",&st) || !S_ISREG(st.st_mode) || st.st_size<256 ||
       (!missing("installed.bin") && (!readExact("installed.bin",marker,4) ||
        wire::load(marker)>Build))) return false;
    const char *saved=missing("previous.dol")?"previous.dol":prior;
    updateIssue="Backup exists. Check SD on PC.";
    if(!missing(saved)) return false;
    bool fresh=missing(stage);
    updateIssue=spaceIssue(fresh?n-64:0,fresh?2:1);
    if(updateIssue) return false;
    // Keep one staged payload. A previous attempt may have flushed it already.
    updateIssue="Check staged update on SD.";
    if(fresh) {
        int flags=O_WRONLY|O_CREAT|O_EXCL;
#ifdef O_BINARY
        flags|=O_BINARY;
#endif
        int fd=open(stage,flags,0600);
        if(fd<0) return false;
        bool ok=write(fd,reply+84,n-64)==(int)(n-64) && fsync(fd)==0;
        if(close(fd)!=0 || !ok) {
            remove(stage);
            return false;
        }
    }
    if(!verified(stage) || !missing(saved)) return false;
    ui::installScreen();
    updateIssue="Cannot back up Brawl Online for Wii.";
    if(rename("boot.dol",saved)) return false;
    updateIssue="Check SD backup before retry.";
    if(!missing("boot.dol") || rename(stage,"boot.dol")) {
        if(missing("boot.dol")) rename(saved,"boot.dol");
        return false;
    }
    // Never advance the version marker until the final path verifies.
    if(!verified("boot.dol")) {
        if(missing(stage) && !rename("boot.dol",stage) && missing("boot.dol"))
            rename(saved,"boot.dol");
        return false;
    }
    // The executable is already verified. A marker failure must not trigger
    // a second executable swap or leave the app running the old build.
    if(!writeExact("installed.bin",reply+4,4) || !readExact("installed.bin",marker,4) ||
       memcmp(marker,reply+4,4)) updateIssue="Updated. Check installed.bin on PC.";
    else updateIssue=nullptr;
    ui::homebrewWarning=!homebrew::sync(offered);
    if(ui::homebrewWarning && !updateIssue) updateIssue="Updated. Homebrew label pending.";
    return true;
}
static bool transfer(int fd,Byte* data,unsigned n,bool sending,bool payload=false,const char *item="Brawl Online for Wii") {
    const unsigned total=n; unsigned last=0;
    if(payload && total>32) ui::progress(0,total,last,item);
    auto start=gettime();
    while(n) {
        if(ticks_to_millisecs(gettime()-start)>15000) return false;
        unsigned chunk=payload && n>32768?32768:n;
        int k=sending?net_write(fd,data,chunk):net_read(fd,data,chunk);
        if(k<=0 || unsigned(k)>chunk) return false;
        n-=k; data+=k;
        if(payload) start=gettime(); // Limit stalls, not total download time.
        if(payload && total>32) ui::progress(total-n,total,last,item);
    }
    return true;
}
static bool usbAsSd=false;
static unsigned bootRequest=0;   // the game asked for the sign-in screen (signin_boot.h)
#include "sources.h"
#include "usb_apps.h"
#include "game.h"
#include "sd_launch.h"
#include "channel_install.h"
#include "chat_key.h"
#include "menus.h"
static const char* menuIssue;
#include "direct.h"
#include "signin.h"
#include "signin_boot.h"
#include <sys/statvfs.h>
#include "repair_pins.h"
static const char *spaceIssue(unsigned bytes,unsigned files) {
    struct statvfs v{};
    if(statvfs("sd:/",&v)!=0) return "Cannot read SD space";
    uint64_t unit=v.f_frsize?v.f_frsize:v.f_bsize;
    if(!unit) return "Unknown SD block size";
    // Allow one allocation unit per entry plus two for directory growth.
    if((uint64_t)v.f_bavail<(bytes+unit-1)/unit+files+2) return "Not enough SD space";
    return nullptr;
}
static bool syncPart(int fd) { return fsync(fd)==0; }
#include "guard.h"
static bool fetchMenuPart(unsigned id,unsigned pos,unsigned len,unsigned attempt) {
    unsigned total=menuAssets[id].size;
    if(!total || pos>total || len>total-pos) return false;
    Byte msg[64]={};
    memcpy(msg,"BWM1",4);
    wire::store(msg+4,321);
    uint64_t t=gettime();
    memcpy(msg+8,&t,8);
    wire::store(msg+16,id);
    wire::store(msg+20,pos);
    snprintf(ui::game,sizeof ui::game,"%s %u/%u KB  Try %u/3",menuAssets[id].label,
             pos/1024,(menuAssets[id].size+1023)/1024,attempt+1);
    ui::percent=unsigned(100ull*pos/menuAssets[id].size);
    ui::draw("Keep power on. Do not remove the SD.");
    ui::percent=-1;
    if(attempt) usleep(250000u*attempt);
    if(!direct::request(msg) || wire::load(reply+4)!=pos || wire::load(reply+16)!=len)
        return false;
    unsigned now=pos+len;
    snprintf(ui::game,sizeof ui::game,"%s %u/%u KB",menuAssets[id].label,
             (now+1023)/1024,(total+1023)/1024);
    ui::percent=int(100ull*now/total);
    ui::draw("Received. Checking file data...");
    ui::percent=-1;
    return true;
}
#include "repair.h"
static void syncLab(const bench::Metrics& m,bool game=false,bool legacy=false) {
    unsigned version=Build;
    if(game) {
        if(menuIssue) return;
        if(m.failures || !compatible()) { ui::note(true,"Check Project+ Wii 3.2.1 and your SD card."); return; }
        version=gameVersion();
        if(version==~0u) { ui::note(true,"Plugin unverified. Files kept."); return; }
    }
    Byte cfg[44];
    if(!readExact("pair.bin",cfg,sizeof cfg) || memcmp(cfg,"BWP1",4)) {
        ui::note(false,"Offline. Pair in the Windows app."); return;
    }
    bool logs=!game && wire::load(cfg+40)==1;
    Byte request[64]={};
    const char *kind=legacy?(game?"BWG1":logs?"BWL1":"BWU1"):(game?"BWG3":logs?"BWL3":"BWU2");
    memcpy(request,kind,4);
    wire::store(request+4,version);
    uint64_t nonce=gettime();
    memcpy(request+8,&nonce,8);
    if(logs) {
        wire::store(request+16,m.count);
        wire::store(request+20,m.savePeak);
        wire::store(request+24,m.loadPeak);
        wire::store(request+28,m.failures);
    }
    if(!wire::mac(cfg+8,request,32,request+32)) {
        ui::note(false,"PC request failed. Check pairing.");
        return;
    }
    ui::draw(game?"Checking game updates...":"Connecting to your PC...");
    char ip[16]={};
    if(if_config(ip,nullptr,nullptr,true,3)<0) { ui::note(false,"Check your Wii network settings."); return; }
    sockaddr_in addr{};
    addr.sin_len=sizeof addr; addr.sin_family=AF_INET;
    addr.sin_port=htons(43281);
    memcpy(&addr.sin_addr.s_addr,cfg+4,4);
    int fd=net_socket(AF_INET,SOCK_STREAM,0);
    if(fd<0) { ui::note(false,"Network busy. Reopen Brawl Online for Wii."); return; }
    timeval timeout={4,0};
    net_setsockopt(fd,SOL_SOCKET,SO_RCVTIMEO,&timeout,sizeof timeout);
    net_setsockopt(fd,SOL_SOCKET,SO_SNDTIMEO,&timeout,sizeof timeout);
    bool connected=net_connect(fd,(sockaddr*)&addr,sizeof addr)==0 && transfer(fd,request,64,true);
    bool ok=connected && transfer(fd,reply,20,false);
    // Older companions close on unknown request kinds. Retry once only
    // before receiving a header. Invalid replies still fail verification.
    if(connected && !ok && !legacy) {
        net_close(fd);
        return syncLab(m,game,true);
    }
    unsigned n=ok?wire::load(reply+16):0;
    ok=ok && n<=wire::Max && !memcmp(reply,"BWR1",4) &&
       !memcmp(reply+8,request+8,8) && transfer(fd,reply+20,n+32,false,true,game?"Game update":"Brawl Online for Wii") &&
       wire::valid(cfg+8,reply,n+20);
    net_close(fd);
    if(!ok) { ui::note(false,"PC unavailable. Check app and Wi-Fi."); return; }
    if(game) {
        if(!n && version) snprintf(ui::game,sizeof ui::game,"Game %u installed. No update offered.",version);
        else if(!n) ui::note(true,"Enable game updates in the PC app.");
        else if(installGame(n,version)) snprintf(ui::game,sizeof ui::game,"Game %u installed successfully.",wire::load(reply+4));
        else ui::note(false,"PC plugin rejected. Check SD.");
        return;
    }
    ui::note(false,"PC fallback. Online check incomplete.");
    if(!n) return;
    if(wire::load(reply+4)<=Build || m.failures)
        ui::note(false,"App update rejected. Check the SD card.");
    else {
        ui::restart=apply(n,cfg+8);
        ui::note(false,updateIssue?updateIssue:"Brawl Online for Wii updated. Reopen it once.");
    }
}
static void linkError(bool plugin) {
    int code=direct::stage;
    const char *hint=code==1?"Check Wii network":code==2?"Check DNS or network":
        code==3?"Check Wi-Fi and clock":code==4 || (code>=100 && code<200)?"Check time and TLS":
        code==7?"Retry download":"Server error. Retry";
    snprintf(ui::pc,sizeof ui::pc,"%s %d. %s",plugin?"Plugin offline":"Link unavailable",code,hint);
}
static bool cloudCheck(const bench::Metrics& m) {
    if(m.failures) return false;
    ui::draw("Checking signed Wii updates...");
    // Normally ask for anything newer than this build. If the folder holds another build (see
    // folderCurrent), ask from one below so the current signed release is sent and reinstalled.
    const unsigned floor=Build>1 && !folderCurrent()?Build-1:Build;
    if(!direct::pull(false,floor)) {
        linkError(false);
        ui::note(true,"Offline. Installed files kept.");
        return false;
    }
    ui::note(false,"Checking Brawl Online for Wii and plugin...");
    unsigned n=wire::load(reply+16);
    if(n) {
        ui::restart=apply(n,channel,floor);
        ui::note(false,updateIssue?updateIssue:"Brawl Online for Wii updated. Reopen it once.");
        ui::note(true,ui::restart?"Reopen Brawl Online for Wii to finish.":"Plugin check skipped.");
        return true;
    }
    snprintf(ui::pc,sizeof ui::pc,"Brawl Online for Wii %u: no newer app.",Build);
    if(!compatible()) {ui::note(true,"Check your Project+ Wii 3.2.1 files.");return true;}
    if(menuIssue) return true;
    unsigned v=gameVersion();
    if(v==~0u) {ui::note(true,"Custom plugin found. Files kept."); return true;}
    ui::draw("Checking signed game updates...");
    if(!direct::pull(true,v)) {
        linkError(true); return false;
    }
    n=wire::load(reply+16);
    unsigned offered=wire::load(reply+4);
    if(!n && v && offered==v) snprintf(ui::pc,sizeof ui::pc,"Brawl Online for Wii %u + Game %u current.",Build,v);
    else if(!n) ui::note(false,"No matching plugin update offered.");
    else if(installGame(n,v)) snprintf(ui::pc,sizeof ui::pc,"Game %u update received.",offered);
    else ui::note(false,"Plugin update failed. Check SD.");
    return true;
}
static Byte gameTicket[32];
static bool sendDiagnostic(const bench::Metrics& m,unsigned reason) {
    Byte msg[64]={};
    memcpy(msg,reason==1?"BWD2":"BWD1",4);
    wire::store(msg+4,Build);
    uint64_t id=gettime()^((uint64_t)time(nullptr)<<32);
    memcpy(msg+8,&id,8);
    // A power cut may leave game.ver stale. Report only a verified live version.
    wire::store(msg+16,receipt(active,live));
    wire::store(msg+20,m.count);
    wire::store(msg+24,m.failures);
    wire::store(msg+28,reason);
    ui::draw("Sending a tester report...");
    bool ok=direct::request(msg);
    if(reason==1) {
        ok=ok && wire::load(reply+16)==32 && !memcmp(reply+20,"BOE1",4);
        if(ok) memcpy(gameTicket,reply+20,32);
        else memset(gameTicket,0,32);
    } else ok=ok && wire::load(reply+16)==0;
    if(ok) snprintf(ui::report,sizeof ui::report,"Report sent. Receipt %08x",wire::load(msg+12));
    else snprintf(ui::report,sizeof ui::report,"Report failed. B then 1/X flags an issue.");
    return ok;
}
// Only query drive cover state. No spin-up, reset, IOS reload or title reads.
static const char *discPresence() {
    alignas(32) static const char device[]="/dev/di";
    alignas(32) unsigned int in[8]={},out[8]={};
    int fd=IOS_Open(device,2);
    if(fd<0) return "?";
    int rc=IOS_Ioctl(fd,0x88,in,sizeof in,out,sizeof out);
    IOS_Close(fd);
    if(rc!=1) return "?";
    return (out[0]&2)?"in":"-";
}
#include "play_check.h"
#include "auto_play.h"
#include "start.h"
static playcheck::Result play;
static bool offerSd=false,offerUsb=false;
static const char* sdHint=nullptr;
// A USB-only setup (no SD card) serves its USB drive as "sd:" so every Wii Check path works.

// When USB takes "sd:" while a card is inserted, the card stays readable as "card:".
static bool cardMoved=false;
static media::Scan usbInfo;
static sources::Pair chosen;
static media::Scan sdInfo;
static bool activeVerified,usingActive;
static char modeLine[64];
static const char *checkSelection(bool usb) {
    const char *mount=start::mountFor(usb,usbAsSd,cardMoved);
    if(!mount || !start::plan.loader[0]) return start::plan.issue;
    if(!matches(start::plan.loader,usb?start::usbLoaderSha:sdlaunch::loaderHash))
        return usb?"USB needs the USB Project+ loader.":"SD needs the SD Project+ loader.";
    if(usingActive) {
        if(activeVerified) return nullptr;
        if(menuIssue) {
            static char reason[96];
            snprintf(reason,sizeof reason,"%s file missing or changed.",menuIssue);
            return reason;
        }
        return "Check Project+ files on the app drive.";
    }
    static const Byte sdCode[]={189,62,207,243,31,110,68,233,77,25,29,216,214,228,234,140,21,115,98,52,240,56,135,43,96,189,247,200,29,191,229,37};
    char path[192],proof[96];
    auto file=[&](const char *suffix) {
        snprintf(path,sizeof path,"%s:%s",mount,suffix);
        return path;
    };
    if(exists(file("/Project+/NETPLAY.GCT")) || exists(file("/Project+/pf/plugins/bo-test.bin")))
        return "Conflicting Project+ files on selected drive.";
    if(usb ? !knownUsbGct(start::plan.gct) : !matches(start::plan.gct,sdCode)) return "Wrong GCT for selected Project+ drive.";
    for(unsigned i=0;i<coreMenuCount;i++)
        if(!matches(file(menuAssets[i].path+3),menuAssets[i].digest)) return "Check menus on selected Project+ drive.";
    snprintf(proof,sizeof proof,"%s:/apps/brawl-wii-check/game.bwg",mount);
    unsigned version=receipt(proof,file(live+3));
    if(!version) return "Verify the plugin on the Project+ drive.";
    snprintf(ui::game,sizeof ui::game,"Plugin %u verified on %s.",version,usb?"USB":"SD");
    return nullptr;
}
static bool bundled() { return exists("sd:/apps/brawl-wii-check/loader.dol"); }
static const char *usbAppsHint() {
    const char *mount=start::mountFor(true,usbAsSd,cardMoved);
    char path[80];
    snprintf(path,sizeof path,"%s:/apps/project+/boot.dol",mount);
    if(start::isFile(path) && start::readablePlayFile(path)) return "USB apps: Project+ boot.dol found";
    snprintf(path,sizeof path,"%s:/apps/brawl-wii-check/boot.dol",mount);
    if(start::isFile(path) && start::readablePlayFile(path)) return "USB apps: Brawl Online (integrated)";
    return nullptr;
}
// The account on the verified Project+ drive (Link Wii or a sign-in on this Wii: the same file).
static void readAccount(const char* drive) {
    ui::linked[0]=0;
    signin::drive=drive;
    signin::linked=false;
    signin::who[0]=0;
    if(!drive) return;
    char file[96];
    snprintf(file,sizeof file,"%s:/Project+/pf/plugins/bo-player.bin",drive);
    wii::PlayerProfile user{};
    if(readExact(file,(Byte*)&user,sizeof user) && user.valid()) {
        snprintf(ui::linked,sizeof ui::linked,"Linked %s   /   Signing in when game starts",user.code);
        snprintf(signin::who,sizeof signin::who,"%s   %s",user.name,user.code);
        signin::linked=true;
        chatkey::ensure(drive,user);
    }
    user.clear();
}
static void findMedia() {
    ui::draw("Checking SD, USB and disc...");
    chosen=sources::current();
    snprintf(modeLine,sizeof modeLine,"Brawl %s   /   P+ %s",sources::name(chosen.image),sources::name(chosen.pack));
    ui::savedMethod=modeLine;
    sdHint=nullptr;
    media::sdState=media::None;
    int sdBudget=512,usbBudget=512;
    sdInfo=media::Scan{};
    usbInfo=media::Scan{};
    sdInfo.unavailable=usbAsSd && !cardMoved;
    auto card=sdInfo.unavailable?media::Missing:media::scan(cardMoved?"card:/":"sd:/",sdBudget,sdInfo);
    ui::draw("Reading USB headers and part sizes...");
    auto drive=media::scan(usbAsSd?"sd:/":"usb:/",usbBudget,usbInfo);
    ui::usbAutoMiss=false;
    ui::sdInfo=sdInfo.summary(card);
    ui::usbInfo=usbInfo.summary(drive);
    const char *disc=discPresence();
    snprintf(ui::sources,sizeof ui::sources,"SD %s    USB %s    Disc %s",
             media::label(card),media::label(drive),disc);
    auto game=sources::pick(chosen.image,usbInfo.copies,sdInfo.copies);
    auto &scan=game==sources::SD?sdInfo:usbInfo;
    bool ok=scan.copies==1 && scan.sizesOk==1 && !scan.unavailable;
    auto how=game==sources::SD?start::SdImage:game==sources::USB?start::Usb:start::Disc;
    bool usb=chosen.pack==sources::Auto?usbAsSd:chosen.pack==sources::USB;
    const bool fallback=chosen.pack==sources::Auto && !activeVerified && start::mountFor(!usb,usbAsSd,cardMoved);
    const char *problem=start::selectPack(usb,fallback,[&](bool candidate) {
        usingActive=candidate==usbAsSd;
        start::resolve(usbAsSd,cardMoved,ok,!strcmp(disc,"in") ||
            (chosen.image==sources::Disc && !strcmp(disc,"?")),how,candidate);
        return checkSelection(candidate);
    });
    usingActive=usb==usbAsSd;
    ui::verified=!problem && start::plan.loader[0];
    readAccount(ui::verified?start::mountFor(usb,usbAsSd,cardMoved):nullptr);
    if(problem) start::plan.issue=problem;
    else if(game!=sources::Disc && scan.copies>1) start::plan.issue="Multiple copies on selected Brawl drive.";
    else if(game==sources::SD && ok && !media::layout(scan.selected,scan.selectedWbfs))
        start::plan.issue="Use SD wbfs/RSBE01/RSBE01.iso or .wbfs";
    play=usingActive && !usbAsSd && !bundled()?playcheck::inspect():playcheck::Result{};
    ui::boot=usb?"Project+ on USB":"Project+ on SD";
    ui::loader=ui::verified?"Loader and plugin verified":"Check Project+ installation";
    ui::guardHint=usbAppsHint();
    ui::autoInfo=start::plan.issue?start::plan.issue:"Choose Sources to change either drive.";
    if(start::plan.issue) snprintf(ui::startInfo,sizeof ui::startInfo,"%s",start::plan.issue);
    else snprintf(ui::startInfo,sizeof ui::startInfo,"Brawl on %s   /   P+ on %s",sources::name(game),usb?"USB":"SD");
}
// A manual retry reuses the timing result. Do not resend launch telemetry,
// rewrite last.txt or repeat the paired PC fallback on button presses.
static bool checkScreen(bool sd,const bench::Metrics& m,bool first) {
    updateIssue=nullptr;
    ui::nav={};
    ui::boot="Game files";
    ui::loader="";
    ui::savedMethod="Load Method: Unknown";
    ui::context=ui::controls=nullptr;
    ui::report[0]=0;
    ui::allowDetails=ui::details=false;
    ui::refresh=ui::usbAutoMiss=ui::verified=false;
    ui::pc[0]=ui::game[0]=ui::sources[0]=0;
    ui::guardHint=sdHint=menuIssue=nullptr;
    play={};
    start::plan=start::Plan{};
    snprintf(ui::startInfo,sizeof ui::startInfo,"Not checked");
    offerSd=offerUsb=false;
    media::sdState=media::None;
    if(sd) {
        FILE* f=first && exists("pair.bin")?fopen("last.txt","w"):nullptr;
        if(f) {
            fprintf(f,"check=%u count=%u saveTicks=%u restoreTicks=%u failures=%u\n",
                    Build,m.count,m.savePeak,m.loadPeak,m.failures);
            fclose(f);
        }
        ui::draw("Checking HUD, training and menu files...");
        if(!bundled() && !usbAsSd && first && guard::recover())
            ui::guardHint="Original launcher restored. Recheck with - / L.";
        else if(!bundled() && guard::absent(guard::app))
            ui::guardHint=usbAsSd?"Check USB apps/project+/boot.dol.":"Check SD apps/project+/boot.dol.";
#ifndef BO_MEDIA_LAB
        if(first && upgradeUsbGct()) ui::note(true,"USB driver updated.");
        else if(first && restoreUsbGct()) ui::note(true,"Project+ codes restored.");
#endif
        menuIssue=checkMenus();
        if(m.failures) ui::note(false,"Timing test failed. Restart Wii.");
#ifdef START_TEST
        if(false) {   // lab build: no network (its update key is a placeholder)
#else
        if(!m.failures && !cloudCheck(m) && first && exists("pair.bin")) {
#endif
            syncLab(m);
            if(ui::restart) ui::note(true,"Reopen Brawl Online for Wii to finish.");
            else if(!updateIssue) syncLab(m,true);
        }
#ifndef START_TEST
        if(first && ui::consent) sendDiagnostic(m,m.failures?2:1);
#endif
#if defined(START_TEST) && !defined(BO_PREVIEW)
        // Lab build: "relaunch.test" on the card stands in for a finished self-update.
        if(first && exists("relaunch.test") && !remove("relaunch.test")) {ui::restart=true;updateIssue=nullptr;}
#endif
        // v30: after a verified self-update, restart into the new build at once (same
        // app_booter path as Start) instead of asking the player to exit and reopen.
        if(ui::restart && !updateIssue) {
            ui::draw("Updated. Restarting Brawl Online for Wii...");
            start::boot("sd:/apps/brawl-wii-check/boot.dol");   // the app's own drive is "sd:" here
            // Only returns if boot.dol could not be read: keep the old reopen message.
        }
    } else {
        ui::note(false,"Check apps/brawl-wii-check on USB or SD.");
        ui::note(true,"Offline only.");
    }
    // A network status string is not evidence of a working installation.
    // Recheck the signed receipt against the live SD file after all transfers.
    if(sd && !ui::restart && menuIssue) {
        snprintf(ui::game,sizeof ui::game,"%s file missing or changed. Kept.",menuIssue);
    } else if(sd && !ui::restart && !m.failures && compatible()) {
        unsigned installed=gameVersion();
        if(installed && installed!=~0u) {
            ui::verified=true;
            snprintf(ui::game,sizeof ui::game,"Plugin %u verified on %s.",installed,usbAsSd?"USB":"SD");
        } else if(!installed) {
            ui::note(true,"Plugin missing. Check internet and retry.");
        } else ui::note(true,"Plugin unverified. Files kept.");
    }
    activeVerified=ui::verified;
    usingActive=true;
    ui::choosing=false;
    if(sd && !ui::restart && !m.failures) findMedia();
    bool extra=false;
    repair::Plan proposal;
    auto describePlan=[&](){
        if(proposal.reason) {
            if(proposal.blocked) snprintf(ui::game,sizeof ui::game,"%s: %s",proposal.blocked,proposal.reason);
            else ui::note(true,proposal.reason);
        } else if(proposal.missing)
            snprintf(ui::game,sizeof ui::game,"%u missing. %u KB to download.",proposal.missing,(proposal.bytes+1023)/1024);
        else ui::note(true,"Extra menus verified. No changes.");
    };
    if(sd && !ui::restart && !m.failures && usingActive && menuIssue && compatible()) {
        ui::draw("Checking files and SD space...");
        proposal=repair::inspect(false);
        describePlan();
    }
    bool canRepair=proposal.ready();
    bool canScan=usingActive && ui::verified && !play.issue;
    bool confirmPlay=false,playFinished=false;
    bool restored=false,confirmGuard=false,attemptedWrite=false;
    bool launcherMissing=ui::sources[0] && !bundled() && guard::absent(guard::app);
    bool guardFailed=false;
    // Check 19: the rebuilt launcher (+ / Z) is not offered until USB Play is proven
    // on hardware. Players who installed it can restore the original in Game info.
    bool canGuard=false;
    if(play.issue) {ui::guardHint=play.issue; canGuard=false;}
    else if(ui::guardHint) canGuard=false;
    else ui::guardHint=canGuard?"Launcher OK. + / Z fixes Update only.":canScan && matches(guard::app,guard::fixed)?"Restore original launcher in Game info.":nullptr;
    const bool canReport=sd && !ui::restart;
    autoplay::Countdown launch;
    auto readyToLaunch=[&]() {
        return canReport && ui::nav.enabled[ui::Play] && ui::nav.focus==ui::Play &&
               !ui::nav.advanced && !ui::choosing && !ui::details && !canRepair &&
               !attemptedWrite && !playFinished && !play.issue && !confirmGuard && !confirmPlay;
    };
#ifndef MANUAL_START
    bool initialDraw=first;
#endif
    bool focusSignIn=true;
    auto finish=[&](){
#ifdef BO_PREVIEW
        if(ui::verified)
            snprintf(ui::game,sizeof ui::game,"Wii Preview 2 / %s / private game plugin",
                     !strcmp(start::plan.codes,"-codespath=usb:/Project+")?"USB":"SD");
#endif
        ui::context=canRepair?"Only missing files will be restored.":nullptr;
        ui::controls=playFinished || !canReport?"HOME / START   Exit":
            canRepair && extra?"B   Cancel      HOME / START   Exit":
            canScan && !canRepair?"B   Reports     2/Y   Menus     HOME/START   Exit":
            "B   Reports      HOME / START   Exit";
        ui::allowDetails=ui::sources[0] && !canRepair && !confirmGuard && !attemptedWrite;
        ui::refresh=sd && !m.failures && !ui::restart && !restored && !canRepair && !confirmGuard && !attemptedWrite;
        bool canStart=ui::verified && !start::plan.issue && !updateIssue && !attemptedWrite &&
                      !(usbAsSd && play.issue);
#ifdef START_TEST
        if(FILE* f=fopen("start-test.txt","a")) {
            fprintf(f,"finish verified=%d issue=%s update=%s written=%d restart=%d info=%s game=%s pc=%s src=%s\n",
                ui::verified,start::plan.issue?start::plan.issue:"-",updateIssue?updateIssue:"-",attemptedWrite,
                ui::restart,ui::startInfo,ui::game,ui::pc,ui::sources);
            fprintf(f,"  loader %s",start::plan.loader);
            for(unsigned i=0;const char *arg=start::argument(start::plan,i);++i) fprintf(f," | %s",arg);
            fprintf(f,"\n");
            fprintf(f,"  ahbprot %08x\n",start::ahbValue());
            fprintf(f,"  usb %s | guard %s\n",ui::usbInfo,ui::guardHint?ui::guardHint:"-");
            fclose(f);
        }
#endif
        ui::nav.enabled[ui::Play]=canStart;
        ui::nav.enabled[ui::More]=true;
        ui::nav.enabled[ui::Sources]=ui::allowDetails;
        ui::nav.enabled[ui::Summary]=ui::allowDetails;
        ui::nav.enabled[ui::SdTest]=offerSd && !play.issue && ui::verified;
        ui::nav.enabled[ui::UsbTest]=offerUsb && !play.issue && !updateIssue && ui::verified;
        ui::nav.enabled[ui::Exit]=true;
        ui::nav.enabled[ui::SignIn]=canReport && signin::drive && !signin::linked && !ui::restart && !attemptedWrite;
        ui::nav.enabled[ui::Account]=canReport && signin::drive && !ui::restart && !attemptedWrite;
        ui::nav.enabled[ui::Retry]=ui::refresh;
        ui::nav.enabled[ui::Reports]=canReport;
        ui::nav.enabled[ui::Menus]=canScan;
        ui::nav.visible=!canRepair && !attemptedWrite && !ui::restart && canReport;
        // Not signed in: the home screen opens on Sign in (owner 2026-12-20), once per screen.
        if(focusSignIn && ui::nav.visible && ui::nav.enabled[ui::SignIn] && !ui::nav.advanced) ui::nav.focus=ui::SignIn;
        focusSignIn=false;
        if(ui::nav.visible && !ui::nav.selectable(ui::nav.focus)) ui::nav.move(1);
#ifndef MANUAL_START
        if(initialDraw && readyToLaunch()
#ifndef START_TEST
           && ui::linked[0]
#endif
        ) launch.frames=120;
        initialDraw=false;
#endif
        ui::draw(launch.frames?"Starting Brawl Online... B to stay here.":
            ui::restart?"Exit and open Brawl Online for Wii again.":
            restored?"Reopen Brawl Online for Wii to finish.":
            canRepair && extra?"A: Restore extra menu files":
            canRepair?"A: Restore missing menu files online":
            playFinished?"Reopen Brawl Online for Wii before Play.":
            play.issue && ui::allowDetails?"Check Project+ before Play. Open Game info.":
            ui::verified && sdHint && !offerSd?sdHint:
            guardFailed?"Reopen Brawl Online for Wii before Play.":
            launcherMissing && usingActive && !start::plan.loader[0]?"Check Project+ in Game info.":
            updateIssue?"Review the update error before Play.":
            play.action==playcheck::RestoreOriginal && ui::allowDetails?"Open Game info to review the launcher backup.":
            ui::allowDetails && start::plan.issue?start::plan.issue:
            ui::verified?"Press A on Play to start.":
            !sd?"Check USB or SD and reopen Brawl Online for Wii.":
            m.failures?"Restart Wii and run the check again.":
            "Check the messages above before Play.",true);
        ui::nav.visible=false;
    };
    finish();
    // Sign-in on this Wii (signin.h): from the home screen, Options > Account, or the game's request (signin_boot.h).
    auto signInNow=[&](signin::Screen how) {
        ui::nav.visible=false;
        if(signin::run(how)) {
            readAccount(signin::drive);
            ui::nav.advanced=false;
            ui::nav.focus=ui::nav.home();
        }
        finish();
    };
    // (Even before Project+ is verified: the screen then says what to check, as the player asked for it.)
    if(first && bootRequest && canReport && !signin::linked && !ui::restart)
        signInNow((bootRequest==signinboot::Phone || bootRequest==signinboot::OnWii)?signin::Keyboard:signin::Choose);
    bootRequest=0;
    bool options=false,confirmUsb=false;
    auto preview=chosen;
    auto showSources=[&](const char *hint) {
        ui::imageChoice=sources::name(preview.image);
        ui::packChoice=sources::name(preview.pack);
        ui::draw(hint,true);
    };
    static usbapps::List apps;
    bool browsing=false;
    const char *priorHint=nullptr;
    auto reportPage=[&](){
        ui::nav.reports=true;
        ui::draw(ui::consent?"Stop automatic reports":"Enable reports",true);
        ui::nav.reports=false;
    };
    for(;;) {
        WPAD_ScanPads(); PAD_ScanPads();
        unsigned w=WPAD_ButtonsDown(0),p=PAD_ButtonsDown(0);
        // Only the Play row consumes the countdown. Any input, including
        // holding B while media checks run, takes priority.
        bool automatic=false;
        if(launch.frames) {
            automatic=launch.tick(readyToLaunch(),w || p || WPAD_ButtonsHeld(0) || PAD_ButtonsHeld(0));
            if(!automatic && !launch.frames) finish();
        }
        if((w&WPAD_BUTTON_HOME) || (p&PAD_BUTTON_START)) break;
        if(playFinished) { VIDEO_WaitVSync(); continue; }
        // A simultaneous cancel must never confirm a write or enable reports.
        bool cancel=(w&WPAD_BUTTON_B) || (p&PAD_BUTTON_B);
        if(cancel) {w=WPAD_BUTTON_B;p=0;}
        if(ui::choosing) {
            bool left=(w&WPAD_BUTTON_LEFT)||(p&PAD_BUTTON_LEFT);
            bool right=(w&WPAD_BUTTON_RIGHT)||(p&PAD_BUTTON_RIGHT);
            if(cancel) {
                ui::choosing=false;
                finish();
            } else if((w&(WPAD_BUTTON_UP|WPAD_BUTTON_DOWN))||(p&(PAD_BUTTON_UP|PAD_BUTTON_DOWN))) {
                ui::sourceRow^=1;
                showSources("Select each drive independently.");
            } else if(left!=right) {
                auto &v=ui::sourceRow?preview.pack:preview.image;
                v=sources::turn(v,right,ui::sourceRow!=0);
                showSources("A saves both choices. B cancels.");
            } else if((w&WPAD_BUTTON_A)||(p&PAD_BUTTON_A)) {
                if(!sources::save(preview)) showSources("Save failed. B to cancel.");
                else {
                    ui::choosing=false;
                    findMedia();
                    canScan=usingActive && ui::verified && !play.issue;
                    ui::nav.focus=ui::verified && !start::plan.issue?ui::Play:ui::Sources;
                    finish();
                }
            }
            VIDEO_WaitVSync();
            continue;
        }
        if(confirmUsb) {
            if(cancel) {
                confirmUsb=false;
                finish();
            } else if((w&WPAD_BUTTON_A)||(p&PAD_BUTTON_A)) {
                confirmUsb=false;
                attemptedWrite=true;
                offerSd=offerUsb=canGuard=canScan=false;
                ui::draw("Adding USB Play. Keep SD inserted.");
                sdHint=sdlaunch::install(true)?"Homebrew Channel > Brawl USB Play":
                    "Setup failed. Original kept. Check SD.";
                finish();
            }
            VIDEO_WaitVSync();
            continue;
        }
        if(options && !cancel) {
            bool up=(w&WPAD_BUTTON_UP)||(p&PAD_BUTTON_UP);
            bool down=(w&WPAD_BUTTON_DOWN)||(p&PAD_BUTTON_DOWN);
            if(up || down) {
                if(up!=down) ui::nav.reportRow=1-ui::nav.reportRow;
                reportPage();
                VIDEO_WaitVSync();
                continue;
            }
            if((w&WPAD_BUTTON_A)||(p&PAD_BUTTON_A)) {
                const unsigned keys[]={WPAD_BUTTON_A,WPAD_BUTTON_1};
                w=keys[ui::nav.reportRow];p=0;
            }
        }
        // Navigate only on the results screen. No row selection confirms a write.
        if(!options && !confirmGuard && !confirmPlay && !canRepair && !attemptedWrite &&
           !ui::details && canReport) {
            bool up=(w&WPAD_BUTTON_UP)||(p&PAD_BUTTON_UP);
            bool down=(w&WPAD_BUTTON_DOWN)||(p&PAD_BUTTON_DOWN);
            bool accept=automatic || (w&WPAD_BUTTON_A)||(p&PAD_BUTTON_A);
            const int home=ui::nav.advanced?ui::nav.focus:ui::nav.home();
            if(cancel || up || down) {
                if(cancel) ui::nav.back();
                else if(up!=down) ui::nav.move(up?-1:1);
                finish();
                VIDEO_WaitVSync();
                continue;
            }
            if(accept) {
                if(ui::nav.focus==ui::More) {
                    ui::nav.openOptions();
                    finish();
                    VIDEO_WaitVSync();
                    continue;
                }
                if(ui::nav.focus==ui::SignIn || (ui::nav.focus==ui::Account && !signin::linked)) {
                    signInNow(signin::Choose);
                    VIDEO_WaitVSync();
                    continue;
                }
                if(ui::nav.focus==ui::Account) {
                    ui::nav.visible=false;
                    if(signin::confirmSignOut()) {
                        readAccount(signin::drive);
                        ui::nav.advanced=false;
                        ui::nav.focus=ui::nav.enabled[ui::SignIn]?ui::SignIn:ui::nav.home();
                        focusSignIn=true;
                    }
                    finish();
                    VIDEO_WaitVSync();
                    continue;
                }
                if(ui::nav.focus==ui::Sources) {
                    preview=chosen;
                    ui::choosing=true;
                    ui::sourceRow=0;
                    showSources("Select each drive independently.");
                    VIDEO_WaitVSync();
                    continue;
                }
                if(ui::nav.focus==ui::Play) {
                    ui::nav.visible=false;
                    ui::context=ui::controls=nullptr;
                    ui::report[0]=0;
                    ui::draw("Starting Brawl Online...");
                    // Recheck only the selected image, never rescan the whole drive on A.
                    if(start::plan.game[0]!='-' && !(start::plan.imageSD?sdInfo:usbInfo).stillReadable())
                        start::plan.issue="Brawl image unreadable. Reconnect and retry.";
                    else {
#ifdef START_TEST
                        if(FILE *log=fopen("start-test.txt","a")) {
                            fprintf(log,"Play requested: %s, %s, imageSD=%d\n",start::plan.where,start::plan.game,start::plan.imageSD);
                            fclose(log);
                        }
#endif
                        start::boot();
                    }
                    // No transfer or write took place. Leave the normal retry action enabled.
                    if(!start::plan.issue) start::plan.issue="Start failed. Check the Project+ loader.dol.";
                    snprintf(ui::startInfo,sizeof ui::startInfo,"%s",start::plan.issue);
                    finish();
                    VIDEO_WaitVSync();
                    continue;
                }
                if(ui::nav.focus==ui::UsbTest) {
                    confirmUsb=true;
                    ui::context="Add Brawl USB Play to Homebrew?";
                    ui::controls="A   Add app       B   Cancel       HOME / START   Exit";
                    ui::report[0]=0;
                    ui::draw("Separate USB test. Keeps Project+ intact.",true);
                    VIDEO_WaitVSync();
                    continue;
                }
                if(ui::nav.focus==ui::Exit) return false;
                static const unsigned keys[]={WPAD_BUTTON_1,WPAD_BUTTON_MINUS,
                    WPAD_BUTTON_B,WPAD_BUTTON_2,WPAD_BUTTON_A};
                static_assert(sizeof keys/sizeof *keys==ui::UsbTest-ui::Summary,"option shortcut count");
                if(ui::nav.focus<ui::Summary || ui::nav.focus>=ui::UsbTest) continue;
                w=keys[ui::nav.focus-ui::Summary]; p=0;
                cancel=w==WPAD_BUTTON_B;
            }
            // Keep the highlighted row and A in sync when an unused key is pressed.
            if(cancel || accept ||
               (ui::allowDetails && ((w&WPAD_BUTTON_1)||(p&PAD_BUTTON_X))) ||
               (canScan && ((w&WPAD_BUTTON_2)||(p&PAD_BUTTON_Y))) ||
               (canGuard && ((w&WPAD_BUTTON_PLUS)||(p&PAD_TRIGGER_Z))))
                ui::nav.focus=home;
        }
        if(confirmPlay) {
            if(cancel) {
                confirmPlay=false;
                finish();
            } else if((w&WPAD_BUTTON_A)||(p&PAD_BUTTON_A)) {
                confirmPlay=false;
                attemptedWrite=true;
                canGuard=canScan=offerSd=false;
                ui::draw("Restoring files. Keep power on.");
                bool ok=playcheck::restore(play.action);
                ui::guardHint=ok?"File restored and verified. Skip Update.":"Restore failed. Check SD before Play.";
                ui::report[0]=0;
                playFinished=true;
                finish();
            }
            VIDEO_WaitVSync();
            continue;
        }
        if(ui::details && canGuard && ((w&WPAD_BUTTON_PLUS)||(p&PAD_TRIGGER_Z))) {
            ui::details=false;
            w=WPAD_BUTTON_PLUS; p=0;
        }
        if(ui::details) {
            bool up=(w&WPAD_BUTTON_UP)||(p&PAD_BUTTON_UP);
            bool down=(w&WPAD_BUTTON_DOWN)||(p&PAD_BUTTON_DOWN);
            if((w&(WPAD_BUTTON_B|WPAD_BUTTON_1)) || (p&(PAD_BUTTON_B|PAD_BUTTON_X))) {
                ui::guardHint=priorHint;
                ui::details=false;
                finish();
            } else if(up!=down) {
                if(!browsing) apps.scan(usbAsSd?"sd:/apps":"usb:/apps");
                ui::guardHint=apps.show(browsing?(down?1:-1):0);
                browsing=true;
                ui::draw("USB Homebrew   /   Up or Down to browse",true);
            } else if(!browsing && play.action!=playcheck::None && ((w&WPAD_BUTTON_A)||(p&PAD_BUTTON_A))) {
                confirmPlay=true;
                ui::allowDetails=false;
                ui::details=false;
                ui::controls="B   Cancel      HOME / START   Exit";
                bool loader=play.action==playcheck::RestoreLoader;
                ui::context=loader?"Copy verified loader from Brawl SD Test?":"Save current launcher and restore original?";
                snprintf(ui::report,sizeof ui::report,"%s",loader?"Original copy stays in SD Test.":"Skip Project+ Update after restore.");
                ui::draw(loader?"A: Restore missing loader.dol":"A: Back up and restore original boot.dol",true);
            }
            VIDEO_WaitVSync();
            continue;
        }
        if(ui::allowDetails && !options &&
           ((w&WPAD_BUTTON_1)||(p&PAD_BUTTON_X))) {
            ui::refresh=false;
            browsing=false;
            priorHint=ui::guardHint;
            ui::details=true;
            ui::draw(play.action==playcheck::RestoreLoader?"A: Review loader restore":
                play.action==playcheck::RestoreOriginal?"A: Review original launcher restore":
                play.issue?"Check Project+ on the active drive.":ui::autoInfo,true);
            VIDEO_WaitVSync();
            continue;
        }
        if(ui::refresh && !options && !confirmGuard && !canRepair &&
           ((w&WPAD_BUTTON_MINUS) || (p&PAD_TRIGGER_L))) return true;
        if(confirmGuard) {
            if((w&WPAD_BUTTON_B)||(p&PAD_BUTTON_B)) {
                confirmGuard=false; ui::report[0]=0; finish();
            } else if((w&WPAD_BUTTON_A)||(p&PAD_BUTTON_A)) {
                confirmGuard=canGuard=false;
                ui::draw("Installing launcher fix. Keep power on.");
                attemptedWrite=true;
                bool ok=guard::install();
                guardFailed=!ok;
                launcherMissing=guard::absent(guard::app);
                ui::report[0]=0;
                ui::guardHint=ok?"Update protected. Original backed up.":"Fix failed. Reopen Brawl Online for Wii.";
                finish();
            }
        } else if(canGuard && !options && !canRepair && ((w&WPAD_BUTTON_PLUS)||(p&PAD_TRIGGER_Z))) {
            ui::allowDetails=ui::refresh=false;
            confirmGuard=true;
            ui::context="This changes Update only. Play stays the same.";
            ui::controls="B   Cancel      HOME / START   Exit";
            snprintf(ui::report,sizeof ui::report,"Update will exit to Homebrew.");
            ui::draw("A: Back up and replace launcher",true);
        } else if(!play.issue && offerSd && !options && !canRepair && ui::verified && ((w&WPAD_BUTTON_A)||(p&PAD_BUTTON_A))) {
            offerSd=false;
            attemptedWrite=true;
            ui::draw("Adding a separate SD test app...");
            sdHint=sdlaunch::install()?"Homebrew Channel > Brawl SD Test":"Could not add test. Original kept.";
            finish();
        } else if(canScan && !options && !canRepair && ((w&WPAD_BUTTON_2)||(p&PAD_BUTTON_Y))) {
            ui::draw("Checking extra menus. No writes...");
            proposal=repair::inspect(true);
            describePlan();
            if(proposal.ready()) {
                extra=canRepair=true;
            }
            finish();
        } else if(extra && canRepair && ((w&WPAD_BUTTON_B)||(p&PAD_BUTTON_B))) {
            extra=canRepair=false;
            ui::note(true,"Cancelled. Files kept.");
            finish();
        } else if(canRepair && !options && ((w&WPAD_BUTTON_A)||(p&PAD_BUTTON_A))) {
            canRepair=false;
            canScan=canGuard=false;
            ui::guardHint=nullptr;
            ui::draw("Rechecking SD before repair...");
            attemptedWrite=true;
            const char *error=compatible()?repair::run(proposal):"Base changed";
            restored=!error;
            ui::verified=false;
            if(error) snprintf(ui::game,sizeof ui::game,"%s. Reopen Brawl Online for Wii.",error);
            else ui::note(true,"Menu verified. Exit and reopen.");
            finish();
        } else if(canReport && cancel) {
            options=!options;
            if(options) {
                ui::allowDetails=ui::refresh=false;
                ui::context="Reports are optional.";
                ui::controls="B   Back      HOME / START   Exit";
                ui::nav.reportRow=0;
                reportPage();
            } else {ui::report[0]=0;finish();}
        } else if(options && ((w&WPAD_BUTTON_A)||(p&PAD_BUTTON_A))) {
            bool ok=(ui::consent?remove("reports.opt")==0:writeExact("reports.opt",(const Byte*)"YES1",4));
            if(ok) ui::consent=!ui::consent;
            snprintf(ui::report,sizeof ui::report,"%s",ok?"Report setting saved.":"Could not save report setting.");
            if(ok && ui::consent) sendDiagnostic(m,1);
            options=false; finish();
        } else if(options && ((w&WPAD_BUTTON_1)||(p&PAD_BUTTON_X))) {
            sendDiagnostic(m,3); options=false; finish();
        }
        VIDEO_WaitVSync();
    }
    return false;
}
int main(int argc,char **argv) {
    VIDEO_Init();
    GXRModeObj* mode=VIDEO_GetPreferredMode(nullptr);
    void* fb=SYS_AllocateFramebuffer(mode);
    if(!fb) return 1;
    ui::target=static_cast<unsigned int*>(fb);
    ui::stride=mode->fbWidth;
    ui::height=mode->xfbHeight;
    if(mode->fbWidth==640 && mode->xfbHeight && mode->xfbHeight<=576) {
        opening::render(ui::target,mode->xfbHeight,0);
        DCFlushRange(fb,640*mode->xfbHeight*2);
    } else ui::draw("Starting Brawl Online for Wii...");
    VIDEO_Configure(mode); VIDEO_SetNextFramebuffer(MEM_K0_TO_K1(fb)); VIDEO_SetBlack(false);
    VIDEO_Flush(); VIDEO_WaitVSync();
    if(mode->viTVMode&VI_NON_INTERLACE) VIDEO_WaitVSync();
    // The Wii Remote's Bluetooth stack starts after the Wii Menu channel is added (below): a real Wii crashed in its
    // callbacks right after that install on v48 and v50 (__wpad_eventCB, Seimy's photos). Until then only a GameCube
    // controller can skip the opening.
    PAD_Init();
    bootRequest=signinboot::take();   // before anything can use that memory
    opening::play(mode,fb);
    bool mounted=fatInitDefault();
    {
        // Use the drive that holds the Wii Check folder. A readable SD without
        // the folder (an empty card left in for saves) must not hide the USB copy.
        struct statvfs v;
        struct stat st;
        bool onSd=mounted && stat(root,&st)==0 && S_ISDIR(st.st_mode) && start::isFile("sd:/apps/brawl-wii-check/boot.dol");
        bool onUsb=mounted && stat("usb:/apps/brawl-wii-check",&st)==0 && S_ISDIR(st.st_mode);
        bool noSd=mounted && statvfs("sd:/",&v)!=0 && statvfs("usb:/",&v)==0;
        const bool usbLaunch=onUsb && argc>0 && argv && bootchoice::usbOrigin(argv[0])
            && start::isFile("usb:/apps/brawl-wii-check/boot.dol");
        if(usbLaunch || (!onSd && (onUsb || noSd))) {
            fatUnmount("usb:");
            if(!noSd) { fatUnmount("sd:"); cardMoved=fatMountSimple("card",&__io_wiisd); }
            usbAsSd=fatMountSimple("sd",&__io_usbstorage);
            if(!usbAsSd) {
                if(cardMoved) { fatUnmount("card:"); cardMoved=false; }
                if(!noSd) fatMountSimple("sd",&__io_wiisd);
                fatMountSimple("usb",&__io_usbstorage);
            }
        }
    }
    bool sd=mounted && chdir(root)==0;
    if(sd) {
#if defined(START_TEST)
        // Lab build: "signin.test" (phone, wii or any) stands in for the game's request.
        if(FILE* t=fopen("signin.test","rb")) {
            int c=fgetc(t);
            fclose(t);
            remove("signin.test");
            bootRequest=c=='p'?signinboot::Phone:c=='w'?signinboot::OnWii:signinboot::Choose;
        }
#endif
        // Older releases only replaced boot.dol. Repair their Homebrew listing
        // on first launch without waiting for another download.
        Byte installed[4];
        bool current=homebrew::missing("installed.bin") ||
            (readExact("installed.bin",installed,4) && wire::load(installed)<=Build);
#ifndef BO_MEDIA_LAB
        ui::homebrewWarning=!current || !homebrew::sync(Build);
        wiichannel::ensure();
#else
        (void)current;
#endif
        ui::themed=readExact("theme.bin",(Byte*)ui::custom,sizeof ui::custom);
        if(ui::themed) for(auto& g:ui::custom) if(g[0]<1 || g[0]>25) ui::themed=false;
        Byte consent[4];
        ui::consent=readExact("reports.opt",consent,4) && !memcmp(consent,"YES1",4);
    }
    WPAD_Init();
    bo_gca_start();   // GameCube controllers on a Wii U adapter (after the drives and the Wii Remote: libogc has USB up)
    auto* fixture=new bench::Fixture;
    if(!fixture) { ui::draw("Low memory. Restart your Wii.",true); return 1; }
    ui::draw("Testing rollback timing...");
    auto m=fixture->run([](){ return uint32_t(gettime()); });
    delete fixture;
    snprintf(ui::diag,sizeof ui::diag,"%u/120 restored    %u errors    %u us peak restore",
        m.count,m.failures,unsigned(ticks_to_microsecs(m.loadPeak)));
    bool first=true;
    while(checkScreen(sd,m,first)) first=false;
    bo_gca_stop();
    // Release both volumes scanned by fatInitDefault before returning to Homebrew.
    if(mounted) {
        chdir("sd:/");
        fatUnmount("usb:");
        fatUnmount("sd:");
    }
    WPAD_Shutdown();
    VIDEO_SetBlack(true);
    VIDEO_Flush();
    VIDEO_WaitVSync();
    return 0;
}
