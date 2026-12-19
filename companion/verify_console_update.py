"""Exercise the signed checker over TCP on a disposable Dolphin FAT32 image."""
from pathlib import Path
import argparse, hashlib, json, os, subprocess
import console_check as c

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("old",type=Path,help="Older signed-update capable checker DOL")
    ap.add_argument("out",type=Path,help="New directory for private emulator evidence")
    ap.add_argument("--runner",type=Path,default=Path(__file__).resolve().parents[1]/"game-code/PPOnline/tests/scene_hidden.ps1")
    ap.add_argument("--project-image",type=Path,help="Optional clean Project+ image for combined upgrade test")
    ap.add_argument("--game",type=Path,help="Signed Wii module for combined upgrade test")
    ap.add_argument("--no-reports",action="store_true")
    args=ap.parse_args()
    if not __debug__:
        raise RuntimeError("Verification requires Python assertions")
    out=args.out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    exe=Path(os.environ["BO_STOCK_DOLPHIN"]).resolve(strict=True)
    old=args.old.read_bytes()
    current=c.executable(c.ASSETS)
    assert old!=current
    reports=[]
    ip=c.address()
    folder=c.install(out,None,ip,c.key_for(out/"pc"),not args.no_reports)
    pair=(folder/"pair.bin").read_bytes()
    (folder/"boot.dol").write_bytes(old)
    (folder/"installed.bin").unlink(missing_ok=True)  # pre-marker card
    def wsl(*argv):
        subprocess.run(["wsl","-d","Ubuntu-24.04","-u","root","-e",*argv],cwd=out,check=True,stdout=subprocess.DEVNULL)
    if args.project_image:
        import shutil, updates
        payload=args.game.read_bytes()
        updates.verify(payload,b"BWG1")
        shutil.copyfile(args.project_image,out/"sd.raw")
        wsl("mcopy","-i","sd.raw","-s","apps/"+c.APP,"::/apps/")
    else:
        wsl("truncate","-s","128M","sd.raw")
        wsl("mformat","-i","sd.raw","-F","::")
        wsl("mcopy","-i","sd.raw","-s","apps","::/")
    evidence=[]
    original=c.response
    cases=("wrong-nonce","bad-mac","upgrade","restart") if args.no_reports else (
        "offline","partial","bad-signature","upgrade","restart")
    if args.project_image:
        if args.no_reports: raise ValueError("Combined test requires reports")
        cases=("upgrade","restart")
    for case in cases:
        d=out/case
        user=d/"user"
        config=user/"Config"
        config.mkdir(parents=True)
        def read(name,stage="after"):
            target=d/(stage+"-"+name)
            wsl("mcopy","-i","sd.raw","::/apps/"+c.APP+"/"+name,case+"/"+target.name)
            return target.read_bytes()
        # Reboot from actual bytes installed on the card, including after upgrade.
        boot=read("boot.dol","before")
        assert boot==(current if case=="restart" else old)
        app=d/"before-boot.dol"
        (config/"Dolphin.ini").write_text("[General]\nWiiSDCardPath = "+(out/"sd.raw").as_posix()+
            "\n[Core]\nWiiSDCard = True\nWiiSDCardAllowWrites = True\nWiiSDCardEnableFolderSync = False\nCPUThread = False\nGFXBackend = D3D\n[DSP]\nVolume = 0\n[Interface]\nConfirmStop = False\nUsePanicHandlers = False\n[Analytics]\nEnabled = False\nPermissionAsked = True\n")
        (config/"Logger.ini").write_text("[Options]\nWriteToFile = True\nVerbosity = 4\n[Logs]\nOSREPORT = True\nMASTER = True\n")
        seen=len(reports)
        server=None
        if case!="offline":
            if case=="partial":
                c.response=lambda *a:original(*a)[:4096]
            if case=="bad-mac":
                def corrupt(*a):
                    reply=original(*a)
                    return reply[:-1]+bytes([reply[-1]^1])
                c.response=corrupt
            if case=="wrong-nonce":
                def stale(packet,key,*a):
                    import hmac
                    body=bytearray(original(packet,key,*a)[:-32])
                    body[8]^=1
                    return body+hmac.digest(key,body,"sha256")
                c.response=stale
            if args.no_reports:
                respond=c.response
                requests=[]
                def record(packet,*a):
                    requests.append(packet)
                    return respond(packet,*a)
                c.response=record
            server=c.serve(ip,reports.append,out/"pc")
            if args.project_image: server.game=payload
            if case=="bad-signature":
                server.checker=(c.VERSION,bytes([server.binary[0]^1])+server.binary[1:])
        try:
            subprocess.run(["powershell.exe","-NoProfile","-File",args.runner.resolve(),"-Exe",exe,
                "-Args",f'-b -u "{user}" -e "{app}"',"-Seconds","19","-ShotEvery","8","-ShotDir",d],check=True)
        finally:
            c.response=original
            if server:
                server.shutdown()
                server.server_close()
        installed=read("boot.dol")
        assert installed==(current if case in ("upgrade","restart") else old)
        assert read("pair.bin")==pair
        if case in ("upgrade","restart"):
            assert read("previous.dol")==old
            assert int.from_bytes(read("installed.bin"),"big")==c.VERSION
        log=read("last.txt").decode()
        assert "count=120 " in log and "failures=0" in log
        build=int(log.split()[0].split("=")[1])
        assert (build==c.VERSION if case=="restart" else build<c.VERSION), (case,log)
        if args.no_reports:
            assert len(requests)==1 and int.from_bytes(requests[0][4:8],"big")==build
            assert len(requests)==1 and requests[0][:4] in (b"BWU1",b"BWU2") and requests[0][16:32]==bytes(16)
            assert not reports and not (out/"pc/latest.json").exists()
        elif server:
            assert len(reports)==seen+1
            report=reports[-1]
            assert report["count"]==120 and report["failures"]==0
            assert (report["build"]==c.VERSION if case=="restart" else report["build"]<c.VERSION)
            assert json.loads((out/"pc/latest.json").read_text())==report
        if args.project_image and case=="restart":
            wsl("mcopy","-i","sd.raw","::/Project+/pf/plugins/PPOnline.rel","restart/PPOnline.rel")
            assert (d/"PPOnline.rel").read_bytes()==payload[72:]
            assert read("game.ver")==payload[4:8]
            print("PASS installed signed game",hashlib.sha256(payload[72:]).hexdigest(),flush=True)
        evidence.append(dict(case=case,sha256=hashlib.sha256(installed).hexdigest(),
            paired=True,report=len(reports)>seen,metrics=log.strip()))
        (out/"summary.json").write_text(json.dumps(evidence,indent=2)+"\n")
        print("PASS",case,log.strip(),flush=True)

if __name__=="__main__":
    main()
