"""Generate the optional Project+ graphics overlay from a guarded source checkout."""
import argparse
import hashlib
from pathlib import Path
import shutil

# iGlitch/BrawlModLauncher a31931d19cb8becef0213c7296b027425e067d16
# AFTER applying console/launcher.patch. No network, binary or SD writes.
EXPECTED = {
    "SettingsScene.h": "8befb9e6b81cadce1f5355328255eb3c1d18b695692e83364fd7e561e56cecce",
    "MainMenuScene.cpp": "86d4c94b7be8e85e86a1d5de37829d93e3f4c6b08ca9dda70fc916e6a578d0e3",
    "SettingsScene.cpp": "0084104e762539c09b3194eeafcb1f328a80ea3062f7b951c305ad9fe30489c5",
}

def checked(folder, name):
    text = (folder / name).read_text(encoding="utf8").rstrip()
    if hashlib.sha256(text.encode()).hexdigest() != EXPECTED[name]:
        raise ValueError(f"Unexpected {name}. Check the revision and launcher.patch.")
    return text + "\n"

def brand():
    """Reuse Wii Check's RGBA pixels in GX's tiled AR/GB format."""
    assets = Path(__file__).resolve().parents[1] / "console/build/ui_data.h"
    if not assets.is_file():
        print("No Wii Check assets found. Using text-only branding.")
        return ""
    data = assets.read_text(encoding="utf-8").split("pixels[]={", 1)[1].split("};", 1)[0]
    pixels = bytes(int(n) for n in data.split(",") if n.strip())
    if len(pixels) != 96*96*4:
        raise ValueError("Expected 96x96 Wii Check logo")
    lines = []
    for y in range(0,96,4):
        for x in range(0,96,4):
            offsets = [4*((y+j)*96+x+i) for j in range(4) for i in range(4)]
            for channels in ((3,0),(1,2)):
                lines.append(",".join(str(pixels[o+c]) for o in offsets for c in channels)+",")
    return ("#define ONLINE_SHELL_LOGO 1\n"
            "static unsigned char mark[] __attribute__((aligned(32)))={\n"
            + "\n".join(lines) + "\n};\n")

