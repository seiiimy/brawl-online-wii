"""Run two private, disposable emulator profiles. Requires WII_STAGING=1."""
import os
import time
import struct
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import tempfile
import subprocess
import shutil

from prepare_dolphin_wii import prepare,patch_sd

def run_pair(red,blue,unranked=False):
    dolphin=Path(os.environ["BO_STOCK_DOLPHIN"]).resolve(strict=True)
    runner=Path(os.environ["BO_HIDDEN_RUNNER"]).resolve(strict=True)
    iso=Path(os.environ["PPHARNESS_ISO"]).resolve(strict=True)
    rel=Path(os.environ["PPHARNESS_PLUGIN"]).resolve(strict=True)
    netplay=Path(os.environ["APPDATA"])/"Brawl Online/netplay"
    evidence=Path(tempfile.mkdtemp(prefix="bo-evidence-"))
    print("Evidence",evidence,flush=True)
    def seat(i):
        auth=[red,blue][i]
        uid,key=auth["uid"].encode(),auth["playKey"].encode()
        assert 0<len(uid)<64 and 0<len(key)<256
        with tempfile.TemporaryDirectory(prefix="bo-sim-") as base:
            user=Path(base)/"user"
            prepare(netplay,iso,rel,user)
            patch_sd.patch_image(user/"Wii/sd.raw",[(struct.pack(">II64s256s",2 if unranked else 1,i,uid,key),"/Project+/pf/plugins/bo-test.bin")])
            (user/"Config/Logger.ini").write_text("[Options]\nWriteToFile = True\nVerbosity = 4\n[Logs]\nOSREPORT = True\nOSREPORT_HLE = True\nIOS_NET = True\n")
            out=evidence/str(i)
            out.mkdir()
            subprocess.run(["powershell.exe","-NoProfile","-File",runner,"-Exe",dolphin,
                            "-Args",f'-b -u "{user}" -e "{user / "boot.dol"}"',
                            "-Seconds","90","-ShotEvery","30","-ShotDir",out],check=True)
            time.sleep(2)  # Allow the stopped process to release shader files.
            log=(user/"Logs/dolphin.log").read_text(errors="replace")
            relevant=[l for l in log.splitlines() if any(w in l for w in
                     ("[BO-Wii]","[PPOnline]","SO_BIND","SO_SOCKET","SO_SENDTO")) and auth["playKey"] not in l]
            (out/"network.log").write_text("\n".join(relevant[:200]),encoding="utf8")
            print(i,[l for l in relevant if "[BO-Wii]" in l][:20],flush=True)
            return any("verified=600" in l and " hints=0" not in l and " corrections=0 " not in l for l in relevant)
    with ThreadPoolExecutor(2) as pool:
        ok=list(pool.map(seat,(0,1)))
    if not all(ok):
        raise RuntimeError(f"Native P2P not confirmed {ok}")
    print("PASS native stock Dolphin and 600 synthetic frames on both sides")
