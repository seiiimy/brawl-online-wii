"""Exercise the actual Play handler and BootHomebrew without running a DOL."""
import argparse
import ast
from pathlib import Path
import runpy
import subprocess
import tempfile

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("source",type=Path,help="Pinned guarded Launcher/source/main.cpp")
parser.add_argument("overlay",type=Path,help="Guarded Graphics directory or overlay from prepare.py")
parser.add_argument("--compiler",nargs="+",default=["g++"])
args=parser.parse_args()
root=Path(__file__).resolve().parent
prepare=runpy.run_path(str(root/"prepare_play.py"))
original=prepare["read_guarded"](args.source)
menu=(args.overlay/"MainMenuScene.cpp").read_text(encoding="utf8")
stubs=next(ast.literal_eval(n.value) for n in ast.parse((root/"test_shell.py").read_text(encoding="utf8")).body
           if isinstance(n,ast.Assign) and n.targets[0].id=="stubs")
buttons=menu[menu.index("void CMainMenuScene::HandleInputs"):menu.index("void CMainMenuScene::Draw()")]
buttons=buttons.replace('#include "OnlineShell.h"','')
def part(a,b):
    i=main.index(a)
    return main[i:main.index(b,i)]
prelude=r"""
#include <cstring>
#include <dirent.h>
#include <sys/stat.h>
using u8=unsigned char;
constexpr int ISFS_MAXPATH=64,ARGV_MAGIC=1,SYS_RETURNTOMENU=1,SYS_SHUTDOWN=2;
struct HostArgs {int argvMagic,argc,length;char* commandLine;char** argv;char** endARGV;};
static unsigned char ARGS_ADDR[8192],EXECUTE_ADDR[4096],BOOTER_ADDR[32],app_booter_bin[8];
constexpr size_t app_booter_bin_size=8;
bool debugToFile=false,useDefaultTextures=true,useFonts=false,useVideo=true,useWiiPads=true;
bool IsDolphin(){return false;}
int reloadResult,shutdownCount,afterShutdown,entryCount,reloads,resetTo,shortRead;
bool sdClosed,usbClosed;
void SDCard_deInit(){sdClosed=true;}
void USBDevice_deInit(){usbClosed=true;}
void WPAD_Flush(int){if(shutdownCount)++afterShutdown;}
void WPAD_Disconnect(int){if(shutdownCount)++afterShutdown;}
void WPAD_Shutdown(){++shutdownCount;}
int textureReleases;
void unloadTextures(){++textureReleases;}
void DeinitFreeType(){}
void StopGX(){}
void DCFlushRange(void*,unsigned){}
void ICInvalidateRange(void*,unsigned){}
void SYS_ResetSystem(int r,int,int){resetTo=r;}
int IOS_GetVersion(){return reloadResult==-2?0:58;}
int IOS_ReloadIOS(int n){assert(n==58 && sdClosed && usbClosed);++reloads;return reloadResult;}
void (*__exception_closeall)()=nullptr;
#define _CPU_ISR_Disable(x) ((x)=0)
#define _CPU_ISR_Restore(x) ((void)(x))
using entrypoint=void(*)();
void fakeEntry(){assert(resetTo==SYS_SHUTDOWN && sdClosed && usbClosed);++entryCount;}
size_t readFixture(void* b,size_t width,size_t n,FILE* f){
    assert(n<=sizeof EXECUTE_ADDR);
    return fread(b,width,shortRead?n-1:n,f);
}
"""
tests=r"""
static int runs;
static void file(const char *path,int n){
    FILE* f=fopen(path,"wb");assert(f);
    for(int i=0;i<n;i++)assert(fputc(0,f)==0);
    assert(!fclose(f));
}
static void run(bool remote,int method,const char* expected,int len=512,bool cut=false,int ios=0,bool autoBoot=false){
    ++runs;
    CMainMenuScene menu;
    menu.HandleInputs(remote?0:PAD_BUTTON_A,0,0,0,0,remote?WPAD_BUTTON_A:0,false,false);
    assert(menu.m_eNextScreen==SCENE_LAUNCHTITLE);
    loadMethod=method;debugToFile=true;
    char path[]="sd/apps/project+/boot.dol";
    char* argv[]={path,nullptr};
    arg_init();arg_add(path);
    strcpy(codesBasePath,"sd/Project+");
    const char* loaderPath="sd/apps/project+/loader.dol";
    if(len>=0)file(loaderPath,len);else remove(loaderPath);
    shortRead=cut;reloadResult=ios;
    textureReleases=shutdownCount=afterShutdown=entryCount=reloads=resetTo=0;
    sdClosed=usbClosed=false;
    int eNextScene=menu.m_eNextScreen;
    (void)eNextScene;
    if(autoBoot){
        // AUTO_SHUTDOWN
    } else {
        // MENU_SHUTDOWN
    }
    int rc=BootHomebrew(argv);
    assert(!strcmp(customDolPath,loaderPath));
    if(isCandidate) assert(textureReleases==(autoBoot?0:1));
    if(len<=0 || cut || (isCandidate && len<=256)){
        assert(!entryCount && !reloads && rc==-1 && resetTo==SYS_RETURNTOMENU);
        return;
    }
    bool usb=method==LOAD_USB || (method==LOAD_AUTO && strcmp(expected,"-sdmode=1"));
    if(isCandidate && !usb) assert(!reloads);
    if(isCandidate && usb && ios<0){
        assert(reloads==(ios==-2?0:1) && !entryCount && rc==-1 && resetTo==SYS_RETURNTOMENU);
        return;
    }
    assert(reloads==int(!isCandidate || usb));
    assert(!rc && entryCount==1);
    vector<string> received;
    const char *cursor=args.commandLine;
    for(int n=0;n<args.argc;n++) {
        received.emplace_back(cursor);
        cursor+=strlen(cursor)+1;
    }
    assert(*cursor==0);
    assert((received==vector<string>{path,expected,"-codespath=sd/Project+","-debug=1"}));
    assert(shutdownCount==(isCandidate?1:2) && afterShutdown==(isCandidate?0:2));
    if(ios<0 && !isCandidate)printf("OBSERVED reload=%d handoff=%d\n",ios,entryCount);
}
int main(){
    file("sd/Project+/RSBE01.gct",1);
    for(bool remote:{false,true}){
        run(remote,LOAD_USB,"RSBE01");
        run(remote,LOAD_USB,"RSBE01",512,false,0,true);
        run(remote,LOAD_DISC,"-sdmode=1");
        run(remote,LOAD_AUTO,"-sdmode=1");
        if(isCandidate) {
            run(remote,LOAD_DISC,"-sdmode=1",512,false,-1);
            run(remote,LOAD_AUTO,"-sdmode=1",512,false,-2);
        }
        file("usb/wbfs/RSBE01.wbfs",1);
        if(isCandidate) run(remote,LOAD_AUTO,"RSBE01",512,false,-1);
        run(remote,LOAD_AUTO,"RSBE01");
        remove("usb/wbfs/RSBE01.wbfs");
        file("sd/Project+/RSBP01.gct",1);
        run(remote,LOAD_USB,"RSBP01");
        remove("sd/Project+/RSBP01.gct");
        run(remote,LOAD_USB,"",-1);
        run(remote,LOAD_USB,"",0);
        run(remote,LOAD_USB,"",512,true);
        run(remote,LOAD_USB,"RSBE01",512,false,-1);
        run(remote,LOAD_USB,"RSBE01",128);
        run(remote,LOAD_USB,"RSBE01",256);
        file("sd/Project+/RSBJ01.gct",1);
        run(remote,LOAD_USB,"RSBJ01");
        remove("sd/Project+/RSBJ01.gct");
        file("sd/Project+/RSBK01.gct",1);
        run(remote,LOAD_USB,"RSBK01");
        remove("sd/Project+/RSBK01.gct");
        if(isCandidate){
            run(remote,LOAD_USB,"",-1,false,0,true);
            run(remote,LOAD_USB,"RSBE01",257);
            run(remote,LOAD_USB,"RSBE01",512,false,-2);
        }
    }
    printf("%s cases=%d\n",isCandidate?"CANDIDATE":"BASELINE",runs);
}
"""
stubs=stubs.replace("inline void DCFlushRange(","inline void logoFlush(")
for isCandidate,main in [(False,original),(True,prepare["candidate"](original))]:
    auto=part("if (autoBoot)","    BootHomebrew(argv);")
    early="WPAD_Shutdown();" if "WPAD_Shutdown();" in auto else ""
    support=part("#define MAX_CMDLINE","void load_meta(")+part("static const char* PickGameID()", "static GraphicsScene")+part("static bool IsUSBMounted()", "static u8 *homebrewbuffer")
    # Windows paths and host ABI only. Keep the source's argument builder and branches.
    support=support.replace("struct __argv","struct HostArgs").replace("usb:/wbfs/","usb/wbfs/")
    support=support.replace("arg_addl(char *","arg_addl(const char *").replace("arg_add(char *","arg_add(const char *")
    boot=part("static inline bool IsDollZ","int main(int argc")
    boot=boot.replace("struct __argv","struct HostArgs").replace("(entrypoint)BOOTER_ADDR","fakeEntry").replace("fread(EXECUTE_ADDR","readFixture(EXECUTE_ADDR")
    shutdown=main[main.rindex("    if (useWiiPads"):main.rindex("    if (g_networkStarted)")]
    src=stubs.replace('char codesBasePath[]="sd";','')+buttons+("constexpr bool isCandidate=true;" if isCandidate else "constexpr bool isCandidate=false;")+prelude+support+boot+tests.replace("// MENU_SHUTDOWN",shutdown).replace("// AUTO_SHUTDOWN",early)
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        for p in ["sd/apps/project+","sd/Project+","usb/wbfs"]:
            (d/p).mkdir(parents=True)
        (d/"play.cpp").write_text(src,encoding="utf8")
        subprocess.run([*args.compiler,"-std=c++17","play.cpp","-o","play.exe"],cwd=d,check=True)
        subprocess.run([str(d/"play.exe")],cwd=d,check=True)
