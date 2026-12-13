"""Run the generated Draw methods on a host with mock GX and FreeType."""
import argparse
from pathlib import Path
import subprocess
import tempfile

stubs = r'''
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <cwchar>
#include <string>
#include <vector>
using namespace std;
struct GXColor {unsigned char r,g,b,a;};
enum {FTGX_JUSTIFY_LEFT=1,FTGX_ALIGN_MIDDLE=2,LOAD_AUTO=0,LOAD_DISC,LOAD_USB};
int width,height,loadMethod=0,boxes=0,labels=0;
bool trace=false;
void drawBox(float x,float y,float w,float h,int r,int g,int b,int){
    assert(x>=0 && y>=0 && w>0 && h>0 && x+w<=width && y+h<=height);
    ++boxes;
    if(trace) printf("R %d %d %d %d %02x%02x%02x\n",int(x),int(y),int(w),int(h),r,g,b);
}
struct FreeTypeGX {
    int size;
    explicit FreeTypeGX(int n):size(n){}
    int getWidth(const wchar_t *s){return int(wcslen(s))*size/2;}
    void drawText(int x,int y,const wchar_t *s,GXColor c,int){
        assert(x>=0 && y>=size/2 && x+getWidth(s)<=width && y+size/2<=height);
        ++labels;
        if(trace) printf("T %d %d %d %02x%02x%02x %ls\n",x,y,size,c.r,c.g,c.b,s);
    }
};
FreeTypeGX *fontSystem[25]={};
void ChangeFontSize(int n){assert(n==15 || n==20 || n==24);}
using u32=unsigned;
using s8=signed char;
enum {PAD_BUTTON_A=1,PAD_BUTTON_B=2,PAD_BUTTON_UP=4,PAD_BUTTON_DOWN=8,PAD_BUTTON_START=16,
      PAD_BUTTON_Y=32,PAD_BUTTON_RIGHT=64,PAD_BUTTON_LEFT=128,
      WPAD_BUTTON_A=256,WPAD_BUTTON_B=512,WPAD_BUTTON_UP=1024,WPAD_BUTTON_DOWN=2048,
      WPAD_BUTTON_PLUS=4096,WPAD_BUTTON_RIGHT=8192,WPAD_BUTTON_LEFT=16384};
enum {SCENE_MAIN_MENU,SCENE_EXIT,SCENE_LAUNCHTITLE,SCENE_ADDONS,SCENE_SETTINGS};
enum {SFX_CONFIRM,SFX_BACK,SFX_SELECT,STICK_DEADZONE=25};
void playSFX(int){}
struct Popup {
    int getSelectedIndex(){return 0;}
    bool incrementSelection(){return true;}
    bool decrementSelection(){return true;}
    void reset(){}
    int calls=0;void draw(){++calls;}} mock;
bool isBadBoot=false;
char codesBasePath[]="sd";
struct Base {
    int m_eNextScreen=SCENE_MAIN_MENU;
    s8 m_sPrevDStickX=0,m_sPrevDStickY=0;
    int m_iMenuSelectedIndex=0,m_iMenuSelectionFrame=0,m_iMenuSelectionAnimationFrames=15,
        m_iDrawFrameNumber=0,m_fScreenWidth=width,m_fScreenHeight=height;
};
struct CMainMenuScene:Base {
    bool showBadBootPopup=false,showAboutPopup=false,showInstallPopup=false;
    Popup *badBootPopup=&mock,*aboutPopup=&mock,*installPopup=&mock;
    void HandleInputs(u32,s8,s8,s8,s8,u32,bool,bool);
    void Draw();
};
enum {SETTING_RESET_TO_DEFAULTS=12};
struct Entry {string name; int type; const wchar_t *value;};
struct CSettingsScene:Base {
    int saves=0,changed=-1;
    void SaveSettings(){++saves;}
    void ResetSettingsToDefaults(){}
    void CycleSettingValue(int n){changed=n;}
    bool showResetMessage=false,m_bIsLoaded=true,showAutoBootInfoPopup=false;
    Popup *autoBootInfoPopup=&mock;
    wchar_t m_wszInfoText[512]={},m_wszValueBuffer[64]={};
    vector<Entry> m_vSettings={{"Load Method",0,L"Auto"},{"Auto Boot",1,L"OFF"},
        {"Video Mode",2,L"Auto"},{"Deflicker Filter",3,L"Auto"},{"Aspect Ratio",4,L"System"}};
    const wchar_t *GetCurrentValueText(int i){return m_vSettings.at(i).value;}
    const char *GetDynamicDescription(int i){
        return i==0?"Automatically load Project+ with disc or USB device.":"Change option";
    }
    void HandleInputs(u32,s8,s8,s8,s8,u32,bool,bool);
    void Draw();
    void drawSelectionMenu(float);
};
'''
tests = r'''
int main(){
    width=640;height=480;
    for(bool wii:{true,false}) {
        CMainMenuScene menu;
        CSettingsScene options;
        options.m_iDrawFrameNumber=31;
        auto press=[&](auto& scene,int gc,int remote){
            scene.HandleInputs(wii?0:gc,0,0,0,0,wii?remote:0,false,false);
        };
        int destinations[]={SCENE_LAUNCHTITLE,SCENE_EXIT,SCENE_ADDONS,SCENE_SETTINGS,SCENE_EXIT};
        for(int i=0;i<5;++i) {
            assert(menu.m_iMenuSelectedIndex==i);
            menu.m_eNextScreen=SCENE_MAIN_MENU;
            press(menu,PAD_BUTTON_A,WPAD_BUTTON_A);
            assert(menu.m_eNextScreen==destinations[i]);
            press(menu,PAD_BUTTON_DOWN,WPAD_BUTTON_DOWN);
        }
        assert(menu.m_iMenuSelectedIndex==0);
        press(menu,PAD_BUTTON_B,WPAD_BUTTON_B);
        assert(menu.m_iMenuSelectedIndex==4);
        press(options,PAD_BUTTON_DOWN,WPAD_BUTTON_DOWN);
        press(options,PAD_BUTTON_A,WPAD_BUTTON_A);
        assert(options.changed==1 && !options.saves);
        press(options,PAD_BUTTON_B,WPAD_BUTTON_B);
        assert(options.saves==1 && options.m_eNextScreen==SCENE_MAIN_MENU);
    }
    for(int w:{640,704,720}) for(int h:{480,528,576}){
        width=w;height=h;
        CMainMenuScene home;
        CSettingsScene settings;
        for(int i=5;i<13;++i)
            settings.m_vSettings.push_back({string(180,'X'),i,L"Custom setting with a long value"});
        for(int i=0;i<5;++i) for(int m=0;m<3;++m){
            trace=w==640 && h==480 && i==0 && m==0;
            if(trace) puts("Play");
            boxes=labels=0; loadMethod=m;home.m_iMenuSelectedIndex=i;home.Draw();
            assert(boxes && labels>=14);
        }
        for(int i=0;i<13;++i){
            trace=w==640 && h==480 && i==0;
            if(trace) puts("Settings");
            boxes=labels=0;settings.m_iMenuSelectedIndex=i;settings.Draw();
            assert(boxes && labels>=15);
        }
        trace=false;
        mock.calls=0;
        isBadBoot=true;home.Draw();isBadBoot=false;
        home.showAboutPopup=true;home.Draw();
        settings.showAutoBootInfoPopup=true;settings.Draw();
        assert(mock.calls==3);
    }
    for(auto *face:fontSystem) delete face;
}
'''
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("overlay",type=Path)
parser.add_argument("--compiler",nargs="+",default=["g++"])
args=parser.parse_args()
folder=args.overlay.resolve()
main=(folder/"MainMenuScene.cpp").read_text(encoding="utf8")
settings=(folder/"SettingsScene.cpp").read_text(encoding="utf8")
assert "SCENE_UPDATE" not in main and "SCENE_LAUNCHTITLE" in main and "SCENE_SETTINGS" in main
assert "SaveSettings();" in settings
source=(stubs+main[main.index("void CMainMenuScene::HandleInputs"):]
        +settings[settings.index("void CSettingsScene::HandleInputs"):settings.index("void CSettingsScene::UpdateScrollbarState(")]+tests)
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    (root/"test.cpp").write_text(source,encoding="utf8")
    subprocess.run([*args.compiler,"-std=c++17","-Wall","-Werror","-I",str(folder),
                    "test.cpp","-o","test.exe"],cwd=root,check=True)
    subprocess.run([str(root/"test.exe")],cwd=root,check=True)
