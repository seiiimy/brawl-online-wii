"""Make an isolated stock Dolphin user folder for testing. No profiles or keys."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

root=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(root/"tools/sdcard"))
import fat32
import patch_sd

def game_key(boot,raw):
    """Match Sarahkittyy's GameBuild::MakeKey using the actual staged files."""
    text="boot="+sha256(boot.read_bytes()).hexdigest()+"\n"
    with raw.open("rb") as f:
        card=fat32.Fat32(f)
        for name in ("NETPLAY.GCT","NETBOOST.GCT","RSBE01.GCT","BOOST.GCT"):
            try:
                digest=sha256(card.read_file("/Project+/"+name)).hexdigest()
            except FileNotFoundError:
                digest="-"
            text+=name+"="+digest+"\n"
    return "Project+:"+sha256(text.encode()).hexdigest()[:32]

def prepare(netplay,iso,plugin,out):
    if out.exists() or out.is_symlink():
        raise SystemExit("Choose a new test folder. Existing profiles are never overwritten.")
    with iso.open("rb") as disc:
        if disc.read(8) not in (b"RSBE01\x00\x01",b"RSBE01\x00\x02"):
            raise SystemExit("Expected an uncompressed NTSC-U Brawl Rev 1 or 2 disc image")
    user=netplay/"User"
    template=user/"Wii/sd.raw"
    with template.open("rb") as f:
        digest=sha256(fat32.Fat32(f).read_file("/Project+/NETPLAY.GCT")).hexdigest()
    versions=json.loads((root/"launcher/src/dolphin/install/pplus_build_fingerprints.json").read_text())
    builds=[v["release"] for v in versions if v["netplayGct"]==digest]
    if "v3.2.1" not in builds:
        raise SystemExit("Expected the 3.2.1 family codeset. Found "+repr(builds))
    subprocess.run([sys.executable,root/"tools/gamecode/reltool.py","check",plugin],check=True)
    data=plugin.read_bytes()
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        d=Path(tmp)/"user"
        (d/"Config").mkdir(parents=True)
        shutil.copytree(netplay/"pplus/NetplaySave/title",d/"Wii/title")
        shutil.copyfile(user/"Launcher/Project+ Netplay Launcher.dol",d/"boot.dol")
        raw=d/"Wii/sd.raw"
        shutil.copyfile(template,raw)
        for line in patch_sd.patch_image(raw,[(data,"/Project+/pf/plugins/PPOnline.rel")]):
            print(line)
        (d/"Config/Dolphin.ini").write_text(f"""[Core]
DefaultISO = {iso}
WiiSDCard = True
WiiSDCardAllowWrites = False
CPUThread = False
[Interface]
ConfirmStop = False
[General]
WiiSDCardPath = {out/'Wii/sd.raw'}
[DSP]
Volume = 0
""",encoding="utf8")
        (d/"build.json").write_text(json.dumps(dict(codeset=digest,candidates=builds,
            pluginSha256=sha256(data).hexdigest(),hardwareReady=False),indent=2))
        d.rename(out)
    print("Stock Dolphin only. Use -b -u",f'"{out}" -e "{out / "boot.dol"}"')

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("netplay","iso","plugin","out"):
        parser.add_argument(key,type=Path)
    a=parser.parse_args()
    prepare(a.netplay.resolve(),a.iso.resolve(),a.plugin.resolve(),a.out.absolute())
