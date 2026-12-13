"""Run isolated host tests on the actual check screen with stub buttons and transport."""
import argparse
import subprocess
import tempfile
from pathlib import Path

src=Path(__file__).with_name("main.cpp").read_text(encoding="utf8")
cloud=src[src.index("static void linkError("):src.index("static bool sendDiagnostic(")]
screen=src[src.index("static bool checkScreen("):src.index("int main()")]
stubs=r"""
#include <stdio.h>
#include <string.h>
#include <assert.h>
using Byte=unsigned char;
unsigned Build=10,mode=0,buttons[6],indexKey=0,reports=0,lan=0;
const char *menuIssue=nullptr,*sdHint=nullptr;
bool offerSd=false;
Byte reply[64]={},channel[32]={};
namespace bench { struct Metrics {unsigned count=120,savePeak=0,loadPeak=0,failures=0;}; }
namespace media { enum { None }; int sdState=0; }
namespace ui {
""" + (lambda ui:ui[ui.index("enum PageId"):ui.index("static int percent")])(
    Path(__file__).with_name("ui.h").read_text(encoding="utf8")) + r"""

bool details,allowDetails,verified,usbAutoMiss,refresh,restart,consent=true;
char game[100],pc[100],sources[96],report[96];
const char *context,*controls,*guardHint,*autoInfo="Auto";
const char *action;
void draw(const char* text,bool=false){action=text;}
void note(bool g,const char *s){snprintf(g?game:pc,100,"%s",s);}
}
namespace guard {
const char *app="app",*backup="backup",*fixed="";
bool stock(){return true;} bool absent(const char* p){return p==backup || mode==6;}
bool install(){assert(mode==8);return false;} bool recover(){return mode==5;}
}
namespace sdlaunch {int writes=0;bool install(){assert(mode==7);++writes;return true;}}
namespace repair {
struct Plan {const char *reason=nullptr,*blocked=nullptr; unsigned missing=0,bytes=512;bool ready(){return missing>0;}};
Plan inspect(bool){Plan p;p.missing=1;return p;} const char *run(Plan){assert(false);return "";}
}
namespace wire {unsigned load(Byte *p){return *p;}}
namespace direct {
int stage=4;
bool pull(bool game,unsigned){
    reply[4]=game?3:10;
    reply[16]=(!game && (mode==2 || mode==9))||(game && mode==3);
    return mode!=1 && !(game && mode==4);
}
}
const char* updateIssue=nullptr;
bool apply(unsigned,Byte*){if(mode==9){updateIssue="Backup exists."; return false;} return true;}
bool compatible(){return true;}
bool exists(const char*){return false;}
bool matches(const char*,const char*){return true;}
bool writeExact(const char*,const Byte*,unsigned){assert(false);return false;}
bool installGame(unsigned,unsigned){return false;}
unsigned gameVersion(){return 3;}
namespace playtrace {
bool active=false;
bool enabled(){return active;}
bool toggle(){active=!active;return true;}
void upload(){}
}
namespace usbprobe {
struct Baseline {};
bool baseline(Baseline&){return true;}
bool eligible=false;
int installs=0;
bool ready(){return installs>0;}
bool arm(){++installs;return true;}
void collect(){} void disarm(){}
}
namespace playcheck {
const char *archived=guard::backup;
enum Action {None,RestoreLoader,RestoreOriginal};
struct Result {Action action=None; const char* issue=nullptr;};
int restores=0;
bool restore(Action a){assert(mode==11 && a==RestoreLoader); ++restores; return true;}
}
playcheck::Result play;
void findMedia(){
    ui::sources[0]=1; offerSd=mode==7; usbprobe::eligible=mode==13;
    if(mode==10 || mode==11) play.issue="loader.dol missing";
    if(mode==11) play.action=playcheck::RestoreLoader;
    if(mode==12) play.action=playcheck::RestoreOriginal;
}
const char *checkMenus(){return nullptr;}
void syncLab(const bench::Metrics&,bool=false){++lan;}
void sendDiagnostic(const bench::Metrics&,unsigned){++reports;}
enum {WPAD_BUTTON_UP=128, WPAD_BUTTON_DOWN=256, PAD_BUTTON_UP=128,PAD_BUTTON_DOWN=256,WPAD_BUTTON_HOME=1,WPAD_BUTTON_MINUS=2,WPAD_BUTTON_PLUS=4,WPAD_BUTTON_A=8,
WPAD_BUTTON_B=16,WPAD_BUTTON_1=32,WPAD_BUTTON_2=64,PAD_BUTTON_START=1,
PAD_TRIGGER_L=2,PAD_TRIGGER_Z=4,PAD_BUTTON_A=8,PAD_BUTTON_B=16,PAD_BUTTON_X=32,PAD_BUTTON_Y=64};
void VIDEO_WaitVSync(){} void WPAD_ScanPads(){} void PAD_ScanPads(){}
unsigned WPAD_ButtonsDown(int){assert(indexKey<6);return (buttons[indexKey]&255) | ((buttons[indexKey]>>8)&256);}
unsigned PAD_ButtonsDown(int){unsigned k=buttons[indexKey++];return ((k>>8)&255)|((k>>9)&768);}
"""
tests=r"""
static bool run(unsigned state,unsigned a,unsigned b=1,unsigned c=1,bool first=false){
    mode=state;indexKey=0;buttons[0]=a;buttons[1]=b;buttons[2]=c;buttons[3]=1;
    ui::restart=false;
    return checkScreen(true,{},first);
}
int main(){
    assert(run(0,2,1,1,true) && reports==1 && strstr(ui::pc,"current"));
    assert(run(1,2<<8) && ui::verified && strstr(ui::pc,"unavailable"));
    assert(run(4,2) && ui::verified && strstr(ui::pc,"offline"));
    assert(!run(3,1) && strstr(ui::pc,"failed") && ui::verified);
    assert(!run(2,2) && ui::restart && !ui::refresh);
    assert(!run(0,4,2)); // launcher confirmation
    assert(!run(0,16,2)); // report settings
    assert(!run(0,64,2)); // repair confirmation
    assert(run(0,64,16,2)); // after cancellation
    assert(run(0,32,16,2) && !ui::details);
    assert(run(0,32<<8,16<<8,2<<8) && !ui::details);
    assert(!run(0,32,8,1) && ui::details);
    assert(!run(0,32,2,1) && ui::details);
    assert(!run(0,32,32,1) && !ui::details);
    assert(run(0,4,8|16,2)); // B wins over A in launcher confirmation
    assert(run(0,64,8|(16<<8),2)); // mixed controllers cancel menu repair
    assert(run(7,8|16,16,2)); // no SD install
    assert(run(0,16,8|16,2)); // no report opt-in
    assert(!run(2,16,8) && !strstr(ui::controls,"Reports"));
    assert(!run(0,4,1) && strstr(ui::controls,"Cancel") && strstr(ui::action,"Back up"));
    assert(!run(0,16,1) && strstr(ui::controls,"Back"));
    assert(!run(0,64,1) && strstr(ui::controls,"Cancel"));
    indexKey=0;buttons[0]=1;
    assert(!checkScreen(false,{},false) && !strstr(ui::controls,"Reports") && strstr(ui::action,"SD"));
    assert(reports==1 && lan==0);
    assert(!run(5,1,1,1,true) && strstr(ui::guardHint,"restored"));
    assert(!run(6,1) && strstr(ui::guardHint,"missing") && strstr(ui::action,"before Play"));
    assert(!run(8,4,8,1) && strstr(ui::action,"before Play"));
    assert(!run(9,1) && strstr(ui::action,"update error"));
    assert(!run(10,1) && strstr(ui::guardHint,"loader.dol") && strstr(ui::action,"Game info"));
    assert(!run(10,32,8,1) && ui::details);
    assert(!run(11,32,8,8|16) && !playcheck::restores);
    assert(!run(12,32<<8,8<<8,1) && strstr(ui::action,"Back up") && !playcheck::restores);
    assert(!run(11,32,8,8) && playcheck::restores==1 && !ui::refresh && !ui::allowDetails);
    assert(!run(0,16,64|16) && !playtrace::active);
    assert(!run(0,16,64) && playtrace::active);
    assert(!run(0,16<<8,64<<8) && !playtrace::active);
    assert(!usbprobe::installs);
    assert(!run(13,16,64) && usbprobe::installs==1 && strstr(ui::action,"USB Test"));
    assert(!run(13,16,64) && !playtrace::active && usbprobe::installs==1);
    assert(!run(0,8,1) && ui::details);
    assert(run(0,1<<16,8,1));
    assert(run(0,1<<17,8<<8));
    assert(!run(0,128,1<<18,8) && indexKey==3);
    assert(!run(0,128,8,1) && indexKey==2);
    assert(!sdlaunch::writes);
    assert(!run(7,128,128,8) && sdlaunch::writes==1 && strstr(ui::action,"SD Test"));
    assert(!run(7,8,1) && ui::details && sdlaunch::writes==1);
    assert(!run(0,128<<8,8<<8) && indexKey==2);
    assert(!run(0,32,4) && strstr(ui::controls,"Cancel"));
    assert(!run(0,128,16,1) && ui::nav.focus==ui::Summary);
    assert(!run(0,128,128,8) && strstr(ui::action,"Restore"));
    assert(!run(0,1<<16,1<<16,8) && strstr(ui::controls,"Back"));
    assert(!run(0,16,1<<16,8) && playtrace::active);
    assert(!run(0,16<<8,1<<17,8<<8) && !playtrace::active);
    unsigned before=reports;
    assert(!run(0,16,128,8) && reports==before+1);
    assert(!run(0,(1<<16)|8,1) && !ui::details);
    assert(!run(0,1) && !updateIssue && strstr(ui::action,"Launcher"));
}
"""
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--compiler",nargs="+",default=["g++"])
args=parser.parse_args()
with tempfile.TemporaryDirectory() as d:
    host=Path(d)/"screen.cpp"
    exe=Path(d)/"screen.exe"
    host.write_text(stubs+cloud+screen+tests,encoding="utf8")
    subprocess.run([*args.compiler,"-std=c++17","-Wall","-Werror",str(host),"-o",str(exe)],check=True,cwd=d)
    subprocess.run([str(exe)],check=True,cwd=d)
print("Update screen and input tests passed with simulated I/O.")
