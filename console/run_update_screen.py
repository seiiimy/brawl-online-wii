"""Run isolated host tests on the actual check screen with stub buttons and transport."""
import argparse
import subprocess
import tempfile
from pathlib import Path

src=Path(__file__).with_name("main.cpp").read_text(encoding="utf8")
cloud=src[src.index("static void linkError("):src.index("static Byte gameTicket[")]
screen=src[src.index("static bool checkScreen("):src.index("int main(")]
stubs=r"""
#include <stdio.h>
#include <string.h>
#include <assert.h>
#include <initializer_list>
using Byte=unsigned char;
unsigned Build=10,mode=0,buttons[164],indexKey=0,reports=0,lan=0;
const char *menuIssue=nullptr,*sdHint=nullptr;
bool offerSd=false,offerUsb=false;
Byte reply[64]={},channel[32]={};
namespace bench { struct Metrics {unsigned count=120,savePeak=0,loadPeak=0,failures=0;}; }
namespace media { enum { None }; int sdState=0; }
""" + Path(__file__).with_name("navigation.h").read_text(encoding="utf8").replace("#pragma once","") + r"""
namespace ui {
Navigation nav;
bool choosing=false;
int sourceRow=0;
const char *imageChoice="",*packChoice="";

bool details,allowDetails,verified,usbAutoMiss,refresh,restart,consent=true;
char game[100],pc[100],sources[96],report[96],startInfo[100],linked[72]="Linked TEST#1";
const char *boot,*loader,*savedMethod,*context,*controls,*guardHint,*autoInfo="Auto";
const char *action;
void draw(const char* text,bool=false){action=text;}
void note(bool g,const char *s){snprintf(g?game:pc,100,"%s",s);}
}
namespace guard {
const char *app="app",*backup="backup",*fixed="";
bool stock(){return true;} bool absent(const char* p){return p==backup || mode==6 || mode==15;}
bool install(){assert(mode==8);return false;} bool recover(){return mode==5;}
}
namespace sdlaunch {int writes=0,usbWrites=0;bool install(bool usb=false){if(usb){assert(mode==13);++usbWrites;return true;}assert(mode==7);++writes;return true;}}
namespace repair {
struct Plan {const char *reason=nullptr,*blocked=nullptr; unsigned missing=0,bytes=512;bool ready(){return missing>0;}};
Plan inspect(bool){Plan p;p.missing=1;return p;} const char *run(Plan){assert(false);return "";}
}
namespace wire {unsigned load(Byte *p){return *p;}}
namespace direct {
int stage=4;
bool pull(bool game,unsigned floor){
    if(!game) assert(floor==(mode==16?Build-1:Build));
    reply[4]=game?3:10;
    reply[16]=(!game && (mode==2 || mode==9))||(game && mode==3);
    return mode!=1 && !(game && mode==4);
}
}
const char* updateIssue=nullptr;
bool folderCurrent(){return mode!=16;}
bool apply(unsigned,Byte*,unsigned=0){if(mode==9){updateIssue="Backup exists."; return false;} return true;}
bool compatible(){return true;}
bool upgradeUsbGct(){return false;}   // v31: USB-only GCT swap (device files)
bool restoreUsbGct(){return false;}   // v36: USB-only GCT restore (device files)
bool exists(const char*){return false;}
bool matches(const char*,const char*){return true;}
bool writeExact(const char*,const Byte*,unsigned){assert(false);return false;}
bool installGame(unsigned,unsigned){return false;}
unsigned gameVersion(){return 3;}
namespace playcheck {
const char *archived=guard::backup;
enum Action {None,RestoreLoader,RestoreOriginal};
struct Result {Action action=None; const char* issue=nullptr;};
int restores=0;
bool restore(Action a){assert(mode==11 && a==RestoreLoader); ++restores; return true;}
}
playcheck::Result play;
struct { bool stillReadable() const { return true; } } usbInfo,sdInfo;   // v28: USB image recheck on A
bool usbAsSd=false,activeVerified=false,usingActive=true;
bool bundled(){return mode==15;}
namespace usbapps { struct List { void scan(const char*){} const char *show(int){return "USB";} }; }
namespace sources {
struct Pair {int image=0,pack=0;};
const char *name(int x){return x?"USB":"Auto";}
int turn(int x,bool right,bool pack){return (x+(right?1:3))%(pack?3:4);}
}
sources::Pair chosen;
namespace sources { bool save(Pair p){chosen=p;return true;} }
namespace start {
struct Plan {bool imageSD=false;const char *issue="Not checked"; char loader[48]="sd:/apps/project+/loader.dol",game[16]="-sdmode=1";};
Plan plan; int boots=0;
int relaunches=0;
void boot(const char *self=nullptr){if(self){assert(!strcmp(self,"sd:/apps/brawl-wii-check/boot.dol"));++relaunches;return;}assert(mode==14 && !plan.issue);++boots;}
}
namespace signinboot { enum : unsigned { Choose=1,Phone=2,OnWii=3 }; }
namespace signin {   // signin.h: the sign-in screens, stubbed
enum Screen { Choose, Keyboard, Pc, Done };
const char* drive=nullptr; bool linked=false,result=false; int runs=0,signOuts=0; Screen last=Done;
bool run(Screen s){++runs; last=s; if(result) linked=true; return result;}
bool confirmSignOut(){++signOuts; linked=false; return true;}
}
unsigned bootRequest=0;
void readAccount(const char*){}
void findMedia(){
    ui::sources[0]=1; offerSd=mode==7; offerUsb=mode==13;
    if(mode==10 || mode==11) play.issue="loader.dol missing";
    if(mode==11) play.action=playcheck::RestoreLoader;
    if(mode==12) play.action=playcheck::RestoreOriginal;
    start::plan.issue=mode==14?nullptr:"Project+ loader.dol not found on SD or USB";
}
const char *checkMenus(){return nullptr;}
void syncLab(const bench::Metrics&,bool=false){++lan;}
void sendDiagnostic(const bench::Metrics&,unsigned){++reports;}
enum {WPAD_BUTTON_LEFT=512,WPAD_BUTTON_RIGHT=1024,PAD_BUTTON_LEFT=512,PAD_BUTTON_RIGHT=1024,WPAD_BUTTON_UP=128, WPAD_BUTTON_DOWN=256, PAD_BUTTON_UP=128,PAD_BUTTON_DOWN=256,WPAD_BUTTON_HOME=1,WPAD_BUTTON_MINUS=2,WPAD_BUTTON_PLUS=4,WPAD_BUTTON_A=8,
WPAD_BUTTON_B=16,WPAD_BUTTON_1=32,WPAD_BUTTON_2=64,PAD_BUTTON_START=1,
PAD_TRIGGER_L=2,PAD_TRIGGER_Z=4,PAD_BUTTON_A=8,PAD_BUTTON_B=16,PAD_BUTTON_X=32,PAD_BUTTON_Y=64};
void VIDEO_WaitVSync(){} void WPAD_ScanPads(){} void PAD_ScanPads(){}
unsigned held=0;
unsigned WPAD_ButtonsHeld(int){return held;}
unsigned PAD_ButtonsHeld(int){return 0;}
unsigned WPAD_ButtonsDown(int){assert(indexKey<164);return (buttons[indexKey]&255) | ((buttons[indexKey]>>8)&256);}
unsigned PAD_ButtonsDown(int){unsigned k=buttons[indexKey++];return ((k>>8)&255)|((k>>9)&768);}
"""
tests=r"""
static bool run(unsigned state,unsigned a,unsigned b=1,unsigned c=1,bool first=false){
    mode=state;indexKey=0;buttons[0]=a;buttons[1]=b;buttons[2]=c;buttons[3]=1;
    ui::restart=false;
    return checkScreen(true,{},first);
}
static bool sequence(unsigned state,std::initializer_list<unsigned> keys) {
    mode=state;indexKey=0;
    assert(keys.size()<20);
    unsigned i=0;
    for(auto key:keys) buttons[i++]=key;
    buttons[i]=1;
    ui::restart=false;
    return checkScreen(true,{},false);
}
int main(){
    constexpr unsigned D=1u<<16,U=128,A=8,B=16,GA=8<<8,GU=128<<8,GD=1u<<17;
    // With Play disabled the home screen starts on Sources. Down, A opens Options.
    assert(run(0,2,1,1,true) && reports==1 && strstr(ui::pc,"current"));
    assert(run(1,2<<8) && ui::verified && strstr(ui::pc,"unavailable"));
    assert(run(4,2) && ui::verified && strstr(ui::pc,"offline"));
    assert(!run(3,1) && strstr(ui::pc,"failed") && ui::verified);
    assert(!run(2,2) && ui::restart && !ui::refresh && start::relaunches==1); // v30: restarts itself after a self-update
    assert(run(0,4,2)); // Check 19: + / Z no longer opens the launcher swap
    assert(!sequence(0,{D,A,D,D,A,2})); // report settings
    assert(!run(0,64,2)); // repair confirmation
    assert(run(0,64,16,2)); // after cancellation
    assert(run(0,32,16,2) && !ui::details);
    assert(run(0,32<<8,16<<8,2<<8) && !ui::details);
    assert(!run(0,32,8,1) && ui::details);
    assert(!run(0,32,2,1) && ui::details);
    assert(!run(0,32,32,1) && !ui::details);
    assert(run(0,64,8|(16<<8),2)); // mixed controllers cancel menu repair
    assert(run(7,8|16,16,2)); // no SD install
    assert(run(0,16,8|16,2)); // no report opt-in
    assert(!run(2,16,8) && !strstr(ui::controls,"Reports"));
    assert(!run(0,4,1) && !strstr(ui::action,"Back up"));
    assert(!sequence(0,{D,A,D,D,A}) && strstr(ui::controls,"Back"));
    assert(!run(0,64,1) && strstr(ui::controls,"Cancel"));
    indexKey=0;buttons[0]=1;
    assert(!checkScreen(false,{},false) && !strstr(ui::controls,"Reports") && strstr(ui::action,"SD"));
    assert(reports==1 && lan==0);
    assert(!run(5,1,1,1,true) && strstr(ui::guardHint,"restored"));
    assert(!run(6,1) && strstr(ui::guardHint,"apps/project+") && strstr(ui::action,"loader.dol"));
    assert(!run(16,1) && !updateIssue); // mismatched folder requests repair from Build-1
    assert(!run(15,1) && (!ui::guardHint || !strstr(ui::guardHint,"apps/project+")));
    assert(!run(8,4,8,1) && !strstr(ui::action,"Back up")); // guard::install is never reached
    assert(!run(9,1) && strstr(ui::action,"update error"));
    assert(!run(10,1) && strstr(ui::guardHint,"loader.dol") && strstr(ui::action,"Game info"));
    assert(!run(10,32,8,1) && ui::details);
    assert(!run(11,32,8,8|16) && !playcheck::restores);
    assert(!run(12,32<<8,8<<8,1) && strstr(ui::action,"Back up") && !playcheck::restores);
    assert(!run(11,32,8,8) && playcheck::restores==1 && !ui::refresh && !ui::allowDetails);
    assert(!run(0,A,1) && ui::choosing && !ui::details);
    assert(!sequence(0,{A,B}) && !ui::choosing && !start::boots);
    assert(!sequence(0,{A,A|B}) && !ui::choosing && !start::boots);
    assert(!sequence(0,{A,A}) && !ui::choosing && !start::boots);
    assert(!sequence(0,{D,A,A}) && ui::details);
    assert(sequence(0,{D,A,D,A}));
    assert(sequence(0,{GD,GA,GD,GA}));
    assert(!sequence(0,{U,A,U,A}) && indexKey==4); // Exit
    assert(!sequence(0,{GU,GA,GU,GA}) && indexKey==4);
    assert(!sdlaunch::writes);
    assert(!sequence(7,{D,A,U,U,A}) && sdlaunch::writes==1 && strstr(ui::action,"SD Test"));
    assert(!run(7,A,1) && ui::choosing && sdlaunch::writes==1);
    assert(!run(0,32,4) && ui::details);
    assert(!run(0,U,B,1) && ui::nav.focus==ui::Sources);
    assert(!sequence(0,{D,A,U,U,A}) && strstr(ui::action,"Restore"));
    assert(!sequence(0,{D,A,D,D,A}) && strstr(ui::controls,"Back"));
    assert(!sequence(13,{D,A,U,U,A}) && !sdlaunch::usbWrites);
    assert(!sequence(13,{D,A,U,U,A,A|B}) && !sdlaunch::usbWrites);
    assert(!sequence(13,{D,A,U,U,A,GA}) && sdlaunch::usbWrites==1 && strstr(ui::action,"Brawl USB Play"));
    unsigned before=reports;
    assert(!sequence(0,{D,A,D,D,A,D,A}) && reports==before+1);
    assert(!sequence(0,{GD,GA,GD,GD,GA,GD,GA}) && reports==before+2);
    assert(!sequence(0,{D,A,D,D,A,U,A}) && reports==before+3);
    assert(!run(0,(1<<16)|8,1) && !ui::details);
    assert(!run(0,1) && !updateIssue && strstr(ui::action,"loader.dol")); // Check 23: Start says why it is not offered
    // Check 23: Start is the first row when Project+ is ready; A runs it directly.
    assert(!run(14,1) && ui::nav.focus==ui::Play && strstr(ui::action,"Play"));
    assert(!run(14,1<<16,1) && ui::nav.focus==ui::Sources && !start::boots);
    assert(!run(14,8,1) && start::boots==1 && strstr(ui::action,"Start failed"));
    assert(!run(14,8<<8,1) && start::boots==2);
    assert(!run(14,128,16,1) && ui::nav.focus==ui::Play && !ui::nav.reports);
    for(unsigned k=0;k<5;++k) {
        mode=14; indexKey=0; memset(buttons,0,sizeof buttons); buttons[155]=1;
        held=k==1?B:0;
        if(k==2) buttons[119]=B;
        if(k==3) buttons[2]=D;
        int prior=start::boots;
        assert(!checkScreen(true,{},k!=4));
        assert(start::boots==prior+(k==0));
    }
    // Sign in without a PC: with the account's drive known and no account, the home screen opens on Sign in,
    // nothing starts by itself, and A opens the sign-in screens (signin::run).
    signin::drive="sd"; held=0; memset(buttons,0,sizeof buttons);
    int boots=start::boots;
    assert(!run(14,1,1,1,true) && ui::nav.focus==ui::SignIn && start::boots==boots && !signin::runs);
    assert(!run(14,A,1) && signin::runs==1 && signin::last==signin::Choose && !signin::linked && ui::nav.focus==ui::SignIn);
    assert(!run(14,GA,1) && signin::runs==2);
    assert(!run(14,D,A,1) && signin::runs==2 && start::boots==boots);           // Down leaves Sign in, A there is not a sign-in
    signin::result=true;
    assert(!run(14,A,1) && signin::runs==3 && signin::linked && ui::nav.focus==ui::Play && !ui::nav.enabled[ui::SignIn]);
    // Signed in: Options > Account signs out (Play, Sources, Options; in Options up twice from the first row is Account).
    assert(!sequence(14,{U,A,U,U,A}) && signin::signOuts==1 && !signin::linked && ui::nav.focus==ui::SignIn);
    // Not signed in: Options > Account signs in (Sign in, Sources, Options from the top).
    signin::result=false;
    boots=start::boots;
    assert(!sequence(14,{D,D,A,U,U,A}) && signin::runs==4 && signin::signOuts==1 && start::boots==boots);
    // The game's request (signin_boot.h): straight into the screen it asked for, once.
    bootRequest=signinboot::Phone;
    assert(!run(14,1,1,1,true) && signin::runs==5 && signin::last==signin::Keyboard && !bootRequest);
    bootRequest=signinboot::OnWii;
    assert(!run(14,1,1,1,true) && signin::runs==6 && signin::last==signin::Keyboard);
    signin::linked=true; bootRequest=signinboot::Phone;                         // already signed in: ignored
    assert(!run(14,1,1,1,true) && signin::runs==6 && !bootRequest);
    // Without the drive (Project+ not verified) no Sign in row and no Account option, as before.
    signin::drive=nullptr; signin::linked=false;
    assert(!run(14,1) && !ui::nav.enabled[ui::SignIn] && !ui::nav.enabled[ui::Account] && ui::nav.focus==ui::Play);
}
"""
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--compiler",nargs="+",default=["g++"])
args=parser.parse_args()
with tempfile.TemporaryDirectory() as d:
    host=Path(d)/"screen.cpp"
    exe=Path(d)/"screen.exe"
    host.write_text(Path(__file__).with_name("auto_play.h").read_text().replace("#pragma once","")+stubs+cloud+screen+tests,encoding="utf8")
    subprocess.run([*args.compiler,"-std=c++17","-Wall","-Werror",str(host),"-o",str(exe)],check=True,cwd=d)
    subprocess.run([str(exe)],check=True,cwd=d)
print("Update screen and input tests passed with simulated I/O.")
