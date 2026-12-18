"""Recreate the desktop seat's instance exactly and print its launch args (no launch)."""
import os, sys, json
from pathlib import Path
root = Path(r"C:\BrawlLab\native")
sys.path[:0] = [str(root / "harness"), str(root / "harness/tools")]
netplay = Path(os.environ["APPDATA"]) / "Brawl Online/netplay"
os.environ["PPHARNESS_DOLPHIN"] = str(netplay / "Dolphin.exe")
import gameplay_rollback as G
from ppharness.instance import find_free_port
cfg = {"Online": {"UseDevServer": True, "MatchmakingPort": 43314, "IPv6": False,
                  "DevAccountsUrl": "http://127.0.0.1:18184", "SaveReplays": False, "StreamGames": False},
       "Interface": {"UsePanicHandlers": False}}
inst = G.make_instance("probe-desktop", dolphin_ini=cfg, cpu_thread=False, video="D3D")
inst.boot = "netplay"
inst.port = find_free_port()
args = inst.build_args()
print(json.dumps({"user": str(inst.user_dir), "args": args}))
