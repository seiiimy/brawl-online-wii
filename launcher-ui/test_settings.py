"""Test the generated settings writer in a disposable directory using the pinned TinyXML2."""
from pathlib import Path
import argparse
import tempfile
import subprocess

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("overlay",type=Path)
parser.add_argument("patching",type=Path,help="Pinned Launcher/source/Patching directory")
parser.add_argument("--compiler",nargs="+",default=["g++"])
args=parser.parse_args()
folder=args.overlay.resolve()
patching=args.patching.resolve()
cpp=(folder/"SettingsScene.cpp").read_text(encoding="utf8")
header=(folder/"SettingsScene.h").read_text(encoding="utf8")
code=r'''
#include <cassert>
#include <string>
#include <vector>
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include "tinyxml2.h"
#include "load_method.h"
using namespace tinyxml2;
enum LoadMethod { LOAD_AUTO, LOAD_DISC, LOAD_USB };
LoadMethod loadMethod=LOAD_AUTO;
bool autoBoot=false,debugToFile=false,dolphin=false;
bool IsDolphin(){return dolphin;}
static int stopRename=0,renames=0;
static int moveFile(const char *a,const char *b){
    if(++renames==stopRename) return -1;
    return std::rename(a,b);
}
#define rename moveFile
constexpr int ISFS_MAXPATH=128;
char codesBasePath[]=".";
''' + header[header.index("enum ESettingType"):header.index("class CSettingsScene")] + r'''
struct CSettingsScene {
    std::vector<SSetting> m_vSettings;
    int originalValues[SETTING_COUNT];
    void InitializeSettings();
    void LoadLoaderCfg();
    void LoadConfigXml();
    bool SaveSettings();
    void RememberValues();
    bool HasChanges() const;
    void ResetSettingsToDefaults();
};
''' + cpp[cpp.index("void CSettingsScene::RememberValues"):cpp.index("void CSettingsScene::Load()")] + \
    cpp[cpp.index("void CSettingsScene::InitializeSettings"):cpp.index('#include "../IOSLoader/sys.h"')] + \
    cpp[cpp.index('#include "SettingsStore.h"'):cpp.index('void CSettingsScene::CycleSettingValue')] + \
    cpp[cpp.index('void CSettingsScene::ResetSettingsToDefaults'):cpp.index('const wchar_t* CSettingsScene::GetCurrentValueText')] + r'''
#undef rename
using namespace settingsStore;
const string cfg="./launcher/loader.cfg", xmlPath="./launcher/config.xml";
void put(const string& path,const string& bytes){
    FILE* f=fopen(path.c_str(),"wb");assert(f);
    assert(fwrite(bytes.data(),1,bytes.size(),f)==bytes.size());
    assert(!fclose(f));
}
string get(const string& path){string data;assert(read(path,data));return data;}
string value(const char* where,const char* key){
    XMLDocument doc; assert(doc.LoadFile(xmlPath.c_str())==XML_SUCCESS);
    XMLElement* elem=doc.RootElement();
    for(const char* field:{"launcher","config",where,key}){
        elem=elem->FirstChildElement(field);
        if(!elem) return "";
    }
    return elem->GetText()?elem->GetText():"";
}
int main(){
    const string original="<root><launcher><config><global><loadMethod>disc</loadMethod></global>"
        "<wii><loadMethod>auto</loadMethod><sound>custom</sound></wii>"
        "<dolphin><loadMethod>disc</loadMethod></dolphin></config></launcher></root>";
    const string loaderText="# keep me\r\nvideo_mode = 1\r\ncustom = 137\r\nUSBPort = 0";
    put(cfg,loaderText);put(xmlPath,original);
    CSettingsScene scene;
    scene.InitializeSettings();scene.LoadLoaderCfg();scene.LoadConfigXml();scene.RememberValues();
    auto& fields=scene.m_vSettings;
    assert(fields.size()==SETTING_COUNT && scene.SaveSettings());
    assert(get(cfg)==loaderText && get(xmlPath)==original);
    fields[SETTING_LOAD_METHOD].currentValue=2;
    assert(scene.SaveSettings() && loadMethod==LOAD_USB);
    assert(value("wii","loadMethod")=="usb" && value("global","loadMethod")=="disc");
    assert(value("dolphin","loadMethod")=="disc" && value("wii","sound")=="custom");
    assert(value("wii","autoBoot")=="" && get(cfg)==loaderText);
    scene.RememberValues();
    const auto saved=get(xmlPath);
    fields[SETTING_VIDEO_MODE].currentValue=6;
    assert(scene.SaveSettings() && get(xmlPath)==saved);
    assert(get(cfg)=="# keep me\r\nvideomode = 6\r\ncustom = 137\r\nUSBPort = 0\nvideopatch = 2\n");
    scene.RememberValues();
    const string config=get(cfg);
    fields[SETTING_USBPORT].currentValue=1;
    fields[SETTING_AUTO_BOOT].currentValue=1;
    for(string bad:{string("<root>"),string(""),string("<other/>"),string("<root><launcher/><launcher/></root>")}){
        put(xmlPath,bad);
        assert(!scene.SaveSettings() && get(xmlPath)==bad && get(cfg)==config && !autoBoot);
    }
    put(xmlPath,original);
    for(string suffix:{".bo-new",".bo-old"}){
        put(xmlPath+suffix,"unrelated");
        assert(!scene.SaveSettings() && get(xmlPath+suffix)=="unrelated");
        assert(get(cfg)==config && get(xmlPath)==original);
        assert(!remove((xmlPath+suffix).c_str()));
    }
    // Fail each step of a two-file replacement, including a failure after
    // moving the second original. The next attempt must see the initial pair.
    for(int stop=1;stop<=4;++stop) {
        renames=0;stopRename=stop;
        assert(!scene.SaveSettings() && !autoBoot && get(cfg)==config && get(xmlPath)==original);
        for(string path:{cfg,xmlPath}) assert(missing(path+".bo-old") && missing(path+".bo-new"));
    }
    stopRename=0;
    assert(scene.SaveSettings() && autoBoot && value("wii","autoBoot")=="true");
    assert(get(cfg).find("USBPort = 1")!=string::npos);
    scene.RememberValues();
    dolphin=true;
    fields[SETTING_LOAD_METHOD].currentValue=0;
    assert(scene.SaveSettings() && value("dolphin","loadMethod")=="auto");
    assert(value("wii","loadMethod")=="auto" && value("global","loadMethod")=="disc");
    scene.RememberValues();
    // A different writer appears before replacement. Roll back the first file.
    Edit one(cfg),two(xmlPath);
    assert(one.load() && two.load());
    one.after="new config";two.after="new XML";
    assert(one.prepare() && two.prepare() && one.replace());
    put(xmlPath,"custom");
    assert(!two.replace());two.undo();one.undo();
    assert(get(cfg)==one.before && get(xmlPath)=="custom");
    for(string path:{cfg,xmlPath}) assert(missing(path+".bo-old") && missing(path+".bo-new"));
    assert(!remove(xmlPath.c_str()));
    fields[SETTING_DEBUG_TO_FILE].currentValue=1;
    assert(scene.SaveSettings() && value("dolphin","debugToFile")=="true");
    scene.RememberValues();
    fields[SETTING_DEBUG_TO_FILE].currentValue=0;
    string oversized(65537,'x');
    put(xmlPath,oversized);
    assert(!scene.SaveSettings() && debugToFile);
    struct stat st;
    assert(stat(xmlPath.c_str(),&st)==0 && st.st_size==65537);
    put(xmlPath,original);
    put(cfg,"custom = ok");
    fields[SETTING_VIDEO_MODE].currentValue=1;
    // Two simultaneous foreign changes must prevent replacement.
    Edit stale(cfg);
    assert(stale.load());
    stale.after="new data";
    put(cfg,"different data");
    assert(!commit(&stale,nullptr) && get(cfg)=="different data");
    Edit foreign(cfg);
    assert(foreign.load());
    foreign.after="planned";
    assert(foreign.prepare());
    put(foreign.stage,"changed");
    assert(!foreign.replace());
    foreign.undo();
    assert(get(cfg)=="different data" && get(foreign.stage)=="changed");
    assert(!remove(foreign.stage.c_str()));
    // Check Wii Check's read-only parser against the launcher's actual XML
    // serializer. Keep both the global default and Dolphin preference intact.
    const char* names[]={"auto","disc","usb"};
    const loadmethod::Mode modes[]={loadmethod::Auto,loadmethod::Disc,loadmethod::USB};
    dolphin=false;
    for(int common=0;common<3;++common) for(int local=0;local<3;++local)
    for(int pc=0;pc<3;++pc) for(int choice=0;choice<3;++choice) {
        string xml=string("<root><launcher><config><global><loadMethod>")+names[common]+
            "</loadMethod></global><wii><loadMethod>"+names[local]+
            "</loadMethod></wii><dolphin><loadMethod>"+names[pc]+
            "</loadMethod></dolphin></config></launcher></root>";
        put(xmlPath,xml);
        loadMethod=static_cast<LoadMethod>(local);
        scene.LoadConfigXml();
        scene.RememberValues();
        fields[SETTING_LOAD_METHOD].currentValue=choice;
        assert(scene.SaveSettings());
        assert(loadmethod::scan(xmlPath.c_str())==modes[choice]);
        assert(value("global","loadMethod")==names[common]);
        assert(value("dolphin","loadMethod")==names[pc]);
        assert(value("wii","loadMethod")==names[choice]);
        if(local==choice) assert(get(xmlPath)==xml);
    }
    puts("81 platform combinations, settings storage and four rollback positions passed.");
}
'''
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    (d/"launcher").mkdir()
    (d/"stdafx.h").touch()  # Empty in the pinned Wii source.
    (d/"test.cpp").write_text(code,encoding="utf8")
    subprocess.run([*args.compiler,"-std=c++17","-U_DEBUG","-UDEBUG","-U__DEBUG__",
                    "-I",str(Path(__file__).resolve().parent.parent/"console"),
                    "-I",str(d),"-I",str(folder),"-I",str(patching),
                    "test.cpp",str(patching/"tinyxml2.cpp"),"-o","test.exe"],cwd=d,check=True)
    subprocess.run([str(d/"test.exe")],cwd=d,check=True)
