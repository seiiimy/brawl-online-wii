"""Only runs via the disposable local staging server and an isolated disc image."""
from pathlib import Path
import os, subprocess, time
from signup_flow import register,request
from prepare_dolphin_wii import prepare,game_key,patch_sd
from wii_account import encode
from accounts import Account

def run(stage):
    def path(name): return Path(os.environ[name]).resolve(strict=True)
    plugin=path("PPHARNESS_PLUGIN")
    b=plugin.read_bytes()
    if (b"mm.brawlonline.net" in b or b"[BO-Local] accepted" not in b or
            b"127.0.0.1:43323" not in b or b"bo-test.bin" in b):
        raise ValueError("Use the isolated player plugin")
    user=stage/"player"
    prepare(path("APPDATA")/"Brawl Online/netplay",path("PPHARNESS_ISO"),plugin,user,path("BO_WII_DISC_IMAGE"))
    auth,pc=register(stage/"mail.jsonl","Player","TEST")
    session=Account(staging=True)
    session.sign_in(auth["email"],auth["password"])
    identity=session.game_identity()
    assert identity==request("me/user-json",token=pc)
    raw=user/"Wii/sd.raw"
    data=encode(identity,game_key(user/"boot.dol",raw))
    import live_log
    key=os.urandom(32)
    config=b"BLC1"+bytes([127,0,0,1])+live_log.tag(key)
    patch_sd.patch_image(raw,[(config,"/Project+/pf/plugins/bo-live.bin"),(data,"/Project+/pf/plugins/bo-player.bin")])
    ini=user/"Config/Dolphin.ini"
    ini.write_text(ini.read_text().replace("[Interface]","[Interface]\nUsePanicHandlers = False").replace("[Core]","[Core]\nMMU = True"))
    (user/"Config/Logger.ini").write_text("[Options]\nWriteToFile = True\nVerbosity = 4\n[Logs]\nOSREPORT = True\nOSREPORT_HLE = True\nIOS_NET = False\nMASTER = True\nMEMMAP = True\nPOWERPC = True\nCOMMON = True\n")
    runner=Path("tests/scene_hidden.ps1").resolve(strict=True)
    print("Local signup, verification, concurrent sessions and card preparation passed",flush=True)
    receiver=live_log.Receiver("127.0.0.1",key,stage/"live",test=True)
    try:
        subprocess.run(["powershell.exe","-NoProfile","-File",runner,"-Exe",path("BO_STOCK_DOLPHIN"),
        "-Args",f'-b -u "{user}" -e "{user / "boot.dol"}"',"-Seconds","60"],check=True)
    finally:
        receiver.close()
    import json
    events=[json.loads(line) for line in receiver.path.read_text().splitlines()] if receiver.latest else []
    print("Live gameplay reports",len(events),"connected",sum(row["connected"] for row in events))
    time.sleep(2)
    log=(user/"Logs/dolphin.log").read_text(errors="replace")
    assert len(events)>=2 and any(row["connected"] and row["auth"]==17 for row in events)
    assert events[-1]["frames"]>events[0]["frames"] and events[-1]["ms"]>events[0]["ms"]
    assert all(a["sequence"]<b["sequence"] for a,b in zip(events,events[1:]))
    assert not any(row["failures"] for row in events)
    events=[l.split("[BO-Local] ")[-1][:32] for l in log.splitlines() if "[BO-Local] " in l]
    print("Login events",events[:6],"binds",log.count("UDP bind result="),"warnings",log.count("Warning"))
    assert "Unhandled Exception" not in log and "Invalid write" not in log
    assert "[BO-Local] accepted" in log
    assert session.game_identity()==request("me/user-json",token=pc)
    session.logout()
    print("PASS interactive plugin login to isolated matchmaking in stock Dolphin")
