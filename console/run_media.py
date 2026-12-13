"""Run from the repo root with the compiled host test executable as argument."""
import subprocess
import sys
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as scratch:
    root = Path(scratch) / "fixtures"
    title = root / "wbfs" / "title"
    title.mkdir(parents=True)
    (root / "visible" / "Game [RSBE01]").mkdir(parents=True)
    header = b"RSBE01" + bytes(18) + bytes.fromhex("5d1c9ea3") + bytes(4)
    (root / "other").mkdir()
    (root / "other/game.iso").write_bytes(header)
    (root / "bad.iso").write_bytes(b"RSBE01")
    (root / "pal.iso").write_bytes(header.replace(b"RSBE", b"RSBP"))
    (root / "bad.wbfs").write_bytes(b"WBFS" + bytes(4) + bytes([9,255,0,0,1]) + bytes(20))
    with (title / "disc.wbfs").open("wb") as f:
        f.write(b"WBFS" + bytes(4) + bytes([9,21,0,0,1]))
        f.seek(512)
        f.write(header)
    for case in ("hidden", "named", "duplicate", "no_match", "lower"):
        wbfs = root / case / "wbfs"
        if case == "hidden":
            (wbfs / "RSBE01").mkdir(parents=True)
        folder = {"hidden":"title", "no_match":"title", "lower":"rsbe01"}.get(case, "RSBE01")
        location = wbfs / folder
        location.mkdir(parents=True, exist_ok=True)
        with (location / "game.wbfs").open("wb") as f:
            f.write(b"WBFS" + (64).to_bytes(4, "big") + bytes([9,15,0,0,1]))
            f.seek(512)
            f.write(header)
            f.truncate(32768)
        if case == "duplicate":
            (wbfs / "extra.iso").write_bytes(header)
            (location / "game.wbf2").write_bytes(bytes(512))
    subprocess.run([str(Path(sys.argv[1]).resolve()), "fixtures"], cwd=scratch, check=True)
