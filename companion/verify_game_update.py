"""Exercise actual Wii network updates on a disposable copy of a Wii 3.2.1 image."""
from pathlib import Path
import argparse, hashlib, json, os, shutil, subprocess
import console_check as c

def main():
    ap=argparse.ArgumentParser()
    for arg in ("image","old","new","out"):
        ap.add_argument(arg,type=Path)
    ap.add_argument("--live-feed",action="store_true",help="Require the real signed release for the upgrade step")
    args=ap.parse_args()
    if not __debug__: raise RuntimeError("Run with assertions")
    out=args.out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    exe=Path(os.environ["BO_STOCK_DOLPHIN"]).resolve(strict=True)
    runner=Path(__file__).resolve().parents[1]/"game-code/PPOnline/tests/scene_hidden.ps1"
    ip=c.address()
    folder=c.install(out,None,ip,c.key_for(out/"pc"),False)
    pair=(folder/"pair.bin").read_bytes()
    old,new=args.old.read_bytes(),args.new.read_bytes()
    assert old[:4]==new[:4]==b"BWG1" and old[4:8]<new[4:8] and old[72:]!=new[72:]
    def wsl(*argv):
        subprocess.run(["wsl","-d","Ubuntu-24.04","-u","root","-e",*argv],cwd=out,check=True,stdout=subprocess.DEVNULL)
    shutil.copyfile(args.image,out/"sd.raw")
    wsl("mcopy","-i","sd.raw","-s","apps/"+c.APP,"::/apps/")
    evidence=[]
    for case,payload,expected in (("install",old,old),("invalid",new[:9]+bytes([new[9]^1])+new[10:],old),
                                  ("upgrade",new,new),("downgrade",old,new)):
        d=out/case
        user=d/"user"
        config=user/"Config"
        config.mkdir(parents=True)
        def read(name):
            target=d/Path(name).name
            wsl("mcopy","-i","sd.raw","::/"+name,case+"/"+target.name)
            return target.read_bytes()
        app=folder/"boot.dol"
        (config/"Dolphin.ini").write_text("[General]\nWiiSDCardPath = "+(out/"sd.raw").as_posix()+
            "\n[Core]\nWiiSDCard = True\nWiiSDCardAllowWrites = True\nWiiSDCardEnableFolderSync = False\nCPUThread = False\nGFXBackend = D3D\n[DSP]\nVolume = 0\n[Interface]\nConfirmStop = False\nUsePanicHandlers = False\n[Analytics]\nEnabled = False\nPermissionAsked = True\n")
        requests=[]
        original=c.response
        def record(packet,*a):
            requests.append((packet[:4],int.from_bytes(packet[4:8],"big")))
            return original(packet,*a)
        c.response=record
        server=c.serve(ip,print,out/"pc")
        try:
            if args.live_feed and case=="upgrade":
                import updates
                print(updates.refresh(server,True,out/"pc",out/"empty"),flush=True)
                assert server.game==payload, "Private feed did not supply the expected update"
            else:
                server.game=payload
            subprocess.run(["powershell.exe","-NoProfile","-File",runner,"-Exe",exe,
                "-Args",f'-b -u "{user}" -e "{app}"',"-Seconds","24","-ShotEvery","10","-ShotDir",d],check=True)
        finally:
            c.response=original
            server.shutdown()
            server.server_close()
        print(case,requests,flush=True)
        assert [r[0] for r in requests] in ([b"BWU1",b"BWG1"],[b"BWU2",b"BWG3"])
        assert requests[1][1]==(0 if case=="install" else int.from_bytes((new if case=="downgrade" else old)[4:8],"big"))
        base="apps/"+c.APP+"/"
        installed=read("Project+/pf/plugins/PPOnline.rel")
        assert installed==expected[72:]
        assert read(base+"pair.bin")==pair
        assert read(base+"game.ver")==expected[4:8]
        if expected==new: assert read(base+"prior.bin")==old[72:]
        evidence.append(dict(case=case,fromVersion=requests[1][1],version=int.from_bytes(expected[4:8],"big"),
            sha256=hashlib.sha256(installed).hexdigest(),paired=True))
        (out/"summary.json").write_text(json.dumps(evidence,indent=2)+"\n")
        print("PASS",case,flush=True)

if __name__=="__main__": main()