def generate(folder, output):
    main = checked(folder, "MainMenuScene.cpp")
    settings = checked(folder, "SettingsScene.cpp")
    header = checked(folder, "SettingsScene.h")
    header = header.replace("bool showResetMessage;", """bool showResetMessage;
    bool confirmDefaults,saveFailed;
    int originalValues[SETTING_COUNT];
    bool HasChanges() const;
    void RememberValues();""")
    header = header.replace("void SaveSettings();", "bool SaveSettings();")
    # Reuse the project's value mappings. Route only changed groups through
    # the staged writer, without rewriting a shared platform configuration.
    start = settings.index("void CSettingsScene::SaveSettings()")
    keys = settings.index("\tconst char* managedKeys[]", start)
    mapped = settings.index("\tfor (size_t i = 0; i < fileLines.size();", keys)
    globals_start = settings.index("\tloadMethod = (LoadMethod)", mapped)
    globals_end = settings.index("\n}", globals_start)
    settings = settings[:start] + r"""#include "../IOSLoader/sys.h"
#include "SettingsStore.h"

bool CSettingsScene::SaveSettings()
{
    if (!codesBasePath[0] || m_vSettings.size()!=SETTING_COUNT) return false;
    unsigned xmlMask=0,loaderMask=0;
    const ESettingType fields[]={SETTING_VIDEO_MODE,SETTING_VIDEO_MODE,SETTING_DEFLICKER,
        SETTING_LANGUAGE,SETTING_LOADERIOS_CIOS,SETTING_LOADERIOS_CIOS,SETTING_MULTIPLE_PARTITIONS,
        SETTING_USBPORT,SETTING_NANDEMUMODE,SETTING_NANDEMUPATH,SETTING_GAME_ASPECT_RATIO};
    const ESettingType xmlFields[]={SETTING_LOAD_METHOD,SETTING_AUTO_BOOT,SETTING_DEBUG_TO_FILE};
    const int numManagedKeys=sizeof(fields)/sizeof(fields[0]);
    for(int i=0;i<numManagedKeys;++i)
        if(m_vSettings[fields[i]].currentValue!=originalValues[fields[i]]) loaderMask|=1u<<i;
    for(int i=0;i<3;++i)
        if(m_vSettings[xmlFields[i]].currentValue!=originalValues[xmlFields[i]]) xmlMask|=1u<<i;
    const std::string base=std::string(codesBasePath)+"/launcher/";
    settingsStore::Edit cfg(base+"loader.cfg"),xml(base+"config.xml");
""" + settings[keys:mapped] + """    if (loaderMask && !settingsStore::loader(cfg,managedKeys,managedIntValues,nandEmuPathValue,loaderMask))
        return false;
    if (xmlMask && !settingsStore::xml(xml,IsDolphin()?"dolphin":"wii",
            m_vSettings[SETTING_LOAD_METHOD].currentValue,
            m_vSettings[SETTING_AUTO_BOOT].currentValue==1,
            m_vSettings[SETTING_DEBUG_TO_FILE].currentValue==1,xmlMask)) return false;
    if (!settingsStore::commit(loaderMask?&cfg:nullptr,xmlMask?&xml:nullptr)) return false;
""" + settings[globals_start:globals_end] + "\n    return true;" + settings[globals_end:]
    settings = settings.replace("\n\tSaveSettings();\n}", "\n}")
    settings = settings.replace("void CSettingsScene::Load()", """void CSettingsScene::RememberValues()
{
    for (int i=0;i<(int)m_vSettings.size() && i<SETTING_COUNT;++i)
        originalValues[i]=m_vSettings[i].currentValue;
}

bool CSettingsScene::HasChanges() const
{
    for (int i=0;i<(int)m_vSettings.size() && i<SETTING_COUNT;++i)
        if (originalValues[i]!=m_vSettings[i].currentValue) return true;
    return false;
}

void CSettingsScene::Load()""")
    settings = settings.replace("\tLoadLoaderCfg();", """    LoadLoaderCfg();
    RememberValues();
    confirmDefaults=saveFailed=false;""")
    # Save defaults only after an explicit second press.
    inputs = settings.index("void CSettingsScene::HandleInputs")
    back = settings.index("\tif ((gcPressed & PAD_BUTTON_B)", inputs)
    stick = settings.index("\tbool stickMovedUp", back)
    settings = settings[:back] + r"""    bool cancel=(gcPressed & PAD_BUTTON_B) || (wiiPressed & WPAD_BUTTON_B);
    bool accept=(gcPressed & PAD_BUTTON_A) || (wiiPressed & WPAD_BUTTON_A);
    if (saveFailed) {
        if (cancel) {
            m_eNextScreen=SCENE_MAIN_MENU;
            playSFX(SFX_BACK);
        } else if (accept && SaveSettings()) {
            saveFailed=false;
            RememberValues();
            playSFX(SFX_CONFIRM);
        }
        return;
    }
    if (confirmDefaults) {
        if (cancel || powerButtonPressed) {
            confirmDefaults=false;
            playSFX(SFX_BACK);
        } else if (accept && codesBasePath[0] && m_iMenuSelectedIndex>=0 &&
                   m_iMenuSelectedIndex<(int)m_vSettings.size() &&
                   m_vSettings[m_iMenuSelectedIndex].type==SETTING_RESET_TO_DEFAULTS) {
            confirmDefaults=false;
            ResetSettingsToDefaults();
            if (!SaveSettings()) { saveFailed=true; return; }
            RememberValues();
            showResetMessage=true;
            playSFX(SFX_CONFIRM);
        }
        return;
    }
    if (showAutoBootInfoPopup) {
        if (accept || cancel || resetButtonPressed) {
            showAutoBootInfoPopup=false;
            autoBootInfoPopup->reset();
            playSFX(cancel?SFX_BACK:SFX_CONFIRM);
        }
        return;
    }
    if (cancel || (powerButtonPressed && m_iMenuSelectedIndex==(int)m_vSettings.size()-1)) {
        if (HasChanges() && !SaveSettings()) {
            saveFailed=true;
            return;
        }
        m_eNextScreen=SCENE_MAIN_MENU;
        playSFX(SFX_BACK);
        return;
    }
    if (!codesBasePath[0]) return;

""" + settings[stick:]
    reset = settings.index("\t\t\tResetSettingsToDefaults();", inputs)
    after = settings.index("\t\t\tplaySFX(SFX_CONFIRM);", reset)
    settings = settings[:reset] + """            if (!accept) return;
            confirmDefaults=true;
            showResetMessage=false;
""" + settings[after:]
    include = '#include "OnlineShell.h"\n\n'
    # A simultaneous Back + Select should never enter Play or another scene.
    controls = main.index("void CMainMenuScene::HandleInputs")
    body = main.index("{",controls)+1
    main = main[:body] + """
    if (!showBadBootPopup && !showInstallPopup && !showAboutPopup &&
        ((gcPressed & PAD_BUTTON_B) || (wiiPressed & WPAD_BUTTON_B))) {
        if (m_iMenuSelectedIndex!=4) playSFX(SFX_SELECT);
        m_iMenuSelectedIndex=4;
        m_iMenuSelectionFrame=0;
        m_sPrevDStickX=dStickX;
        m_sPrevDStickY=dStickY;
        return;
    }
""" + main[body:]
    start = main.index("void CMainMenuScene::Draw()")
    end = main.index("\n\tif (showAboutPopup)", start)
    main = main[:start] + include + """void CMainMenuScene::Draw()
{
    if (isBadBoot) {
        showBadBootPopup = true;
        badBootPopup->draw();
        return;
    }
    if (m_iMenuSelectionFrame < m_iMenuSelectionAnimationFrames)
        ++m_iMenuSelectionFrame;
    const wchar_t* method = loadMethod == LOAD_USB ? L"USB" :
        loadMethod == LOAD_DISC ? L"Disc" : loadMethod == LOAD_AUTO ? L"Auto" : L"Unknown";
    onlineShell::Shell(m_fScreenWidth,m_fScreenHeight).home(m_iMenuSelectedIndex,method);
""" + main[end:]
    start = settings.index("void CSettingsScene::Draw()")
    info = settings.index("\tif (codesBasePath", start)
    end = settings.index("\tdrawInfoBox(", info)
    popup = settings.index("\tif (showAutoBootInfoPopup)", end)
    rows = settings.index("void CSettingsScene::drawSelectionMenu(", popup)
    tail = settings.index("void CSettingsScene::UpdateScrollbarState(", rows)
    settings = settings[:start] + include + """void CSettingsScene::Draw()
{
    if (!m_bIsLoaded) return;
    onlineShell::Shell shell(m_fScreenWidth,m_fScreenHeight);
    bool resetRow=m_iMenuSelectedIndex>=0 && m_iMenuSelectedIndex<(int)m_vSettings.size()
        && m_vSettings[m_iMenuSelectedIndex].type==SETTING_RESET_TO_DEFAULTS;
    shell.frame(3,true,HasChanges(),resetRow,confirmDefaults,saveFailed);
    if (saveFailed) {
        shell.saveError();
        return;
    }
    if (confirmDefaults) {
        shell.confirmReset();
        return;
    }
    drawSelectionMenu(0);
""" + settings[info:end] + """    m_wszInfoText[511]=0;
    shell.hint(m_wszInfoText,m_iMenuSelectedIndex,(int)m_vSettings.size());
""" + settings[popup:rows] + """void CSettingsScene::drawSelectionMenu(float)
{
    int count=(int)m_vSettings.size();
    if (m_iMenuSelectedIndex<0 || m_iMenuSelectedIndex>=count) return;
    onlineShell::Shell shell(m_fScreenWidth,m_fScreenHeight);
    int first=(m_iMenuSelectedIndex/5)*5;
    for (int i=first; i<count && i<first+5; ++i) {
        wchar_t name[128]={};
        mbstowcs(name,m_vSettings[i].name.c_str(),127);
        const wchar_t* value=GetCurrentValueText(i);
        m_wszValueBuffer[63]=0;
        shell.row(i-first,i==m_iMenuSelectedIndex,name,value);
    }
}

""" + settings[tail:]
    shell = Path(__file__).with_name("OnlineShell.h").read_text(encoding="utf8")
    shell = shell.replace("// Embedded Wii Check mark", brand())
    output.mkdir(parents=True, exist_ok=False)
    for name, text in [("MainMenuScene.cpp",main),("SettingsScene.cpp",settings),
                       ("SettingsScene.h",header),("OnlineShell.h",shell)]:
        (output / name).write_bytes(text.encode())
    shutil.copyfile(Path(__file__).with_name("SettingsStore.h"), output / "SettingsStore.h")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graphics", type=Path, help="Guarded Launcher/source/Graphics")
    parser.add_argument("output", type=Path, help="New directory for five overlay files")
    args = parser.parse_args()
    generate(args.graphics, args.output)
