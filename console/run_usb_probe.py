"""Run the real USB entry builder and local log interpreter on disposable files."""
import argparse,subprocess,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
src=r"""
#include <cassert>
#include <cstdio>
#include <cstring>
#include <cstdint>
#include <ctime>
#include <sys/stat.h>
#include <unistd.h>
#include <errno.h>
#ifdef _WIN32
#include <io.h>
#include <direct.h>
#define mkdir(x,y) _mkdir(x)
#define fsync _commit
#endif
using Byte=unsigned char;
Byte reply[32768];
static bool exists(const char* p){struct stat st;return !stat(p,&st);}
namespace guard { bool absent(const char* p){return !exists(p) && errno==ENOENT;} }
static const char* spaceIssue(unsigned,unsigned){return nullptr;}
static uint64_t gettime(){return 12345;}
static bool writeExact(const char* p,const Byte* data,unsigned n){
    FILE* f=fopen(p,"wb");assert(f);bool ok=fwrite(data,1,n,f)==n;return !fclose(f)&&ok;
}
static bool readExact(const char* p,Byte* data,unsigned n){
    FILE* f=fopen(p,"rb");if(!f)return false;
    bool ok=fread(data,1,n,f)==n && fgetc(f)==EOF;fclose(f);return ok;
}
static void file(const char* p,const char* s){assert(writeExact(p,(const Byte*)s,strlen(s)));}
static bool matches(const char* p,const Byte*){Byte a[4];return readExact(p,a,4)&&!memcmp(a,"GOOD",4);}
namespace ui {char report[96]; void draw(const char*){}}
namespace wire {
    void store(Byte* p,unsigned v){p[3]=v;}
    unsigned load(Byte* p){return p[3];}
}
namespace direct {
    int count=0;
    bool request(Byte* msg){
        assert(!memcmp(msg,"BPT1",4) && msg[19]==9);
        for(int i=20;i<64;i++) assert(!msg[i]);
        reply[7]=9;return ++count>1;
    }
}
#define PLAY_LOG_ROOT ""
#include "play_trace.h"
#include "sd_launch.h"
#include "usb_probe.h"
int main(){
    using namespace usbprobe;
    file(sdlaunch::source,"BAD!");
    file("debug.txt","OLD IOS error");
    eligible=true;
    assert(!arm());
    assert(playtrace::toggle());
    assert(!arm());
    file(sdlaunch::source,"GOOD");
    assert(arm() && ready());
    assert(matches(sdlaunch::source,sdlaunch::loaderHash));
    assert(strstr(sdlaunch::usbMeta,"RSBE01") && strstr(sdlaunch::usbMeta,"-debug=1"));
    assert(!strstr(sdlaunch::usbMeta,"sdmode"));
    collect();playtrace::upload();assert(!direct::count);
    Baseline old,updated;
    assert(baseline(old));
    file("debug.txt","OLD IOS error\\nNew line without a problem");
    assert(snapshot(updated,&old)==8);
    file("debug.txt","private name and path. USB MOUNT FAILED");
    collect();playtrace::upload();assert(direct::count==1 && exists("play0.trc"));
    collect();playtrace::upload();assert(direct::count==2 && !exists("play0.trc"));
    collect();playtrace::upload();assert(direct::count==2);
    assert(playtrace::toggle());disarm();
    file("debug.txt","open error");
    collect();playtrace::upload();assert(direct::count==2 && !exists(state));
    file("apps/brawl-usb-test/boot.dol","KEEP");
    assert(playtrace::toggle() && !arm());
    Byte b[4];assert(readExact("apps/brawl-usb-test/boot.dol",b,4) && !memcmp(b,"KEEP",4));
    assert(classify("ios error")==10 && classify("wbfs not found")==11);
    assert(classify("read timeout")==12 && classify("error")==13 && classify("ok")==8);
    assert(sdlaunch::install() && sdlaunch::entry(sdlaunch::folder));
}
"""
parser=argparse.ArgumentParser()
parser.add_argument("--compiler",nargs="+",default=["g++"])
args=parser.parse_args()
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    for name in ("apps/project+","apps/brawl-wii-check"):
        (d/name).mkdir(parents=True)
    for header in ("sd_launch.h","usb_probe.h","play_trace.h"):
        text=(root/header).read_text(encoding="utf8").replace("sd:/","").replace('#include "media.h"','')
        (d/header).write_text(text,encoding="utf8")
    (d/"probe.cpp").write_text(src,encoding="utf8")
    subprocess.run([*args.compiler,"-std=c++17","-Wall","-Werror","probe.cpp","-o","probe.exe"],cwd=d,check=True)
    subprocess.run([str(d/"probe.exe")],cwd=d,check=True)
print("USB entry, preservation, consent, stale logs, privacy and offline retry passed")
