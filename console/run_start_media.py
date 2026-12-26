"""Host regression for v26 USB launch. Uses synthetic media and stops before IOS."""
from pathlib import Path
import os, shlex, subprocess, tempfile

source = Path(__file__).with_name("start.h").read_text(encoding="utf8")
logic = source[source.index("namespace start {"):source.index("    static u8 *const execute")]
stub = r"""
#define USB_TRACE_LAB 1
#define START_HOST_TEST 0xFFFFFFFFu
#include <cstdio>
#include <cstring>
#include <cassert>
#include <initializer_list>
typedef unsigned char Byte;
#ifdef _WIN32
#define strncasecmp _strnicmp
#else
#include <strings.h>
#endif
// Bits 1, 2 and 4 represent the local sd, usb and card mounts.
static bool extraRegion;
static bool usbMatch=true, usbApp=false;
static bool matches(const char *,const Byte *) { return usbMatch; }
static int files, own, bad, absent, tiny, transfers, empty;
static const char *broken;
static const char *meta;
static int device(const char *p) {
    return !strncmp(p,"sd:",3)?1:!strncmp(p,"usb:",4)?2:!strncmp(p,"card:",5)?4:0;
}
struct FakeStat { int st_mode,st_size; };
static int lookup(const char *p, FakeStat *st) {
    int d=device(p);
    if(d==1 && !usbApp && strstr(p,"apps/project+/boot.dol")) return -1;
    if(!(files&d) || (strstr(p,"brawl-wii-check") && !(own&d))) return -1;
    if(!extraRegion && strstr(p,".gct") && !strstr(p,"RSBE01")) return -1;
    if((absent&d) && strstr(p,"common2.pac")) return -1;
    st->st_mode=1;
    st->st_size=(tiny&d) && strstr(p,"common2.pac")?128:1024;
    return 0;
}
static FILE *openFake(const char *p,const char *mode) {
    assert(!strcmp(mode,"rb"));
    if((bad&device(p)) && strstr(p,broken)) return nullptr;
    bool xml=strstr(p,"meta.xml")!=nullptr;
    if(xml && !meta) return nullptr;
    FILE *f=fopen("fixture.bin","w+b");
    assert(f);
    if(!(empty&device(p)) || !strstr(p,broken)) fputs(xml?meta:"x",f);
    rewind(f);
    return f;
}
#define stat FakeStat
#define FakeStat(p,st) lookup(p,st)
#define S_ISDIR(m) false
#define S_ISREG(m) true
#define fopen openFake
"""
tests = r"""
    ++transfers;
}
}
using namespace start;
int main() {
    for(int mask=0;mask<16;mask++) {
        const bool primaryUsb=mask&1, fallback=mask&2, primaryOk=mask&4, otherOk=mask&8;
        bool usb=primaryUsb;
        int tries=0;
        const char* problem=selectPack(usb,fallback,[&](bool candidate)->const char* {
            ++tries;
            const bool first=candidate==primaryUsb;
            plan=Plan{};
            strcpy(plan.loader,candidate?"usb:/loader":"sd:/loader");
            plan.issue=(first?primaryOk:otherOk)?nullptr:first?"Menu file changed":"Other loader missing";
            return plan.issue;
        });
        const bool switched=!primaryOk && fallback && otherOk;
        assert(tries==1+(!primaryOk && fallback));
        assert(usb==(primaryUsb!=switched));
        assert(!strcmp(plan.loader,usb?"usb:/loader":"sd:/loader"));
        assert(problem==plan.issue);
        if(primaryOk || switched) assert(!problem);
        else assert(problem && !strcmp(problem,"Menu file changed"));
    }
    puts("PASS: 16 app drive, fallback and error combinations");
    static unsigned char dol[0x1fbd70+15];
    auto path=dol+0x1fbd70;
    assert(!routeUsbLog(dol,sizeof dol));
    memcpy(path,"sd:/debug.txt",14);
    path[14]=123;
    assert(!routeUsbLog(dol,sizeof dol-2));
    assert(routeUsbLog(dol,sizeof dol));
    assert(!memcmp(path,"usb1:/A38.log",14) && path[14]==123);
    assert(!routeUsbLog(dol,sizeof dol));
    assert(reloadOk(58,0,58) && reloadOk(249,0,249));
    assert(!reloadOk(58,-1,58) && !reloadOk(58,0,249) && !reloadOk(-1,0,-1));
    files=own=1;
    resolve(false,false,false,true,Auto);
    assert(!plan.issue && !strcmp(plan.game,"-sdmode=1") && !strcmp(plan.codes,"-codespath=sd:/Project+"));
    boot();
    assert(transfers==1);
    for(bool blank:{false,true}) {
        resolve(true,blank,true,false,Auto);
        assert(!plan.issue && !strcmp(plan.game,"RSBE01") && !strcmp(plan.codes,"-codespath=usb:/Project+"));
        assert(!strcmp(plan.pac,"sd:/Project+/pf/system/common2.pac"));
        assert(!strcmp(plan.argv0,"usb:/apps/brawl-wii-check/boot.dol"));
    }
    for(const char *name:{"loader.dol","RSBE01.gct","common2.pac"}) {
        broken=name;
        bad=1;
        resolve(true,true,true,false,Auto);
        const char *label=strstr(name,"gct")?"GCT":name;
        assert(plan.issue && strstr(plan.issue,label));
        bad=0;
        empty=1;
        resolve(true,true,true,false,Auto);
        assert(plan.issue && strstr(plan.issue,label));
        empty=0;
        resolve(true,false,true,false,Auto);
        assert(!plan.issue);
        bad=1;
        boot();
        assert(plan.issue && strstr(plan.issue,label) && transfers==1);
    }
    files=own=3;
    resolve(false,false,true,false,Auto);
    assert(!plan.issue && !strcmp(plan.where,"Project+ on USB"));
    bad=0;
    files=1;
    absent=1;
    resolve(true,false,true,false,Auto);
    assert(plan.issue && strstr(plan.issue,"missing"));
    absent=0;
    tiny=1;
    resolve(false,false,true,false,Auto);
    assert(plan.issue);
    tiny=0;
    resolve(false,false,false,false,Auto);
    assert(plan.issue && strstr(plan.issue,"Connect"));
    resolve(true,true,false,true,Usb);
    assert(plan.issue && !plan.game[0]);
    resolve(true,false,false,false,Usb);
    assert(plan.issue && !plan.game[0]);
    extraRegion=true;
    resolve(true,true,true,true,Auto);
    assert(!plan.issue && !strcmp(plan.game,"RSBE01"));
    resolve(true,false,true,true,Usb);
    assert(!plan.issue && !strcmp(plan.game,"RSBE01"));
    resolve(false,false,true,true,Disc);
    assert(!plan.issue && !strcmp(plan.game,"-sdmode=1"));
    extraRegion=false;
    own=0;
    files=5;
    meta="<arg>-codespath=usb:/custom/</arg>";
    resolve(true,true,true,false,Auto);
    assert(!plan.issue && !strcmp(plan.loader,"card:/apps/project+/loader.dol"));
    assert(!strcmp(plan.gct,"sd:/custom/RSBE01.gct"));
    usbApp=true;
    resolve(true,true,true,false,Usb);
    assert(!plan.issue && !strcmp(plan.loader,"sd:/apps/project+/loader.dol"));
    assert(!strcmp(plan.gct,"sd:/custom/RSBE01.gct"));
    meta="<arg>codespath=sd:/project+</arg>";
    resolve(true,true,true,false,Usb);
    assert(!plan.issue && !strcmp(plan.codes,"-codespath=usb:/Project+"));
    usbMatch=false;
    resolve(true,false,true,false,Usb);
    assert(plan.issue && !plan.loader[0]);
    usbMatch=true;
    bad=absent=tiny=empty=0;
    for(bool mapped:{true,false}) for(bool usb:{true,false}) for(bool sdImage:{true,false}) {
        files=own=mapped?5:3;
        resolve(mapped,mapped,true,false,sdImage?SdImage:Usb,usb);
        assert(!plan.issue && plan.imageSD==sdImage && !strcmp(plan.game,"RSBE01"));
        assert(device(plan.loader)==(mapped?(usb?1:4):(usb?2:1)));
        assert(device(plan.gct)==device(plan.loader) && device(plan.pac)==device(plan.loader));
        assert(device(argument(plan,0))==(usb?2:1));
        assert(!strcmp(argument(plan,sdImage?1:2),usb?"-codespath=usb:/Project+":"-codespath=sd:/Project+"));
        if(sdImage) assert(!strcmp(argument(plan,2),"-sdmode=1"));
        assert(!strcmp(argument(plan,sdImage?3:1),"RSBE01"));
        if(usb && !sdImage) assert(!strcmp(argument(plan,3),"-bootios=249") &&
            !strcmp(argument(plan,4),"-debug=1") && !argument(plan,5));
        else assert(!argument(plan,sdImage?4:3));
    }
    files=own=1;
    resolve(true,false,true,false,Usb,1);
    assert(!plan.issue);
    resolve(true,false,true,false,Usb,0);
    assert(plan.issue);
    resolve(false,false,true,false,SdImage,0);
    assert(!plan.issue);
    resolve(false,false,false,true,SdImage,0);
    assert(plan.issue);
    puts("PASS: independent SD/USB image and loader, remaps, no fallback");
    puts("PASS: SD, USB, blank SD, legacy paths, fallback, missing/tiny files, read failures and pre-transfer recheck");
}
"""
with tempfile.TemporaryDirectory() as folder:
    path = Path(folder)
    (path / "test.cpp").write_text(stub + logic + tests, encoding="utf8")
    binary = path / ("test.exe" if os.name == "nt" else "test")
    compiler = shlex.split(os.getenv("CXX", "c++"))
    subprocess.run(compiler + ["-std=c++17", str(path / "test.cpp"), "-o", str(binary)], check=True)
    subprocess.run([str(binary)], check=True, cwd=folder)
