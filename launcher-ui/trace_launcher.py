"""Generate one diagnostic translation unit from the pinned guarded menu."""
from pathlib import Path
import argparse
import runpy
checked=runpy.run_path(str(Path(__file__).with_name("prepare.py")))["checked"]

def generate(folder,output):
    source=checked(folder,"MainMenuScene.cpp")
    hooks=Path(__file__).with_name("TraceHooks.h").read_text(encoding="utf8")
    common=(Path(__file__).resolve().parents[1]/"console/play_trace.h").read_text(encoding="utf8")
    for anchor,call in [
        ("void CMainMenuScene::Load()\n{","playtrace::onMenu();"),
        ("m_eNextScreen = SCENE_LAUNCHTITLE;","playtrace::onPlay();"),
        ("void CMainMenuScene::Unload()\n{","playtrace::leaving();")]:
        if source.count(anchor)!=1:
            raise ValueError(anchor)
        source=source.replace(anchor,anchor+"\n    "+call)
    output.mkdir(parents=True,exist_ok=False)
    (output/"MainMenuScene.cpp").write_text('#include "TraceHooks.h"\n'+source,encoding="utf8")
    (output/"play_trace.h").write_text(common,encoding="utf8")
    (output/"TraceHooks.h").write_text(hooks,encoding="utf8")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    generate(args.folder,args.output)
