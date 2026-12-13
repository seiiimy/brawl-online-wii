"""Generate the optional Project+ graphics overlay from a guarded source checkout."""
import argparse
import hashlib
from pathlib import Path
import shutil

# iGlitch/BrawlModLauncher a31931d19cb8becef0213c7296b027425e067d16
# AFTER applying console/launcher.patch. No network, binary or SD writes.
EXPECTED = {
    "MainMenuScene.cpp": "86d4c94b7be8e85e86a1d5de37829d93e3f4c6b08ca9dda70fc916e6a578d0e3",
    "SettingsScene.cpp": "0084104e762539c09b3194eeafcb1f328a80ea3062f7b951c305ad9fe30489c5",
}

def checked(folder, name):
    text = (folder / name).read_text(encoding="utf8").rstrip()
    if hashlib.sha256(text.encode()).hexdigest() != EXPECTED[name]:
        raise ValueError(f"Unexpected {name}. Check the revision and launcher.patch.")
    return text + "\n"

def generate(folder, output):
    main = checked(folder, "MainMenuScene.cpp")
    settings = checked(folder, "SettingsScene.cpp")
    include = '#include "OnlineShell.h"\n\n'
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
    shell.frame(3,true);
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
    output.mkdir(parents=True, exist_ok=False)
    for name, text in [("MainMenuScene.cpp",main),("SettingsScene.cpp",settings)]:
        (output / name).write_bytes(text.encode())
    shutil.copyfile(Path(__file__).with_name("OnlineShell.h"), output / "OnlineShell.h")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graphics", type=Path, help="Guarded Launcher/source/Graphics")
    parser.add_argument("output", type=Path, help="New directory for three overlay files")
    args = parser.parse_args()
    generate(args.graphics, args.output)
