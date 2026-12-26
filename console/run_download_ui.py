"""Exercise the framebuffer and the response body reader with simulated transport."""
import argparse
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).parent
direct = (root / "direct.h").read_text(encoding="utf8")
body = direct[direct.index("    if(len>wire::Max)"):direct.index("    stage=0;")]
main = (root / "main.cpp").read_text(encoding="utf8")
transfer = main[main.index("static bool transfer("):main.index('static bool usbAsSd=')]
source = r"""
#include <cassert>
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include <chrono>
#include <thread>
using Byte=unsigned char;
constexpr unsigned Build=13;
unsigned packet=32768, clockMs=0, tick=0;
bool corrupt=false;
unsigned draws=0, transferred=0, failAt=0;
static void DCFlushRange(void*,int){++draws;}
#include "ui.h"
namespace wire {
constexpr unsigned Max=4*1024*1024;
bool valid(Byte*,Byte*,unsigned n){return !corrupt && n+12==transferred;}
}
Byte reply[wire::Max+52],channel[32];
int stream;
int br_sslio_read_all(int*,Byte* dst,unsigned n){
    assert(dst==reply+20+transferred && n<=32768);
    if(failAt && transferred>=failAt) return -1;
    transferred+=n;
    return 0;
}
bool receiveBody(unsigned len,const char *msg="BWU2"){
    transferred=draws=0;
""" + body + r"""
    return true;
}
unsigned gettime(){clockMs+=tick;return clockMs;}
unsigned ticks_to_millisecs(unsigned t){return t;}
int net_write(int,Byte*,unsigned){assert(false);return -1;}
int net_read(int,Byte* p,unsigned n){
    assert(p==reply+transferred);
    if(n>packet) n=packet;
    assert(n<=32768);
    if(failAt && transferred>=failAt) return -1;
    transferred+=n;
    return n;
}
""" + transfer + r"""
static void exercise(unsigned seconds){
    using namespace std::chrono;
    auto start=steady_clock::now();
    auto end=start+std::chrono::seconds(seconds);
    unsigned rng=382711,cycles=0,completed=0,interrupted=0,frames=0;
    auto next=[&](){rng=rng*1664525u+1013904223u;return rng;};
    static unsigned guarded[720*576/2+2];
    ui::target=guarded+1;
    for(auto &g:ui::custom) {
        g[0]=1+next()%25;
        for(int i=1;i<=750;++i) g[i]=next()>>24;
    }
    do {
        unsigned widths[]={640,704,720},heights[]={480,528,576};
        ui::stride=widths[cycles%3];ui::height=heights[(cycles/3)%3];
        int words=ui::stride*ui::height/2;
        guarded[0]=guarded[words+1]=0x76543210;
        ui::themed=(cycles%2)==0;
        ui::details=false;
        ui::allowDetails=false;
        packet=1+next()%8192;
        unsigned size=64+next()%(wire::Max-64);
        transferred=draws=failAt=clockMs=tick=0;
        corrupt=false;
        switch(cycles%6){
        case 0: break;
        case 1: failAt=1+next()%(size/2);packet=1+next()%(size/4);break;
        case 2: tick=16000;packet=1+next()%(size/2);break;
        case 3: corrupt=true;break;
        case 4: failAt=32768;size=32769+next()%64000;break;
        case 5: break;
        }
        bool pc=cycles%6<3;
        bool ok=pc?transfer(1,reply,size,false,true):receiveBody(size,"BWG3");
        assert(ok==(cycles%6==0 || cycles%6==5));
        assert(draws<=21 && ui::percent==-1);
        if(ok) ++completed; else ++interrupted;
        ui::details=(cycles%3)==0;
        ui::allowDetails=true;
        ui::draw("Download status and device details",true);
        assert(guarded[0]==0x76543210 && guarded[words+1]==0x76543210);
        frames+=draws;
        ++cycles;
        if(seconds && cycles%120==0){
            printf("elapsed=%llds cases=%u completed=%u rejected=%u frames=%u\n",
                (long long)duration_cast<std::chrono::seconds>(steady_clock::now()-start).count(),
                cycles,completed,interrupted,frames);
            fflush(stdout);
        }
        if(seconds) std::this_thread::sleep_for(milliseconds(500));
    } while(seconds?steady_clock::now()<end:cycles<18);
    printf("PASS cases=%u completed=%u rejected=%u frames=%u\n",cycles,completed,interrupted,frames);
}
int main(int argc,char** argv){
    static unsigned frame[640*480/2];
    ui::target=frame; ui::stride=640; ui::height=480;
    assert(!ui::usbAutoMiss && !ui::refresh && !ui::verified && !ui::diag[0] && !*ui::autoInfo);
    ui::nav.visible=true;
    unsigned layouts=0;
    for(unsigned mask=0;mask<8;++mask) {
        ui::nav.enabled[ui::Play]=mask&1;
        ui::nav.enabled[ui::SignIn]=mask&2;
        ui::nav.enabled[ui::Sources]=mask&4;
        ui::nav.enabled[ui::More]=true;
        for(int focus=ui::Play;focus<=ui::More;++focus) {
            if(!ui::nav.enabled[focus]) continue;
            ui::nav.focus=focus;
            ui::draw("Review game files",true);
            assert(ui::gray[120][100]==(focus==ui::Play?ui::Mint+26:ui::Panel+8));
            const bool sign=ui::nav.enabled[ui::SignIn];
            int y=sign?230:242;
            for(int i=ui::SignIn;i<=ui::More;++i) if(ui::nav.enabled[i]) {
                assert(ui::gray[y][100]==(i==focus?ui::Mint+25:ui::Panel+1));
                y+=sign?48:52;
            }
            ++layouts;
        }
    }
    ui::nav.advanced=true;
    for(unsigned mask=1;mask<(1u<<(ui::PageCount-ui::Summary));++mask) {
        int rows=0;
        for(int i=ui::Summary;i<ui::PageCount;++i) {
            ui::nav.enabled[i]=(mask>>(i-ui::Summary))&1;
            rows+=ui::nav.enabled[i];
        }
        for(int focus=ui::Summary;focus<ui::PageCount;++focus) if(ui::nav.enabled[focus]) {
            ui::nav.focus=focus;
            ui::draw("Review game files",true);
            int y=135;
            for(int i=ui::Summary;i<ui::PageCount;++i) if(ui::nav.enabled[i]) {
                assert(ui::gray[y][100]==(i==focus?ui::Mint:ui::Panel));
                y+=rows>6?36:39;
            }
            ++layouts;
        }
    }
    printf("PASS %u menu layouts and focus positions\n",layouts);
    ui::nav={}; draws=0;
    ui::note(false,"Online");
    unsigned last=0;
    ui::progress(0,1024,last);
    assert(!last && draws==1 && ui::gray[238][98]==ui::Panel+6);
    ui::progress(512,1024,last);
    assert(last==50 && draws==2 && ui::gray[238][319]==ui::Mint+14 && ui::gray[238][320]==ui::Panel+6);
    ui::progress(1024,1024,last);
    assert(last==100 && draws==3 && ui::gray[238][545]==ui::Mint+14);
    ui::progress(33,0,last); ui::progress(33,32,last);
    assert(draws==3 && !ui::download && ui::percent==-1);
    ui::installScreen();
    assert(!ui::installing && ui::percent==-1 && ui::gray[238][545]==ui::Mint+14);
    assert(receiveBody(0) && !draws);
    assert(!receiveBody(wire::Max+1) && !transferred);
    assert(receiveBody(32768) && transferred==32800 && draws==3);
    assert(receiveBody(wire::Max,"BWG3") && draws>1 && draws<=21);
    assert(receiveBody(1024,"BWM1") && !draws);
    failAt=32768;
    assert(!receiveBody(80000) && transferred==32768 && ui::percent==-1);
    transferred=draws=0;
    assert(!transfer(1,reply,80000,false,true) && draws==2 && ui::percent==-1);
    transferred=draws=failAt=0;
    assert(transfer(1,reply,80000,false,true) && transferred==80000 && draws==4);
    transferred=draws=0; tick=1000; packet=32768;
    assert(transfer(1,reply,wire::Max,false,true) && transferred==wire::Max);
    tick=0;
    ui::allowDetails=ui::details=true;
    ui::draw("Auto",true);
    assert(ui::gray[365][200]!=ui::Mint);
    exercise(argc>1?unsigned(atoi(argv[1])):0);
}
"""
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--compiler",nargs="+",default=["g++"])
parser.add_argument("--atlas",type=Path,help="Optional generated build/ui_data.h for a local display test")
parser.add_argument("--seconds",type=int,default=0,help="Run paced transfers for this long (0 for a short regression)")
args = parser.parse_args()
if not 0<=args.seconds<=3600:
    parser.error("--seconds must be between 0 and 3600")
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    (d/"build").mkdir()
    atlas=d/"build/ui_data.h"
    if args.atlas:
        atlas.write_bytes(args.atlas.read_bytes())
    else:
        atlas.write_text("unsigned char glyphs[190][751]={},pixels[96*96*4]={};",encoding="utf8")
    for name in ("ui.h","navigation.h"):
        (d/name).write_bytes((root/name).read_bytes())
    (d/"download.cpp").write_text(source,encoding="utf8")
    subprocess.run([*args.compiler,"-std=c++17","-O2","-Wall","-Werror","download.cpp",
                    "-o","download.exe"],check=True,cwd=d)
    subprocess.run([str(d/"download.exe"),str(args.seconds)],check=True,cwd=d)
print("Download and framebuffer tests passed with simulated I/O.")
